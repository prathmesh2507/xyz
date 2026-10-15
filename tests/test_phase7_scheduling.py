"""Tests for Phase 7 monthly energy scheduling."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import pytest

from src.energy_scheduling import create_monthly_schedule


def test_direct_solar_and_grid_balance():
    data = pd.DataFrame(
        {
            "Month": [pd.Timestamp("2026-01-01")],
            "Demand_kWh": [100.0],
            "Solar_kWh": [60.0],
        }
    )
    result = create_monthly_schedule(
        data,
        "Demand_kWh",
        "Solar_kWh",
        battery_capacity_kwh=50,
        battery_efficiency=0.9,
    )
    row = result.iloc[0]
    assert row["Direct_Solar_kWh"] == 60
    assert row["Grid_Required_kWh"] == 40
    assert row["Battery_Energy_Delivered_kWh"] == 0


def test_solar_surplus_charges_battery_without_overflow():
    data = pd.DataFrame(
        {
            "Month": [pd.Timestamp("2026-01-01")],
            "Demand_kWh": [50.0],
            "Solar_kWh": [100.0],
        }
    )
    result = create_monthly_schedule(
        data,
        "Demand_kWh",
        "Solar_kWh",
        battery_capacity_kwh=20,
        battery_efficiency=0.8,
    )
    row = result.iloc[0]
    assert row["Battery_SOC_kWh"] <= 20
    assert row["Battery_Charge_Input_kWh"] == 25
    assert row["Battery_SOC_kWh"] == pytest.approx(20)
    assert row["Grid_Required_kWh"] == 0


def test_initial_battery_discharge_is_capacity_and_efficiency_safe():
    data = pd.DataFrame(
        {
            "Month": [pd.Timestamp("2026-01-01")],
            "Demand_kWh": [100.0],
            "Solar_kWh": [20.0],
        }
    )
    result = create_monthly_schedule(
        data,
        "Demand_kWh",
        "Solar_kWh",
        battery_capacity_kwh=100,
        battery_efficiency=0.9,
        initial_battery_kwh=50,
    )
    row = result.iloc[0]
    assert row["Battery_Energy_Delivered_kWh"] == pytest.approx(45)
    assert row["Battery_SOC_kWh"] == pytest.approx(0)
    assert row["Grid_Required_kWh"] == pytest.approx(35)


def test_battery_capacity_cannot_be_exceeded_across_months():
    data = pd.DataFrame(
        {
            "Month": pd.to_datetime(["2026-01-01", "2026-02-01"]),
            "Demand_kWh": [0.0, 0.0],
            "Solar_kWh": [100.0, 100.0],
        }
    )
    result = create_monthly_schedule(
        data,
        "Demand_kWh",
        "Solar_kWh",
        battery_capacity_kwh=40,
        battery_efficiency=0.8,
    )
    assert (result["Battery_SOC_kWh"] <= 40).all()
    assert (result["Grid_Required_kWh"] == 0).all()


def test_negative_inputs_are_rejected():
    data = pd.DataFrame(
        {
            "Month": [pd.Timestamp("2026-01-01")],
            "Demand_kWh": [-1.0],
            "Solar_kWh": [10.0],
        }
    )
    with pytest.raises(ValueError):
        create_monthly_schedule(data, "Demand_kWh", "Solar_kWh")


def test_initial_battery_cannot_exceed_capacity():
    data = pd.DataFrame(
        {
            "Month": [pd.Timestamp("2026-01-01")],
            "Demand_kWh": [100.0],
            "Solar_kWh": [20.0],
        }
    )
    with pytest.raises(ValueError):
        create_monthly_schedule(
            data,
            "Demand_kWh",
            "Solar_kWh",
            battery_capacity_kwh=10,
            initial_battery_kwh=20,
        )
