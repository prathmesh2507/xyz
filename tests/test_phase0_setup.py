"""Tests for Phase 0 project setup and dataset loading."""

from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import RAW_DATASET_PATH
from src.data_loader import (
    get_excel_sheet_names,
    load_data_notes,
    load_monthly_data,
)


def test_raw_dataset_exists():
    assert RAW_DATASET_PATH.exists()


def test_excel_sheet_names():
    assert get_excel_sheet_names() == ["Monthly Data", "Data Notes"]


def test_monthly_data_loads():
    data = load_monthly_data()
    assert data.shape == (68, 13)
    assert "Electricity_Consumption_kWh" in data.columns


def test_data_notes_loads():
    notes = load_data_notes()
    assert not notes.empty
