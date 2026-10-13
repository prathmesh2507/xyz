"""Monthly solar-generation estimates for the campus PV assumption."""

import pandas as pd

from config import DEFAULT_PERFORMANCE_RATIO, DEFAULT_PV_CAPACITY_KWP


def estimate_solar_generation(
    solar_radiation_kwh_m2_day: float,
    month: pd.Timestamp,
    pv_capacity_kwp: float = DEFAULT_PV_CAPACITY_KWP,
    performance_ratio: float = DEFAULT_PERFORMANCE_RATIO,
) -> float:
    """Estimate monthly generation using the documented simplified formula."""
    if solar_radiation_kwh_m2_day < 0:
        raise ValueError("Solar radiation cannot be negative.")
    if pv_capacity_kwp < 0:
        raise ValueError("PV capacity cannot be negative.")
    if not 0 <= performance_ratio <= 1:
        raise ValueError("Performance ratio must be between 0 and 1.")

    month = pd.Timestamp(month)
    days_in_month = month.days_in_month
    return (
        float(solar_radiation_kwh_m2_day)
        * days_in_month
        * float(pv_capacity_kwp)
        * float(performance_ratio)
    )


def estimate_solar_table(
    data: pd.DataFrame,
    demand_column: str,
    pv_capacity_kwp: float = DEFAULT_PV_CAPACITY_KWP,
    performance_ratio: float = DEFAULT_PERFORMANCE_RATIO,
) -> pd.DataFrame:
    """Calculate estimated solar energy and demand coverage by month."""
    required = {"Month", "Solar_Radiation_kWh_m2_day", demand_column}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Missing required solar columns: {sorted(missing)}")

    result = data.copy()
    result["Estimated_Solar_Generation_kWh"] = [
        estimate_solar_generation(
            radiation,
            month,
            pv_capacity_kwp,
            performance_ratio,
        )
        for radiation, month in zip(
            result["Solar_Radiation_kWh_m2_day"],
            result["Month"],
        )
    ]
    result["Solar_Contribution_pct"] = (
        result["Estimated_Solar_Generation_kWh"]
        .div(result[demand_column].clip(lower=0))
        .where(result[demand_column] > 0)
        .mul(100)
        .clip(lower=0)
    )
    result["Remaining_Electricity_kWh"] = (
        result[demand_column]
        - result["Estimated_Solar_Generation_kWh"]
    ).clip(lower=0)
    result["Potential_Solar_Surplus_kWh"] = (
        result["Estimated_Solar_Generation_kWh"]
        - result[demand_column]
    ).clip(lower=0)
    return result
