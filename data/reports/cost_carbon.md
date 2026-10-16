# Phase 8 — Cost and Carbon Analysis

## Configurable Assumptions

- Electricity tariff: INR 8/kWh (project default, not verified campus tariff)
- Grid emission factor: 0.82 kg CO2e/kWh (project default, not verified as
  a site-specific official factor)
- No fixed electricity charges are included.
- No demand charges, taxes, PV investment cost, battery cost, or export tariff
  is included.

The default factors are reproducible placeholders for scenario analysis. They
must not be described as verified facts.

## Cost Formula

```text
Grid Electricity Cost (INR)
= Grid Required (kWh) × Configured Tariff (INR/kWh)
```

## Carbon Formula

```text
Grid Emissions (kg CO2e)
= Grid Required (kWh) × Configured Emission Factor (kg CO2e/kWh)
```

## Comparisons

The baseline is 100% grid electricity. The scenario uses the monthly direct
solar and battery allocation. Potential savings and emission reductions are
estimated at the grid-variable-energy boundary.
