
import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root
ENV_FILE = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_FILE)

# Gemini configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
).strip()

# Dataset configuration
DATA_DIR = BASE_DIR / "app" / "data"
SUPPLIER_CSV_PATH = DATA_DIR / "suppliers.csv"

# Application configuration
APP_NAME = "Procurement Insight Assistant"
APP_VERSION = "1.0.0"


def validate_configuration() -> None:
    """
    Validate the application configuration.
    """

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Please configure it in the .env file."
        )

    if not SUPPLIER_CSV_PATH.exists():
        raise FileNotFoundError(
            f"Supplier dataset not found: {SUPPLIER_CSV_PATH}"
        )
