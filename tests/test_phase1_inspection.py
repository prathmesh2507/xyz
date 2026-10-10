"""Tests for Phase 1 dataset understanding and validation."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loader import load_monthly_data
from src.data_processing import (
    REQUIRED_COLUMNS,
    dataset_quality_report,
    validate_month_dates,
    validate_required_columns,
    validate_season_labels,
)


def test_required_columns_are_present():
    data = load_monthly_data()
    assert validate_required_columns(data) == []
    assert len(REQUIRED_COLUMNS) == 13


def test_month_continuity():
    data = load_monthly_data()
    result = validate_month_dates(data)
    assert result["record_count"] == 68
    assert result["invalid_date_count"] == 0
    assert result["duplicate_month_count"] == 0
    assert result["first_month"] == "2021-01"
    assert result["last_month"] == "2026-08"


def test_no_missing_or_duplicate_rows():
    data = load_monthly_data()
    assert data.isna().sum().sum() == 0
    assert data.duplicated().sum() == 0


def test_season_labels():
    data = load_monthly_data()
    assert validate_season_labels(data)["valid"]


def test_quality_report_has_required_sections():
    report = dataset_quality_report(load_monthly_data())
    assert report["shape"] == [68, 13]
    assert report["exact_duplicate_rows"] == 0
    assert report["month_validation"]["valid"]
