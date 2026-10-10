"""Dataset validation and inspection helpers."""

from typing import Iterable

import numpy as np
import pandas as pd

from config import TARGET_COLUMN


REQUIRED_COLUMNS = (
    "Month",
    TARGET_COLUMN,
    "Average_Daily_Consumption_kWh",
    "Peak_Load_kW",
    "Estimated_Electricity_Bill_INR",
    "Average_Temperature_C",
    "Average_Humidity_pct",
    "Rainfall_mm",
    "Solar_Radiation_kWh_m2_day",
    "Year",
    "Month_Number",
    "Season",
    "Weather_Data_Status",
)

NUMERIC_COLUMNS = (
    TARGET_COLUMN,
    "Average_Daily_Consumption_kWh",
    "Peak_Load_kW",
    "Estimated_Electricity_Bill_INR",
    "Average_Temperature_C",
    "Average_Humidity_pct",
    "Rainfall_mm",
    "Solar_Radiation_kWh_m2_day",
    "Year",
    "Month_Number",
)


def validate_required_columns(
    data: pd.DataFrame,
    required_columns: Iterable[str] = REQUIRED_COLUMNS,
) -> list[str]:
    """Return missing required columns."""
    return [column for column in required_columns if column not in data.columns]


def validate_month_dates(data: pd.DataFrame) -> dict:
    """Validate Month values, uniqueness, and chronological continuity."""
    if "Month" not in data.columns:
        return {
            "valid": False,
            "error": "Month column is missing.",
        }

    parsed = pd.to_datetime(data["Month"], format="%Y-%m", errors="coerce")
    valid_dates = parsed.dropna()

    expected = None
    if len(valid_dates) == len(parsed) and len(parsed) > 0:
        expected = pd.date_range(
            start=valid_dates.min(),
            end=valid_dates.max(),
            freq="MS",
        )

    expected_count = len(expected) if expected is not None else 0
    actual_unique_count = parsed.nunique()

    is_continuous = (
        expected is not None
        and len(valid_dates) == len(parsed)
        and parsed.is_unique
        and expected_count == actual_unique_count
        and set(parsed) == set(expected)
    )

    return {
        "valid": is_continuous,
        "invalid_date_count": int(parsed.isna().sum()),
        "duplicate_month_count": int(parsed.duplicated().sum()),
        "unique_month_count": int(actual_unique_count),
        "record_count": int(len(parsed)),
        "first_month": valid_dates.min().strftime("%Y-%m") if len(valid_dates) else None,
        "last_month": valid_dates.max().strftime("%Y-%m") if len(valid_dates) else None,
        "expected_month_count": expected_count,
    }


def validate_numeric_values(data: pd.DataFrame) -> dict[str, dict]:
    """Check numeric columns for missing, non-numeric, and negative values."""
    report = {}
    for column in NUMERIC_COLUMNS:
        if column not in data.columns:
            report[column] = {"error": "Column is missing"}
            continue

        numeric = pd.to_numeric(data[column], errors="coerce")
        report[column] = {
            "missing_count": int(numeric.isna().sum()),
            "negative_count": int((numeric < 0).sum()),
            "minimum": float(numeric.min()) if numeric.notna().any() else None,
            "maximum": float(numeric.max()) if numeric.notna().any() else None,
        }
    return report


def validate_season_labels(data: pd.DataFrame) -> dict:
    """Compare supplied season labels against calendar-month definitions."""
    if "Month" not in data.columns or "Season" not in data.columns:
        return {"valid": False, "error": "Month or Season column is missing"}

    parsed = pd.to_datetime(data["Month"], format="%Y-%m", errors="coerce")

    def expected_season(month_number: int) -> str:
        if month_number in (12, 1, 2):
            return "Winter"
        if month_number in (3, 4, 5):
            return "Summer"
        if month_number in (6, 7, 8, 9):
            return "Monsoon"
        return "Post-Monsoon"

    expected = parsed.dt.month.map(expected_season)
    mismatches = int((expected != data["Season"]).sum())
    return {
        "valid": mismatches == 0,
        "mismatch_count": mismatches,
        "supplied_value_counts": data["Season"].value_counts().to_dict(),
    }


def validate_derived_fields(data: pd.DataFrame) -> dict:
    """Compare supplied average-daily and calendar-derived fields."""
    result = {}

    if "Month" in data.columns:
        parsed = pd.to_datetime(data["Month"], format="%Y-%m", errors="coerce")
        year_mismatches = (
            int((parsed.dt.year != data["Year"]).sum())
            if "Year" in data.columns
            else None
        )
        month_mismatches = (
            int((parsed.dt.month != data["Month_Number"]).sum())
            if "Month_Number" in data.columns
            else None
        )
        result["year_mismatch_count"] = year_mismatches
        result["month_number_mismatch_count"] = month_mismatches

    if (
        "Month" in data.columns
        and TARGET_COLUMN in data.columns
        and "Average_Daily_Consumption_kWh" in data.columns
    ):
        parsed = pd.to_datetime(data["Month"], format="%Y-%m", errors="coerce")
        days = parsed.dt.days_in_month
        recalculated = data[TARGET_COLUMN].divide(days)
        difference = (
            recalculated
            - pd.to_numeric(data["Average_Daily_Consumption_kWh"], errors="coerce")
        ).abs()
        result["average_daily_max_absolute_difference"] = (
            float(difference.max()) if difference.notna().any() else None
        )
        result["average_daily_mismatch_over_1_kwh"] = int(
            (difference > 1.0).sum()
        )

    return result


def dataset_quality_report(data: pd.DataFrame) -> dict:
    """Build a concise Phase 1 quality report."""
    return {
        "shape": list(data.shape),
        "missing_values": data.isna().sum().to_dict(),
        "exact_duplicate_rows": int(data.duplicated().sum()),
        "missing_required_columns": validate_required_columns(data),
        "month_validation": validate_month_dates(data),
        "numeric_validation": validate_numeric_values(data),
        "season_validation": validate_season_labels(data),
        "derived_field_validation": validate_derived_fields(data),
        "descriptive_statistics": data.describe(include="all").replace(
            {np.nan: None}
        ).to_dict(),
    }
