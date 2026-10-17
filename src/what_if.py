"""Reproducible what-if scenario calculations."""

import pandas as pd

from src.cost_carbon import analyze_cost_and_carbon
from src.energy_scheduling import create_monthly_schedule
from src.solar_estimation import estimate_solar_table


def run_scenario(
    forecast_data: pd.DataFrame,
    demand_adjustment_pct: float = 0.0,
    solar_availability_pct: float = 0.0,
    pv_capacity_kwp: float = 100.0,
    performance_ratio: float = 0.80,
    battery_capacity_kwh: float = 200.0,
    battery_efficiency: float = 0.90,
    tariff_inr_per_kwh: float = 8.0,
    emission_factor: float = 0.82,
) -> dict:
    """Run one baseline-compatible scenario and return table plus totals."""
    if demand_adjustment_pct < -100:
        raise ValueError("Demand adjustment cannot reduce demand below -100%.")
    if solar_availability_pct < -100:
        raise ValueError("Solar availability cannot be reduced below -100%.")
    if pv_capacity_kwp < 0:
        raise ValueError("PV capacity cannot be negative.")
    if not 0 <= performance_ratio <= 1:
        raise ValueError("Performance ratio must be between 0 and 1.")

    data = forecast_data.copy()
    if "Predicted_Consumption_kWh" not in data.columns:
        raise ValueError("Predicted_Consumption_kWh is required.")
    if "Solar_Radiation_kWh_m2_day" not in data.columns:
        raise ValueError("Solar_Radiation_kWh_m2_day is required.")

    demand_factor = 1 + demand_adjustment_pct / 100
    solar_factor = 1 + solar_availability_pct / 100
    data["Scenario_Demand_kWh"] = (
        data["Predicted_Consumption_kWh"].astype(float) * demand_factor
    )
    data["Scenario_Solar_Radiation_kWh_m2_day"] = (
        data["Solar_Radiation_kWh_m2_day"].astype(float) * solar_factor
    )
    if (data["Scenario_Demand_kWh"] < 0).any():
        raise ValueError("Scenario demand cannot be negative.")
    if (data["Scenario_Solar_Radiation_kWh_m2_day"] < 0).any():
        raise ValueError("Scenario solar availability cannot be negative.")

    solar_input = data.copy()
    solar_input["Solar_Radiation_kWh_m2_day"] = pd.to_numeric(
        solar_input["Scenario_Solar_Radiation_kWh_m2_day"],
        errors="raise",
    )
    solar_input["Scenario_Demand_kWh"] = (
        solar_input["Scenario_Demand_kWh"].clip(lower=0)
    )
    solar = estimate_solar_table(
        solar_input,
        demand_column="Scenario_Demand_kWh",
        pv_capacity_kwp=pv_capacity_kwp,
        performance_ratio=performance_ratio,
    )
    solar = solar.rename(
        columns={"Estimated_Solar_Generation_kWh": "Scenario_Solar_kWh"}
    )

    schedule_input = solar[
        ["Month", "Scenario_Demand_kWh", "Scenario_Solar_kWh"]
    ].copy()
    schedule = create_monthly_schedule(
        schedule_input,
        demand_column="Scenario_Demand_kWh",
        solar_column="Scenario_Solar_kWh",
        battery_capacity_kwh=battery_capacity_kwh,
        battery_efficiency=battery_efficiency,
        initial_battery_kwh=0.0,
    )
    analysis = analyze_cost_and_carbon(
        schedule,
        demand_column="Scenario_Demand_kWh",
        tariff_inr_per_kwh=tariff_inr_per_kwh,
        emission_factor=emission_factor,
    )

    totals = {
        "demand_kWh": float(analysis["Scenario_Demand_kWh"].sum()),
        "solar_kWh": float(analysis["Scenario_Solar_kWh"].sum()),
        "battery_delivered_kWh": float(
            analysis["Battery_Energy_Delivered_kWh"].sum()
        ),
        "grid_kWh": float(analysis["Grid_Required_kWh"].sum()),
        "cost_INR": float(analysis["Estimated_Grid_Cost_INR"].sum()),
        "cost_savings_INR": float(
            analysis["Potential_Cost_Savings_INR"].sum()
        ),
        "emissions_kgCO2e": float(
            analysis["Estimated_Emissions_kgCO2e"].sum()
        ),
        "emission_reduction_kgCO2e": float(
            analysis["Potential_Emission_Reduction_kgCO2e"].sum()
        ),
        "grid_dependency_pct": float(
            analysis["Grid_Required_kWh"].sum()
            / analysis["Scenario_Demand_kWh"].sum()
            * 100
            if analysis["Scenario_Demand_kWh"].sum() > 0
            else 0
        ),
    }
    return {
        "table": analysis,
        "totals": totals,
        "assumptions": {
            "demand_adjustment_pct": demand_adjustment_pct,
            "solar_availability_pct": solar_availability_pct,
            "pv_capacity_kwp": pv_capacity_kwp,
            "performance_ratio": performance_ratio,
            "battery_capacity_kwh": battery_capacity_kwh,
            "battery_efficiency": battery_efficiency,
            "tariff_inr_per_kwh": tariff_inr_per_kwh,
            "emission_factor": emission_factor,
        },
    }


def compare_scenario(
    forecast_data: pd.DataFrame,
    baseline: dict,
    **scenario_inputs,
) -> dict:
    """Compare a modified scenario against an already calculated baseline."""
    modified = run_scenario(forecast_data, **scenario_inputs)
    changes = {
        key: modified["totals"][key] - baseline["totals"][key]
        for key in modified["totals"]
    }
    return {
        "baseline": baseline,
        "modified": modified,
        "changes": changes,
    }
