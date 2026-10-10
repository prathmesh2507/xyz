"""Central project configuration for paths and documented assumptions."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REPORTS_DATA_DIR = DATA_DIR / "reports"
MODELS_DIR = PROJECT_ROOT / "models"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
TESTS_DIR = PROJECT_ROOT / "tests"

RAW_DATASET_NAME = "Green_Energy_Project_Dataset_Ready.xlsx"
RAW_DATASET_PATH = RAW_DATA_DIR / RAW_DATASET_NAME
MONTHLY_SHEET = "Monthly Data"
DATA_NOTES_SHEET = "Data Notes"
TARGET_COLUMN = "Electricity_Consumption_kWh"

DEFAULT_PV_CAPACITY_KWP = 100.0
DEFAULT_PERFORMANCE_RATIO = 0.80
DEFAULT_BATTERY_CAPACITY_KWH = 200.0
DEFAULT_BATTERY_EFFICIENCY = 0.90
DEFAULT_TARIFF_INR_PER_KWH = 8.0
DEFAULT_GRID_EMISSION_FACTOR_KG_PER_KWH = 0.82


def ensure_project_directories() -> None:
    """Create directories used by the application without touching raw files."""
    for directory in (
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        REPORTS_DATA_DIR,
        MODELS_DIR,
        NOTEBOOKS_DIR,
        TESTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
