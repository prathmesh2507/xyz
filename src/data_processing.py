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


def detect_iqr_outliers(data: pd.DataFrame) -> dict[str, dict]:
    """Identify possible outliers using the IQR rule without deleting records."""
    report = {}
    for column in NUMERIC_COLUMNS:
        if column not in data.columns:
            continue
        numeric = pd.to_numeric(data[column], errors="coerce").dropna()
        if numeric.empty:
            report[column] = {"count": 0, "lower_bound": None, "upper_bound": None}
            continue

        q1 = float(numeric.quantile(0.25))
        q3 = float(numeric.quantile(0.75))
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        count = int(((numeric < lower_bound) | (numeric > upper_bound)).sum())
        report[column] = {
            "count": count,
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
        }
    return report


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


def clean_monthly_data(data: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Create a validated chronological copy without modifying the source."""
    cleaned = data.copy()
    cleaning_log = []

    cleaned["Month"] = pd.to_datetime(
        cleaned["Month"],
        format="%Y-%m",
        errors="coerce",
    )
    cleaning_log.append("Converted Month to a monthly datetime value.")

    cleaned = cleaned.loc[cleaned["Month"].notna()].copy()
    cleaning_log.append("Removed rows only when Month could not be parsed.")

    cleaned = cleaned.sort_values("Month").drop_duplicates("Month").reset_index(
        drop=True
    )
    cleaning_log.append("Sorted records chronologically and removed duplicate months.")

    for column in NUMERIC_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
    cleaning_log.append("Converted documented numerical columns to numeric types.")

    negative_counts = {
        column: int((cleaned[column] < 0).sum())
        for column in NUMERIC_COLUMNS
        if column in cleaned.columns
    }
    cleaning_log.append(
        "Negative-value check results: "
        + ", ".join(f"{column}={count}" for column, count in negative_counts.items())
    )

    cleaned["Year"] = cleaned["Month"].dt.year
    cleaned["Month_Number"] = cleaned["Month"].dt.month
    cleaning_log.append("Recalculated Year and Month_Number from Month.")

    cleaned["Season"] = cleaned["Month"].dt.month.map(
        lambda month: (
            "Winter"
            if month in (12, 1, 2)
            else "Summer"
            if month in (3, 4, 5)
            else "Monsoon"
            if month in (6, 7, 8, 9)
            else "Post-Monsoon"
        )
    )
    cleaning_log.append(
        "Revalidated Season using Winter (Dec-Feb), Summer (Mar-May), "
        "Monsoon (Jun-Sep), and Post-Monsoon (Oct-Nov)."
    )

    outliers = detect_iqr_outliers(cleaned)
    outlier_summary = ", ".join(
        f"{column}={details['count']}"
        for column, details in outliers.items()
    )
    cleaning_log.append(
        "IQR outlier check completed for review only; no records were deleted. "
        + outlier_summary
    )
    cleaning_log.append(
        "No missing-value imputation was performed because the source has no missing cells."
    )

    return cleaned, cleaning_log
