
import csv
from pathlib import Path

import pandas as pd

from app.config import SUPPLIER_CSV_PATH


EXPECTED_COLUMNS = [
    "supplier_name",
    "category",
    "region",
    "risk_score",
    "price_index",
    "contract_end_date",
    "notes",
]

NUMERIC_COLUMNS = [
    "risk_score",
    "price_index",
]


def load_suppliers(
    file_path: Path = SUPPLIER_CSV_PATH,
) -> pd.DataFrame:
    """
    Load and preprocess supplier records from the CSV file.

    The first six fields are treated as fixed columns.
    Any additional comma-separated fields are combined
    into the notes column to handle unquoted commas.
    """

    if not file_path.exists():
        raise FileNotFoundError(
            f"Supplier CSV file not found: {file_path}"
        )

    records = []

    try:
        with open(
            file_path,
            mode="r",
            encoding="utf-8-sig",
            newline="",
        ) as csv_file:

            reader = csv.reader(csv_file)

            header = next(reader, None)

            if header is None:
                raise ValueError("The supplier CSV file is empty.")

            header = [
                column.strip().lower()
                for column in header
            ]

            if header != EXPECTED_COLUMNS:
                raise ValueError(
                    "Invalid CSV structure.\n"
                    f"Expected columns: {EXPECTED_COLUMNS}\n"
                    f"Found columns: {header}"
                )

            for row_number, row in enumerate(reader, start=2):

                if not row or all(
                    not value.strip() for value in row
                ):
                    continue

                if len(row) < 6:
                    raise ValueError(
                        f"Invalid record at CSV line {row_number}. "
                        "At least six fields are required."
                    )

                # Preserve the first six fields.
                # Combine remaining fields into notes.
                fixed_fields = row[:6]

                notes_parts = row[6:]

                notes = ",".join(
                    part.strip() for part in notes_parts
                ).strip()

                record = {
                    "supplier_name": fixed_fields[0].strip(),
                    "category": fixed_fields[1].strip(),
                    "region": fixed_fields[2].strip(),
                    "risk_score": fixed_fields[3].strip(),
                    "price_index": fixed_fields[4].strip(),
                    "contract_end_date": fixed_fields[5].strip(),
                    "notes": notes,
                }

                records.append(record)

    except (csv.Error, UnicodeError) as error:
        raise ValueError(
            f"Unable to read supplier CSV: {error}"
        ) from error

    if not records:
        raise ValueError(
            "No supplier records were found in the CSV file."
        )

    df = pd.DataFrame(
        records,
        columns=EXPECTED_COLUMNS,
    )

    # Remove surrounding whitespace from text fields.
    text_columns = [
        "supplier_name",
        "category",
        "region",
        "notes",
    ]

    for column in text_columns:
        df[column] = df[column].fillna("").astype(str).str.strip()

    # Validate required supplier information.
    required_columns = [
        "supplier_name",
        "category",
        "region",
    ]

    for column in required_columns:
        if df[column].eq("").any():
            invalid_rows = (
                df.index[df[column].eq("")] + 2
            ).tolist()

            raise ValueError(
                f"Missing required values in '{column}' "
                f"at CSV lines: {invalid_rows}"
            )

    # Convert numerical columns.
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(
            df[column].replace("", pd.NA),
            errors="coerce",
        )

    # Validate numerical fields.
    for column in NUMERIC_COLUMNS:
        if df[column].isna().any():
            invalid_rows = (
                df.index[df[column].isna()] + 2
            ).tolist()

            raise ValueError(
                f"Invalid or missing values in '{column}' "
                f"at CSV lines: {invalid_rows}"
            )

        if not df[column].map(
            lambda value: pd.notna(value)
        ).all():
            raise ValueError(
                f"Non-numeric values found in '{column}'."
            )

    # Convert contract dates.
    # Missing dates remain NaT.
    df["contract_end_date"] = pd.to_datetime(
        df["contract_end_date"].replace("", pd.NA),
        errors="coerce",
    )

    # Distinguish genuinely missing dates from invalid dates.
    original_dates = [
        record["contract_end_date"]
        for record in records
    ]

    for index, original_date in enumerate(original_dates):
        if original_date and pd.isna(
            df.at[index, "contract_end_date"]
        ):
            raise ValueError(
                "Invalid contract_end_date at CSV line "
                f"{index + 2}: {original_date}"
            )

    # Add a stable record identifier for source attribution.
    df.insert(
        0,
        "record_id",
        [
            f"SUP-{index + 1:03d}"
            for index in range(len(df))
        ],
    )

    # Reset the DataFrame index.
    df.reset_index(drop=True, inplace=True)

    return df


def get_supplier_summary(df: pd.DataFrame) -> dict:
    """
    Return basic dataset statistics.
    """

    return {
        "total_suppliers": int(len(df)),
        "categories": sorted(
            df["category"].dropna().unique().tolist()
        ),
        "regions": sorted(
            df["region"].dropna().unique().tolist()
        ),
        "missing_contract_dates": int(
            df["contract_end_date"].isna().sum()
        ),
        "columns": EXPECTED_COLUMNS,
    }
