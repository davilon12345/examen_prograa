import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "sales-analytics-hub-final-exam-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://postgres:Davilon_123@localhost:5432/ventas",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_TIME_LIMIT = None

    SAMPLE_CSV_PATH = BASE_DIR / "data" / "ventas_supermercado.csv"
    UPLOAD_FOLDER = BASE_DIR / "data" / "imports"
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024
