from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "wordtrainer.db"
SCHEMA_PATH = BASE_DIR / "db" / "schema.sql"
DEMO_DATA_PATH = BASE_DIR / "data" / "demodata.json"

SECRET_KEY = "wordtrainer-local-secret-key"

DEFAULT_LANGUAGES = [
    "английский",
    "немецкий",
    "французский",
    "испанский",
    "итальянский",
    "китайский",
]

CATEGORIES = [
    "существительное",
    "глагол",
    "прилагательное",
    "наречие",
    "другое",
]

DEFAULT_DAILY_NEW_LIMIT = 10

