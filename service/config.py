"""Konfigurasi layanan AI Forecasting (selaras dengan konvensi fullstack/ai)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

SERVICE_DIR = Path(__file__).resolve().parent
ROOT_DIR = SERVICE_DIR.parent

AI_API_KEY = os.environ.get("AI_API_KEY", "")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")  
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")  

def resolve_model_path() -> Path:
    env_path = os.environ.get("MODEL_FORECASTING_PATH")
    if env_path:
        return Path(env_path)
    kandidat = [
        ROOT_DIR / "models" / "forecasting_berat.joblib",
        SERVICE_DIR / "model" / "forecasting_berat.joblib",
        SERVICE_DIR / "models" / "forecasting_berat.joblib",
    ]
    for p in kandidat:
        if p.exists():
            return p
    return kandidat[0]