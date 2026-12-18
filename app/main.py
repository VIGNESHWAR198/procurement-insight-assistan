
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.config import (
    APP_NAME,
    APP_VERSION,
    validate_configuration,
)
from app.ingestion.data_loader import (
    load_suppliers,
    get_supplier_summary,
)
from app.retrieval.retriever import execute_retrieval
from app.llm.gemini_service import gemini_service


supplier_data = None


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
    )


class AskResponse(BaseModel):
    status: str
    question: str
    answer: str
    sources: list[str] = Field(default_factory=list)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global supplier_data

    try:
        validate_configuration()
        supplier_data = load_suppliers()
        print(f"Loaded {len(supplier_data)} supplier records.")

    except Exception as error:
        raise RuntimeError(
            f"Application startup failed: {error}"
        ) from error

    yield

    supplier_data = None


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI-powered Procurement Insight Assistant",
    lifespan=lifespan,
)


@app.get("/", response_class=HTMLResponse)
def home():

    html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Procurement Insight Assistant</title>

    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f4f6fb;
            color: #202938;
            min-height: 100vh;
        }

        header {
            background: #172554;
            color: white;
            padding: 22px 8%;
        }

        header h1 {
            font-size: 23px;
            margin-bottom: 6px;
        }

        header p {
            color: #cbd5e1;
            font-size: 14px;
        }

        .container {
            max-width: 900px;
            margin: 45px auto;
            padding: 0 20px;
        }

        .welcome {
            margin-bottom: 25px;
        }

        .welcome h2 {
            font-size: 27px;
            margin-bottom: 10px;
        }

        .welcome p {
            color: #64748b;
            line-height: 1.6;
        }

        .chat-card {
            background: white;
            border-radius: 14px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        }

        .section-label {
            font-size: 14px;
            font-weight: bold;
            margin-bottom: 12px;
        }

        textarea {
            width: 100%;
            min-height: 110px;
            resize: vertical;
            padding: 15px;
            border: 1px solid #cbd5e1;
            border-radius: 9px;
            font-family: inherit;
            font-size: 15px;
            outline: none;
        }

        textarea:focus {
            border-color: #2563eb;
        }

        button {
            cursor: pointer;
            border: none;
            border-radius: 8px;
            font-size: 14px;
        }

        .ask-button {
            background: #2563eb;
            color: white;
            padding: 13px 25px;
            margin-top: 13px;
            font-weight: bold;
        }

        .ask-button:hover {
            background: #1d4ed8;
        }

        .ask-button:disabled {
            background: #94a3b8;
            cursor: not-allowed;
        }

        .samples {
            margin-top: 28px;
        }

        .sample-list {
            display: flex;
            flex-wrap: wrap;
            gap: 9px;
        }

        .sample-button {
            background: #eff6ff;
            color: #1d4ed8;
            border: 1px solid #bfdbfe;
            padding: 10px 13px;
            text-align: left;
        }

        .sample-button:hover {
            background: #dbeafe;
        }

        .result {
            display: none;
            margin-top: 25px;
            padding: 20px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
        }

        .result h3 {
            margin-bottom: 13px;
        }

        .answer {
            white-space: pre-wrap;
            line-height: 1.7;
            font-size: 15px;
        }

        .sources {
            margin-top: 18px;
            padding-top: 14px;
            border-top: 1px solid #e2e8f0;
            color: #475569;
            font-size: 13px;
        }

        .status {
            margin-top: 12px;
            font-size: 13px;
            color: #64748b;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #94a3b8;
            font-size: 13px;
        }

        @media (max-width: 600px) {
            .container {
                margin-top: 25px;
            }

            .welcome h2 {
                font-size: 22px;
            }

            .chat-card {
                padding: 18px;
            }
        }
    </style>
</head>

<body>

<header>
    <h1>Procurement Insight Assistant</h1>
    <p>AI-powered supplier intelligence and procurement analytics</p>
</header>

<main class="container">

    <section class="welcome">
        <h2>Ask your supplier data anything.</h2>
        <p>
            Explore supplier risks, compare prices, analyze regions,
            and track contract information using natural language.
        </p>
    </section>

    <section class="chat-card">

        <div class="section-label">Enter your question</div>

        <textarea
            id="question"
            placeholder="Example: Which suppliers in APAC have a risk score above 7?"
        ></textarea>

        <button
            class="ask-button"
            id="askButton"
            onclick="askQuestion()"
        >
            Ask Question →
        </button>

        <div class="samples">
            <div class="section-label">Try these questions</div>

            <div class="sample-list">

                <button class="sample-button"
                    onclick="useSample('How many suppliers are available?')">
                    Total suppliers
                </button>

                <button class="sample-button"
                    onclick="useSample('Which suppliers in APAC have a risk score above 7?')">
                    High-risk APAC suppliers
                </button>

                <button class="sample-button"
                    onclick="useSample('What is the average risk score?')">
                    Average risk score
                </button>

                <button class="sample-button"
                    onclick="useSample('Show the top 3 suppliers by price index')">
                    Top 3 by price index
                </button>

                <button class="sample-button"
                    onclick="useSample('Which suppliers have missing contract end dates?')">
                    Missing contract dates
                </button>

            </div>
        </div>

        <div class="status" id="status"></div>

        <div class="result" id="result">
            <h3>Assistant Response</h3>
            <div class="answer" id="answer"></div>

            <div class="sources">
                <strong>Source Records:</strong>
                <span id="sources"></span>
            </div>
        </div>

    </section>

</main>

<footer>
    Procurement Insight Assistant · Powered by FastAPI and Gemini
</footer>

<script>
    function useSample(question) {
        document.getElementById("question").value = question;
        document.getElementById("question").focus();
    }

    async function askQuestion() {

        const questionInput = document.getElementById("question");
        const askButton = document.getElementById("askButton");
        const status = document.getElementById("status");
        const result = document.getElementById("result");
        const answer = document.getElementById("answer");
        const sources = document.getElementById("sources");

        const question = questionInput.value.trim();

        if (question.length < 3) {
            status.textContent = "Please enter a valid question.";
            result.style.display = "none";
            return;
        }

        askButton.disabled = true;
        askButton.textContent = "Processing...";
        status.textContent = "Analyzing supplier information...";
        result.style.display = "none";

        try {
            const response = await fetch("/ask", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    question: question
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Request failed.");
            }

            answer.textContent = data.answer || "No answer returned.";

            sources.textContent = (
                data.sources && data.sources.length
            )
                ? data.sources.join(", ")
                : "No source records.";

            result.style.display = "block";

            status.textContent = (
                data.status === "success"
            )
                ? "Response generated."
                : "Request status: " + data.status;

        } catch (error) {
            status.textContent = "Error: " + error.message;

        } finally {
            askButton.disabled = false;
            askButton.textContent = "Ask Question →";
        }
    }

    document.getElementById("question").addEventListener(
        "keydown",
        function(event) {
            if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                askQuestion();
            }
        }
    );
</script>

</body>
</html>
"""

    return HTMLResponse(content=html)


@app.get("/health")
def health():

    if supplier_data is None:
        return {
            "status": "unhealthy",
            "message": "Supplier dataset is not loaded.",
        }

    return {
        "status": "healthy",
        "supplier_records_loaded": len(supplier_data),
    }


@app.get("/suppliers/summary")
def suppliers_summary():

    if supplier_data is None:
        raise HTTPException(
            status_code=503,
            detail="Supplier dataset is unavailable.",
        )

    return get_supplier_summary(supplier_data)


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):

    if supplier_data is None:
        raise HTTPException(
            status_code=503,
            detail="Supplier dataset is unavailable.",
        )

    question = request.question.strip()

    try:
        retrieval_result = execute_retrieval(
            df=supplier_data,
            question=question,
        )

        answer_result = gemini_service.generate_answer(
            question=question,
            retrieval_result=retrieval_result,
        )

        return AskResponse(
            status=answer_result.get("status", "error"),
            question=question,
            answer=answer_result.get(
                "answer",
                "Unable to generate an answer.",
            ),
            sources=answer_result.get("sources", []),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process question: {str(error)}",
        ) from error
