"""Tests for monthly solar-generation estimates."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import pytest

from src.solar_estimation import estimate_solar_generation, estimate_solar_table


def test_january_31_day_calculation():
    generation = estimate_solar_generation(
        5.0,
        pd.Timestamp("2026-01-01"),
        pv_capacity_kwp=100,
        performance_ratio=0.8,
    )
    assert abs(generation - 12400) < 1e-9


def test_zero_capacity_produces_zero_generation():
    assert estimate_solar_generation(5.0, pd.Timestamp("2026-02-01"), 0, 0.8) == 0


def test_negative_capacity_is_rejected():
    with pytest.raises(ValueError):
        estimate_solar_generation(5.0, pd.Timestamp("2026-01-01"), -1, 0.8)


def test_invalid_performance_ratio_is_rejected():
    with pytest.raises(ValueError):
        estimate_solar_generation(5.0, pd.Timestamp("2026-01-01"), 100, 1.1)


def test_solar_table_respects_energy_balance():
    data = pd.DataFrame(
        {
            "Month": [pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01")],
            "Solar_Radiation_kWh_m2_day": [5.0, 6.0],
            "Demand_kWh": [10000.0, 5000.0],
        }
    )
    result = estimate_solar_table(
        data,
        demand_column="Demand_kWh",
        pv_capacity_kwp=100,
        performance_ratio=0.8,
    )
    assert (result["Remaining_Electricity_kWh"] >= 0).all()
    assert (result["Potential_Solar_Surplus_kWh"] >= 0).all()
    assert result["Remaining_Electricity_kWh"].iloc[0] == 0


def test_solar_generation_increases_with_capacity():
    low = estimate_solar_generation(5.0, pd.Timestamp("2026-01-01"), 100, 0.8)
    high = estimate_solar_generation(5.0, pd.Timestamp("2026-01-01"), 120, 0.8)
    assert high > low
