import os
from pathlib import Path

from dotenv import load_dotenv

# Get project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    AQ_BASE_URL = os.getenv("AQ_BASE_URL")

    AQ_USERNAME = os.getenv("AQ_USERNAME")

    AQ_PASSWORD = os.getenv("AQ_PASSWORD")

    EXCEL_FILE = PROJECT_ROOT / os.getenv("EXCEL_FILE", "TestData/Config.xlsx")
