from pathlib import Path
import os

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = Path(os.getenv("OMNIRISK_DB_PATH", DATA_DIR / "omnirisk.duckdb"))
MODEL_PATH = Path(os.getenv("OMNIRISK_MODEL_PATH", PROJECT_ROOT / "models" / "isolation_forest.joblib"))
RANDOM_STATE = int(os.getenv("OMNIRISK_RANDOM_STATE", "42"))
