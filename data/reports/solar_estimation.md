# Phase 5 — Solar Energy Estimation

## Formula

The project uses the documented simplified estimate:

```text
Estimated Solar Generation (kWh)
= Solar Radiation (kWh/m²/day)
× Days in Month
× PV Capacity (kWp)
× Performance Ratio
```

## Unit Assumption

The supplied `Solar_Radiation_kWh_m2_day` is treated as average daily solar
radiation. Multiplying it by PV capacity in kWp and the unitless performance
ratio produces an estimated monthly kWh value.

## Configurable Inputs

- Default PV capacity: 100 kWp
- Default performance ratio: 0.80

Both values are assumptions, not verified campus specifications.

## Outputs

- Estimated monthly solar generation
- Solar contribution percentage
- Remaining electricity requirement
- Potential solar surplus

## Important Limitations

- Solar radiation is not measured campus solar generation.
- The estimate does not include shading, inverter losses, temperature losses,
  dust, curtailment, or a detailed PV module model.
- Future solar-radiation values must be forecast or explicitly assumed.
- Monthly results must not be interpreted as hourly renewable-energy dispatch.
