"""Tests for Phase 9 what-if scenario calculations."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import pytest

from src.what_if import run_scenario


def get_forecast():
    forecast = pd.read_csv(
        PROJECT_ROOT / "data" / "reports" / "future_solar_estimates.csv",
        parse_dates=["Month"],
    )
    return forecast


def test_baseline_scenario_runs():
    result = run_scenario(get_forecast())
    totals = result["totals"]
    assert totals["demand_kWh"] > 0
    assert totals["grid_kWh"] >= 0
    assert totals["emissions_kgCO2e"] >= 0


def test_demand_increase_updates_demand_and_grid():
    baseline = run_scenario(get_forecast())
    modified = run_scenario(get_forecast(), demand_adjustment_pct=10)
    assert modified["totals"]["demand_kWh"] > baseline["totals"]["demand_kWh"]
    assert modified["totals"]["grid_kWh"] > baseline["totals"]["grid_kWh"]


def test_solar_capacity_increase_updates_solar():
    baseline = run_scenario(get_forecast())
    modified = run_scenario(get_forecast(), pv_capacity_kwp=120)
    assert modified["totals"]["solar_kWh"] > baseline["totals"]["solar_kWh"]


def test_solar_availability_reduction_reduces_solar():
    baseline = run_scenario(get_forecast())
    modified = run_scenario(get_forecast(), solar_availability_pct=-20)
    assert modified["totals"]["solar_kWh"] < baseline["totals"]["solar_kWh"]


def test_tariff_increase_changes_cost_but_not_grid():
    baseline = run_scenario(get_forecast())
    modified = run_scenario(get_forecast(), tariff_inr_per_kwh=10)
    assert modified["totals"]["cost_INR"] > baseline["totals"]["cost_INR"]
    assert (
        abs(modified["totals"]["grid_kWh"] - baseline["totals"]["grid_kWh"]) < 1e-9
    )


def test_invalid_demand_reduction_is_rejected():
    with pytest.raises(ValueError):
        run_scenario(get_forecast(), demand_adjustment_pct=-101)


def test_invalid_performance_ratio_is_rejected():
    with pytest.raises(ValueError):
        run_scenario(get_forecast(), performance_ratio=1.1)
