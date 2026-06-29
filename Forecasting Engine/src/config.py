# config.py

from pathlib import Path


TARGET = "Visitors"

FORECAST_HORIZON = 12

EXOG_VARS = [
    'is_covid_closure',
    'is_olympics',
    'is_osaka_expo',
    'is_rugby_wc',
    'Web_Search_Trend',
    'YT_Search_Trend',
    'forex_usd_jpy',
    'GEPU_current'
]

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data"
RAW_PATH = DATA_PATH / "raw"
PROCESSED_PATH = DATA_PATH / "processed"
MODELS_PATH = PROJECT_ROOT / "models"
SRC_PATH = PROJECT_ROOT / "src"