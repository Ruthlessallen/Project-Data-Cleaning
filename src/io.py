import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "dirty_data.csv"
PROCESSED_DATA_PATH = BASE_DIR / "data" / "processed"


def load_raw_data():
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo en {RAW_DATA_PATH}")
    return pd.read_csv(RAW_DATA_PATH)


def save_processed_data(df, filename="clean_data.csv"):
    PROCESSED_DATA_PATH.mkdir(parents=True, exist_ok=True)
    full_path = PROCESSED_DATA_PATH / filename
    df.to_csv(full_path, index=False, encoding="utf-8")
    print(f"Archivo guardado en: {full_path}")
