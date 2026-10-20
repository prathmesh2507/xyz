"""Final release acceptance checks."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import joblib

from src.data_loader import load_monthly_data


def test_raw_workbook_and_processed_data_exist():
    assert (PROJECT_ROOT / "data" / "raw" / "Green_Energy_Project_Dataset_Ready.xlsx").exists()
    assert (PROJECT_ROOT / "data" / "processed" / "monthly_processed.csv").exists()


def test_saved_model_can_be_loaded():
    model = joblib.load(PROJECT_ROOT / "models" / "demand_model.pkl")
    assert hasattr(model, "predict")


def test_required_final_reports_exist():
    required = [
        "dataset_inspection.md",
        "cleaning_log.md",
        "eda_findings.md",
        "demand_prediction_report.md",
        "solar_estimation.md",
        "anomaly_detection.md",
        "smart_scheduling.md",
        "cost_carbon.md",
        "what_if.md",
        "shap_explainability.md",
        "phase12_acceptance.md",
    ]
    reports = PROJECT_ROOT / "data" / "reports"
    assert all((reports / name).exists() for name in required)


def test_final_dataset_shape_and_target():
    data = load_monthly_data()
    assert data.shape == (68, 13)
    assert "Electricity_Consumption_kWh" in data.columns
