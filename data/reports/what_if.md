# Phase 9 — What-if Scenario Simulator

## Scenario Engine

One scenario function combines the existing modules:

1. Adjust forecast demand.
2. Adjust the radiation resource or solar availability.
3. Recalculate solar generation from PV capacity and performance ratio.
4. Recalculate monthly battery and grid allocation.
5. Recalculate variable grid cost and carbon emissions.

## Supported Inputs

- Demand adjustment percentage
- Solar availability percentage
- PV capacity
- Performance ratio
- Battery capacity
- Battery efficiency
- Electricity tariff
- Grid emission factor

## Baseline

The baseline uses the project defaults:

- 100 kWp PV
- 80% performance ratio
- 200 kWh battery
- 90% battery efficiency
- INR 8/kWh tariff
- 0.82 kg CO2e/kWh grid factor

## Limitations

The simulator changes monthly planning assumptions. It does not optimize
equipment control in real time and is not an investment-payback model.
