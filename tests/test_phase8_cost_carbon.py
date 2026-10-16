"""Tests for configurable cost and carbon calculations."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import pytest

from src.cost_carbon import (
    analyze_cost_and_carbon,
    calculate_grid_cost,
    calculate_grid_emissions,
)


def test_zero_grid_usage_has_zero_cost_and_emissions():
    assert calculate_grid_cost(0, 8) == 0
    assert calculate_grid_emissions(0, 0.82) == 0


def test_cost_changes_with_tariff():
    assert calculate_grid_cost(100, 10) == 1000
    assert calculate_grid_cost(100, 12) == 1200


def test_emissions_change_with_factor():
    assert calculate_grid_emissions(100, 0.5) == 50
    assert calculate_grid_emissions(100, 1.0) == 100


def test_negative_values_are_rejected():
    with pytest.raises(ValueError):
        calculate_grid_cost(-1, 8)
    with pytest.raises(ValueError):
        calculate_grid_emissions(10, -0.1)


def test_monthly_analysis_uses_consistent_boundary():
    schedule = pd.DataFrame(
        {
            "Demand_kWh": [100.0, 200.0],
            "Grid_Required_kWh": [40.0, 100.0],
        }
    )
    result = analyze_cost_and_carbon(
        schedule,
        demand_column="Demand_kWh",
        tariff_inr_per_kwh=8,
        emission_factor=0.82,
    )
    assert result["Baseline_Cost_INR"].tolist() == [800.0, 1600.0]
    assert result["Estimated_Grid_Cost_INR"].tolist() == [320.0, 800.0]
    assert result["Potential_Cost_Savings_INR"].tolist() == [480.0, 800.0]
    assert result["Potential_Emission_Reduction_kgCO2e"].tolist() == pytest.approx(
        [49.2, 82.0]
    )


def test_grid_dependency_is_percentage():
    schedule = pd.DataFrame(
        {
            "Demand_kWh": [100.0],
            "Grid_Required_kWh": [25.0],
        }
    )
    result = analyze_cost_and_carbon(schedule, "Demand_kWh")
    assert result["Grid_Dependency_pct"].iloc[0] == 25
