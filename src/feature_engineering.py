"""Leakage-safe time features for monthly demand forecasting."""

import numpy as np
import pandas as pd

from config import TARGET_COLUMN


def add_calendar_features(data: pd.DataFrame) -> pd.DataFrame:
    """Add calendar and cyclic month features."""
    engineered = data.copy()
    engineered["Month_Sin"] = np.sin(
        2 * np.pi * engineered["Month_Number"] / 12
    )
    engineered["Month_Cos"] = np.cos(
        2 * np.pi * engineered["Month_Number"] / 12
    )
    return engineered


def add_historical_consumption_features(data: pd.DataFrame) -> pd.DataFrame:
    """Add lag and rolling features using only past monthly observations."""
    engineered = data.copy().sort_values("Month").reset_index(drop=True)

    engineered["Consumption_Lag_1"] = engineered[TARGET_COLUMN].shift(1)
    engineered["Consumption_Lag_12"] = engineered[TARGET_COLUMN].shift(12)
    engineered["Consumption_Rolling_3"] = (
        engineered[TARGET_COLUMN].shift(1).rolling(window=3, min_periods=3).mean()
    )
    engineered["Consumption_Rolling_6"] = (
        engineered[TARGET_COLUMN].shift(1).rolling(window=6, min_periods=6).mean()
    )
    engineered["Consumption_Rolling_12"] = (
        engineered[TARGET_COLUMN].shift(1).rolling(window=12, min_periods=12).mean()
    )
    return engineered


def add_all_features(data: pd.DataFrame) -> pd.DataFrame:
    """Create calendar and historical features for model-ready data."""
    engineered = add_calendar_features(data)
    return add_historical_consumption_features(engineered)


def get_model_feature_columns() -> list[str]:
    """Return the allowed model feature columns."""
    return [
        "Month_Number",
        "Year",
        "Month_Sin",
        "Month_Cos",
        "Average_Temperature_C",
        "Average_Humidity_pct",
        "Rainfall_mm",
        "Solar_Radiation_kWh_m2_day",
        "Consumption_Lag_1",
        "Consumption_Lag_12",
        "Consumption_Rolling_3",
        "Consumption_Rolling_6",
        "Consumption_Rolling_12",
    ]
