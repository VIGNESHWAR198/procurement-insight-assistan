import re
from datetime import date

import pandas as pd


SUPPORTED_COLUMNS = {
    "supplier_name",
    "category",
    "region",
    "risk_score",
    "price_index",
    "contract_end_date",
    "notes",
}

UNSUPPORTED_TERMS = {
    "revenue",
    "income",
    "profit",
    "annual sales",
    "monthly sales",
    "turnover",
    "salary",
    "employee",
    "employees",
    "ceo",
    "founder",
    "customer",
    "customers",
    "stock price",
    "share price",
    "market capitalization",
    "market cap",
    "payment history",
    "invoice",
    "invoices",
}

COLUMN_ALIASES = {
    "supplier_name": [
        "supplier",
        "supplier name",
        "vendor",
        "vendor name",
        "company name",
    ],
    "category": [
        "category",
        "product category",
        "industry",
        "sector",
    ],
    "region": [
        "region",
        "location",
        "geography",
        "geographical region",
    ],
    "risk_score": [
        "risk score",
        "risk level",
        "supplier risk",
        "risk rating",
    ],
    "price_index": [
        "price index",
        "pricing index",
        "price",
        "pricing",
        "cost index",
    ],
    "contract_end_date": [
        "contract end date",
        "contract expiry",
        "contract expiration",
        "expiry date",
        "expiration date",
    ],
    "notes": [
        "notes",
        "remarks",
        "comments",
        "description",
        "supplier information",
    ],
}


def normalize_text(value: str) -> str:
    """Normalize text for consistent comparisons."""

    return re.sub(
        r"\s+",
        " ",
        str(value).lower().strip(),
    )


def check_question_scope(question: str) -> tuple[bool, str]:
    """
    Reject questions that request information unavailable
    in the supplier dataset.
    """

    normalized_question = normalize_text(question)

    for term in UNSUPPORTED_TERMS:
        if re.search(
            rf"\b{re.escape(term)}\b",
            normalized_question,
        ):
            return (
                False,
                f"The dataset does not contain information about '{term}'.",
            )

    return True, ""


def detect_columns(question: str) -> list[str]:
    """Identify dataset columns mentioned in a question."""

    normalized_question = normalize_text(question)

    detected_columns = []

    for column, aliases in COLUMN_ALIASES.items():

        for alias in aliases:

            if re.search(
                rf"\b{re.escape(alias)}\b",
                normalized_question,
            ):
                detected_columns.append(column)
                break

    return list(dict.fromkeys(detected_columns))


def find_category(
    df: pd.DataFrame,
    question: str,
) -> str | None:
    """Find a category explicitly mentioned in the question."""

    normalized_question = normalize_text(question)

    categories = sorted(
        df["category"].dropna().unique().tolist(),
        key=len,
        reverse=True,
    )

    for category in categories:

        normalized_category = normalize_text(category)

        if re.search(
            rf"\b{re.escape(normalized_category)}\b",
            normalized_question,
        ):
            return category

    return None


def find_region(
    df: pd.DataFrame,
    question: str,
) -> str | None:
    """Find a region explicitly mentioned in the question."""

    normalized_question = normalize_text(question)

    regions = sorted(
        df["region"].dropna().unique().tolist(),
        key=len,
        reverse=True,
    )

    for region in regions:

        normalized_region = normalize_text(region)

        if re.search(
            rf"\b{re.escape(normalized_region)}\b",
            normalized_question,
        ):
            return region

    return None


def find_supplier(
    df: pd.DataFrame,
    question: str,
) -> str | None:
    """Find a supplier name mentioned in the question."""

    normalized_question = normalize_text(question)

    suppliers = sorted(
        df["supplier_name"].dropna().unique().tolist(),
        key=len,
        reverse=True,
    )

    for supplier in suppliers:

        normalized_supplier = normalize_text(supplier)

        if normalized_supplier in normalized_question:
            return supplier

    return None


def extract_threshold(question: str) -> tuple[float | None, str | None]:
    """
    Extract a numerical threshold and its comparison operator.

    Examples:
    - risk score above 7
    - price index below 90
    - risk score greater than or equal to 8
    """

    normalized_question = normalize_text(question)

    pattern = (
        r"(greater than or equal to|"
        r"less than or equal to|"
        r"at least|"
        r"at most|"
        r"above|"
        r"below|"
        r"greater than|"
        r"less than|"
        r"more than|"
        r"over|"
        r"under|"
        r"equal to|"
        r"equals|"
        r"=|>=|<=|>|<)"
        r"\s*(-?\d+(?:\.\d+)?)"
    )

    match = re.search(pattern, normalized_question)

    if not match:
        return None, None

    operator_text = match.group(1)
    threshold = float(match.group(2))

    operator_mapping = {
        "greater than or equal to": ">=",
        "at least": ">=",
        ">=": ">=",
        "less than or equal to": "<=",
        "at most": "<=",
        "<=": "<=",
        "above": ">",
        "greater than": ">",
        "more than": ">",
        "over": ">",
        ">": ">",
        "below": "<",
        "less than": "<",
        "under": "<",
        "<": "<",
        "equal to": "==",
        "equals": "==",
        "=": "==",
    }

    return threshold, operator_mapping[operator_text]


def apply_threshold(
    df: pd.DataFrame,
    column: str,
    threshold: float,
    operator: str,
) -> pd.DataFrame:
    """Apply a numerical comparison to a DataFrame."""

    if operator == ">":
        return df[df[column] > threshold]

    if operator == "<":
        return df[df[column] < threshold]

    if operator == ">=":
        return df[df[column] >= threshold]

    if operator == "<=":
        return df[df[column] <= threshold]

    if operator == "==":
        return df[df[column] == threshold]

    return df


def find_numeric_column(question: str) -> str | None:
    """Determine whether the question concerns risk or price."""

    normalized_question = normalize_text(question)

    risk_keywords = [
        "risk",
        "risk score",
        "risk level",
    ]

    price_keywords = [
        "price",
        "pricing",
        "price index",
        "cost index",
    ]

    for keyword in risk_keywords:
        if keyword in normalized_question:
            return "risk_score"

    for keyword in price_keywords:
        if keyword in normalized_question:
            return "price_index"

    return None


def get_date_reference(
    reference_date: date | None = None,
) -> date:
    """Return the reference date for contract calculations."""

    return reference_date or date.today()


def retrieve_contracts(
    df: pd.DataFrame,
    question: str,
    reference_date: date | None = None,
) -> dict:
    """
    Retrieve suppliers based on contract expiry questions.

    Missing contract dates are not treated as expired
    or as contracts expiring soon.
    """

    today = get_date_reference(reference_date)

    normalized_question = normalize_text(question)

    match = re.search(
        r"next\s+(\d+)\s+(day|days|month|months|year|years)",
        normalized_question,
    )

    if match:
        amount = int(match.group(1))
        unit = match.group(2)

        if "day" in unit:
            end_date = pd.Timestamp(today) + pd.Timedelta(days=amount)

        elif "month" in unit:
            end_date = pd.Timestamp(today) + pd.DateOffset(
                months=amount
            )

        else:
            end_date = pd.Timestamp(today) + pd.DateOffset(
                years=amount
            )

        start_date = pd.Timestamp(today)

        matching = df[
            df["contract_end_date"].notna()
            & (df["contract_end_date"] >= start_date)
            & (df["contract_end_date"] <= end_date)
        ].copy()

        return {
            "status": "success",
            "operation": "contract_expiry",
            "message": (
                f"Contracts ending between {today.isoformat()} "
                f"and {end_date.date().isoformat()}."
            ),
            "records": matching,
            "source_ids": matching["record_id"].tolist(),
        }

    if any(
        keyword in normalized_question
        for keyword in [
            "expired",
            "already expired",
            "past contract",
        ]
    ):

        matching = df[
            df["contract_end_date"].notna()
            & (
                df["contract_end_date"]
                < pd.Timestamp(today)
            )
        ].copy()

        return {
            "status": "success",
            "operation": "expired_contracts",
            "message": "Contracts with an end date before today.",
            "records": matching,
            "source_ids": matching["record_id"].tolist(),
        }

    if any(
        keyword in normalized_question
        for keyword in [
            "missing contract",
            "no contract date",
            "contract date missing",
            "without contract date",
        ]
    ):

        matching = df[
            df["contract_end_date"].isna()
        ].copy()

        return {
            "status": "success",
            "operation": "missing_contract_dates",
            "message": "Suppliers with missing contract end dates.",
            "records": matching,
            "source_ids": matching["record_id"].tolist(),
        }

    return {
        "status": "needs_clarification",
        "operation": "contract_expiry",
        "message": (
            "Please specify a time period, such as "
            "'next 3 months' or 'next 90 days'."
        ),
        "records": df.iloc[0:0].copy(),
        "source_ids": [],
    }


def execute_retrieval(
    df: pd.DataFrame,
    question: str,
    reference_date: date | None = None,
) -> dict:
    """
    Execute a basic structured retrieval operation.

    Returns matching records and source IDs.
    """

    if df.empty:
        return {
            "status": "error",
            "message": "The supplier dataset contains no records.",
            "records": df.copy(),
            "source_ids": [],
        }

    in_scope, reason = check_question_scope(question)

    if not in_scope:
        return {
            "status": "out_of_scope",
            "message": reason,
            "records": df.iloc[0:0].copy(),
            "source_ids": [],
        }

    normalized_question = normalize_text(question)

    # Contract date questions.
    if any(
        keyword in normalized_question
        for keyword in [
            "contract",
            "expiry",
            "expires",
            "expiration",
        ]
    ):
        return retrieve_contracts(
            df,
            question,
            reference_date,
        )

    # Start with all supplier records.
    matching = df.copy()

    # Supplier name filter.
    supplier = find_supplier(df, question)

    if supplier:
        matching = matching[
            matching["supplier_name"] == supplier
        ]

    # Category filter.
    category = find_category(df, question)

    if category:
        matching = matching[
            matching["category"] == category
        ]

    # Region filter.
    region = find_region(df, question)

    if region:
        matching = matching[
            matching["region"] == region
        ]

    # Numerical threshold filter.
    numeric_column = find_numeric_column(question)

    threshold, operator = extract_threshold(question)

    if numeric_column and threshold is not None and operator:
        matching = apply_threshold(
            matching,
            numeric_column,
            threshold,
            operator,
        )

    # Notes-based keyword matching.
    notes_keywords = [
        "preferred",
        "reliable",
        "stable",
        "sla",
        "compliance",
        "price increase",
        "issues",
        "contract",
        "delivery",
    ]

    matched_notes = [
        keyword
        for keyword in notes_keywords
        if keyword in normalized_question
    ]

    for keyword in matched_notes:
        matching = matching[
            matching["notes"].str.contains(
                re.escape(keyword),
                case=False,
                na=False,
            )
        ]

    # Return all supplier records when the question asks for
    # the complete supplier list.
    if any(
        keyword in normalized_question
        for keyword in [
            "all suppliers",
            "list suppliers",
            "show suppliers",
            "supplier list",
            "all vendors",
        ]
    ):
        pass

    elif not (
        supplier
        or category
        or region
        or numeric_column
        or matched_notes
    ):
        return {
            "status": "needs_clarification",
            "message": (
                "I could not identify a supplier, category, region, "
                "risk score, price index, or supported filter. "
                "Please clarify what supplier information you need."
            ),
            "records": df.iloc[0:0].copy(),
            "source_ids": [],
        }

    if matching.empty:
        return {
            "status": "no_results",
            "message": "No supplier records match the requested conditions.",
            "records": matching,
            "source_ids": [],
        }

    # Ranking requests.
    if any(
        keyword in normalized_question
        for keyword in [
            "top",
            "highest",
            "most",
            "largest",
            "maximum",
        ]
    ):

        if numeric_column:
            matching = matching.sort_values(
                by=numeric_column,
                ascending=False,
            )

    elif any(
        keyword in normalized_question
        for keyword in [
            "lowest",
            "least",
            "smallest",
            "minimum",
        ]
    ):

        if numeric_column:
            matching = matching.sort_values(
                by=numeric_column,
                ascending=True,
            )

    # Extract requested number of results.
    limit_match = re.search(
        r"\btop\s+(\d+)\b",
        normalized_question,
    )

    if limit_match:
        limit = int(limit_match.group(1))

        if limit > 0:
            matching = matching.head(limit)

    # Aggregation requests.
    aggregation = None

    if any(
        keyword in normalized_question
        for keyword in [
            "average",
            "mean",
            "avg",
        ]
    ):
        aggregation = "average"

    elif any(
        keyword in normalized_question
        for keyword in [
            "total",
            "sum",
        ]
    ):
        aggregation = "sum"

    elif any(
        keyword in normalized_question
        for keyword in [
            "count",
            "how many",
            "number of",
        ]
    ):
        aggregation = "count"

    elif any(
        keyword in normalized_question
        for keyword in [
            "maximum",
            "highest value",
            "highest score",
        ]
    ):
        aggregation = "maximum"

    elif any(
        keyword in normalized_question
        for keyword in [
            "minimum",
            "lowest value",
            "lowest score",
        ]
    ):
        aggregation = "minimum"

    if aggregation:

        if aggregation == "count":
            result = {
                "aggregation": aggregation,
                "value": int(len(matching)),
            }

        elif numeric_column is None:
            return {
                "status": "needs_clarification",
                "message": (
                    "Please specify whether you want an average, "
                    "sum, maximum, or minimum of risk score "
                    "or price index."
                ),
                "records": matching,
                "source_ids": matching["record_id"].tolist(),
            }

        else:
            if aggregation == "average":
                value = float(matching[numeric_column].mean())

            elif aggregation == "sum":
                value = float(matching[numeric_column].sum())

            elif aggregation == "maximum":
                value = float(matching[numeric_column].max())

            else:
                value = float(matching[numeric_column].min())

            result = {
                "aggregation": aggregation,
                "column": numeric_column,
                "value": round(value, 4),
            }

        return {
            "status": "success",
            "operation": "aggregation",
            "result": result,
            "records": matching,
            "source_ids": matching["record_id"].tolist(),
        }

    return {
        "status": "success",
        "operation": "filter",
        "message": "Matching supplier records retrieved successfully.",
        "records": matching,
        "source_ids": matching["record_id"].tolist(),
    }