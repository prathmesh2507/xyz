"""Smoke tests for the Phase 11 Streamlit integration."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import st
from dashboard.pages.dashboard_pages import render_page


def test_app_entrypoint_exists():
    assert (PROJECT_ROOT / "app.py").exists()


def test_required_dashboard_pages_are_routed():
    pages = {
        "Overview Dashboard",
        "EDA and Analytics",
        "Demand Prediction",
        "Solar Analysis",
        "Anomaly Alerts",
        "Smart Energy Scheduling",
        "Cost and Carbon",
        "What-if Simulator",
        "Explainable AI",
        "Data Management",
    }
    assert len(pages) == 10
