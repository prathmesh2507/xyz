"""Configurable monthly cost and grid-emission estimates."""

import pandas as pd

from config import (
    DEFAULT_GRID_EMISSION_FACTOR_KG_PER_KWH,
    DEFAULT_TARIFF_INR_PER_KWH,
)


def validate_cost_inputs(
    tariff_inr_per_kwh: float,
    grid_emission_factor: float,
) -> None:
    """Reject negative tariff or emission factors."""
    if tariff_inr_per_kwh < 0:
        raise ValueError("Electricity tariff cannot be negative.")
    if grid_emission_factor < 0:
        raise ValueError("Grid emission factor cannot be negative.")


def calculate_grid_cost(
    grid_kwh: float | pd.Series,
    tariff_inr_per_kwh: float = DEFAULT_TARIFF_INR_PER_KWH,
) -> float | pd.Series:
    """Calculate variable grid-energy cost."""
    if tariff_inr_per_kwh < 0:
        raise ValueError("Electricity tariff cannot be negative.")
    if isinstance(grid_kwh, pd.Series):
        if (grid_kwh < 0).any():
            raise ValueError("Grid electricity cannot be negative.")
    elif grid_kwh < 0:
        raise ValueError("Grid electricity cannot be negative.")
    return grid_kwh * tariff_inr_per_kwh


def calculate_grid_emissions(
    grid_kwh: float | pd.Series,
    emission_factor: float = DEFAULT_GRID_EMISSION_FACTOR_KG_PER_KWH,
) -> float | pd.Series:
    """Calculate estimated grid electricity emissions in kg CO2e."""
    if emission_factor < 0:
        raise ValueError("Grid emission factor cannot be negative.")
    if isinstance(grid_kwh, pd.Series):
        if (grid_kwh < 0).any():
            raise ValueError("Grid electricity cannot be negative.")
    elif grid_kwh < 0:
        raise ValueError("Grid electricity cannot be negative.")
    return grid_kwh * emission_factor


def analyze_cost_and_carbon(
    schedule: pd.DataFrame,
    demand_column: str,
    grid_column: str = "Grid_Required_kWh",
    tariff_inr_per_kwh: float = DEFAULT_TARIFF_INR_PER_KWH,
    emission_factor: float = DEFAULT_GRID_EMISSION_FACTOR_KG_PER_KWH,
) -> pd.DataFrame:
    """Add cost and carbon estimates to a monthly energy schedule."""
    required = {demand_column, grid_column}
    missing = required.difference(schedule.columns)
    if missing:
        raise ValueError(f"Missing cost/carbon columns: {sorted(missing)}")
    validate_cost_inputs(tariff_inr_per_kwh, emission_factor)

    result = schedule.copy()
    demand = result[demand_column].astype(float)
    grid = result[grid_column].astype(float)
    if (demand < 0).any() or (grid < 0).any():
        raise ValueError("Demand and grid requirement must be nonnegative.")

    result["Baseline_Grid_kWh"] = demand
    result["Baseline_Cost_INR"] = calculate_grid_cost(
        demand,
        tariff_inr_per_kwh,
    )
    result["Estimated_Grid_Cost_INR"] = calculate_grid_cost(
        grid,
        tariff_inr_per_kwh,
    )
    result["Potential_Cost_Savings_INR"] = (
        result["Baseline_Cost_INR"] - result["Estimated_Grid_Cost_INR"]
    )
    result["Grid_Dependency_pct"] = (
        grid.div(demand.clip(lower=0))
        .where(demand > 0)
        .mul(100)
        .clip(lower=0)
    )
    result["Baseline_Emissions_kgCO2e"] = calculate_grid_emissions(
        demand,
        emission_factor,
    )
    result["Estimated_Emissions_kgCO2e"] = calculate_grid_emissions(
        grid,
        emission_factor,
    )
    result["Potential_Emission_Reduction_kgCO2e"] = (
        result["Baseline_Emissions_kgCO2e"]
        - result["Estimated_Emissions_kgCO2e"]
    )
    return result
