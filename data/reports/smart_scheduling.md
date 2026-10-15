# Phase 7 — Smart Energy Scheduling

## Monthly Scheduling Logic

For each month:

1. Direct solar covers as much demand as possible.
2. Any remaining demand is supplied first from existing battery state of charge.
3. Any remaining electricity requirement becomes grid demand.
4. Solar surplus charges the battery only within remaining capacity.
5. Solar surplus not accepted by the battery is labeled exported or unstored.

This is a monthly planning model, not real-time or hourly battery dispatch.

## Battery Assumptions

- Default battery capacity: 200 kWh
- Default battery efficiency: 90%
- Default initial battery state of charge: 0 kWh
- Charging and discharging both account for the configured efficiency.

No same-month charging surplus is discharged because that would count the same
energy twice.

## Energy Balance

```text
Direct Solar + Battery Delivered + Grid Required = Monthly Demand
```

Battery state of charge remains between zero and configured capacity.
