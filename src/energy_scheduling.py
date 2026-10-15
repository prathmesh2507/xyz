"""Simple monthly solar, battery, and grid energy allocation."""

from typing import Iterable

import pandas as pd

from config import DEFAULT_BATTERY_CAPACITY_KWH, DEFAULT_BATTERY_EFFICIENCY


def validate_scheduling_inputs(
    demand_kwh: Iterable[float],
    solar_kwh: Iterable[float],
    battery_capacity_kwh: float,
    battery_efficiency: float,
) -> None:
    """Reject negative energy values and invalid battery assumptions."""
    if battery_capacity_kwh < 0:
        raise ValueError("Battery capacity cannot be negative.")
    if not 0 < battery_efficiency <= 1:
        raise ValueError("Battery efficiency must be greater than 0 and at most 1.")
    if any(value < 0 for value in demand_kwh):
        raise ValueError("Demand cannot be negative.")
    if any(value < 0 for value in solar_kwh):
        raise ValueError("Solar generation cannot be negative.")


def create_monthly_schedule(
    data: pd.DataFrame,
    demand_column: str,
    solar_column: str,
    battery_capacity_kwh: float = DEFAULT_BATTERY_CAPACITY_KWH,
    battery_efficiency: float = DEFAULT_BATTERY_EFFICIENCY,
    initial_battery_kwh: float = 0.0,
) -> pd.DataFrame:
    """Create a conservative monthly energy-allocation table."""
    required = {demand_column, solar_column}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Missing scheduling columns: {sorted(missing)}")
    if initial_battery_kwh < 0:
        raise ValueError("Initial battery energy cannot be negative.")

    schedule = data.copy().sort_values("Month").reset_index(drop=True)
    demands = schedule[demand_column].astype(float).tolist()
    solar_values = schedule[solar_column].astype(float).tolist()
    validate_scheduling_inputs(
        demands,
        solar_values,
        battery_capacity_kwh,
        battery_efficiency,
    )
    if initial_battery_kwh > battery_capacity_kwh:
        raise ValueError("Initial battery energy exceeds battery capacity.")

    battery_soc = float(initial_battery_kwh)
    rows = []

    for _, row in schedule.iterrows():
        demand = float(row[demand_column])
        solar = float(row[solar_column])

        direct_solar = min(demand, solar)
        remaining_after_solar = max(demand - direct_solar, 0.0)
        solar_surplus = max(solar - direct_solar, 0.0)

        # Existing stored energy is used against a deficit. New surplus is not
        # discharged in the same month to avoid counting it twice.
        battery_delivered = min(
            remaining_after_solar,
            battery_soc * battery_efficiency,
        )
        if battery_delivered > 0:
            battery_soc -= battery_delivered / battery_efficiency
        battery_soc = max(battery_soc, 0.0)

        grid_required = max(
            remaining_after_solar - battery_delivered,
            0.0,
        )

        # If direct solar was insufficient, there cannot be surplus from the
        # same month. If surplus exists, charge only within capacity.
        charge_input = 0.0
        if solar_surplus > 0 and battery_soc < battery_capacity_kwh:
            charge_input = min(
                solar_surplus,
                (battery_capacity_kwh - battery_soc) / battery_efficiency,
            )
            battery_soc += charge_input * battery_efficiency

        solar_exported_or_unused = max(solar_surplus - charge_input, 0.0)
        battery_soc = min(battery_soc, battery_capacity_kwh)

        balance = (
            direct_solar
            + battery_delivered
            + grid_required
        )
        if abs(balance - demand) > 1e-6:
            raise RuntimeError("Monthly energy balance is inconsistent.")

        rows.append(
            {
                "Direct_Solar_kWh": direct_solar,
                "Solar_Surplus_kWh": solar_surplus,
                "Battery_Charge_Input_kWh": charge_input,
                "Battery_Energy_Delivered_kWh": battery_delivered,
                "Battery_SOC_kWh": battery_soc,
                "Grid_Required_kWh": grid_required,
                "Exported_or_Unstored_Solar_kWh": solar_exported_or_unused,
                "Monthly_Energy_Balance_kWh": balance,
            }
        )

    allocation = pd.concat(
        [schedule, pd.DataFrame(rows)],
        axis=1,
    )
    return allocation
