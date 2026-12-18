import json
import logging
from typing import Any

import pandas as pd
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GeminiService:

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Configure it in the .env file."
            )

        self.client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        self.model = GEMINI_MODEL

        logger.info(
            "Gemini service initialized with model: %s",
            self.model,
        )

    @staticmethod
    def _convert_value(value: Any) -> Any:

        if value is None:
            return None

        if isinstance(value, (pd.Timestamp,)):
            return value.strftime("%Y-%m-%d")

        if hasattr(value, "item"):
            value = value.item()

        if pd.isna(value):
            return None

        return value

    @classmethod
    def _prepare_records(
        cls,
        records: pd.DataFrame,
    ) -> list[dict]:

        if records is None or records.empty:
            return []

        prepared_records = []

        for record in records.to_dict(orient="records"):
            prepared_records.append({
                key: cls._convert_value(value)
                for key, value in record.items()
            })

        return prepared_records

    def generate_answer(
        self,
        question: str,
        retrieval_result: dict,
    ) -> dict:

        status = retrieval_result.get("status", "error")

        if status != "success":
            return {
                "status": status,
                "question": question,
                "answer": retrieval_result.get(
                    "message",
                    "Unable to answer this question.",
                ),
                "sources": retrieval_result.get(
                    "source_ids",
                    [],
                ),
            }

        records = retrieval_result.get("records")

        context = {
            "question": question,
            "operation": retrieval_result.get("operation"),
            "message": retrieval_result.get("message"),
            "calculated_result": retrieval_result.get("result"),
            "supplier_records": self._prepare_records(records),
        }

        context_json = json.dumps(
            context,
            indent=2,
            ensure_ascii=False,
        )

        prompt = f"""
You are Procurement Insight Assistant.

Answer the user's question using ONLY the supplier data
provided in the context.

STRICT RULES:

1. Never invent supplier information.
2. Never use outside knowledge.
3. Use only the supplied supplier records.
4. Preserve numerical values exactly.
5. Do not invent missing contract dates or other values.
6. If information is unavailable, clearly say so.
7. Do not create source IDs.
8. Keep the answer concise and professional.
9. Do not make unsupported recommendations.

SUPPLIER DATA:

{context_json}

USER QUESTION:

{question}
"""

        try:
            logger.info(
                "Sending question to Gemini model: %s",
                self.model,
            )

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
            )

            answer = getattr(response, "text", None)

            if not answer or not answer.strip():
                logger.error("Gemini returned an empty response.")

                return {
                    "status": "error",
                    "question": question,
                    "answer": "Gemini returned an empty response.",
                    "sources": retrieval_result.get(
                        "source_ids",
                        [],
                    ),
                }

            return {
                "status": "success",
                "question": question,
                "answer": answer.strip(),
                "sources": retrieval_result.get(
                    "source_ids",
                    [],
                ),
                "operation": retrieval_result.get("operation"),
                "calculated_result": retrieval_result.get("result"),
            }

        except Exception as error:

            logger.exception(
                "Gemini API request failed."
            )

            return {
                "status": "error",
                "question": question,
                "answer": (
                    "Gemini API request failed. "
                    "Please check the application terminal "
                    "for the detailed error."
                ),
                "sources": retrieval_result.get(
                    "source_ids",
                    [],
                ),
            }


gemini_service = GeminiService()