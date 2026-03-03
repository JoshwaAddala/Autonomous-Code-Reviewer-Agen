import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
CLONE_DIR = BASE_DIR / "repos"
REPORT_DIR = BASE_DIR / "reports"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_TIMEOUT_SECONDS = int(os.getenv("OPENAI_TIMEOUT_SECONDS", "90"))
OPENAI_MAX_RETRIES = int(os.getenv("OPENAI_MAX_RETRIES", "2"))

MAX_REVIEW_CHARS = int(os.getenv("MAX_REVIEW_CHARS", "6000"))
MAX_FILE_BYTES = int(os.getenv("MAX_FILE_BYTES", "750000"))
MAX_FILES_TO_REVIEW = int(os.getenv("MAX_FILES_TO_REVIEW", "120"))

REVIEW_EXTENSIONS = (
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".cs",
    ".java",
    ".go",
    ".rs",
)
