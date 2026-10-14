"""Interpretable monthly consumption anomaly detection."""

import pandas as pd

from config import TARGET_COLUMN


def iqr_consumption_baseline(data: pd.DataFrame) -> dict:
    """Calculate overall IQR bounds for historical consumption."""
    values = pd.to_numeric(data[TARGET_COLUMN], errors="coerce").dropna()
    q1 = float(values.quantile(0.25))
    q3 = float(values.quantile(0.75))
    iqr = q3 - q1
    return {
        "expected_consumption": float(values.median()),
        "lower_bound": q1 - 1.5 * iqr,
        "upper_bound": q3 + 1.5 * iqr,
        "method": "IQR using the complete historical consumption distribution",
    }


def month_baseline_table(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate historical expected consumption for each calendar month."""
    result = data.copy()
    if "Month_Number" not in result.columns:
        result["Month_Number"] = pd.to_datetime(result["Month"]).dt.month

    monthly = (
        result.groupby("Month_Number")[TARGET_COLUMN]
        .agg(["median", "std"])
        .rename(columns={"median": "Expected_Consumption_kWh", "std": "Month_STD_kWh"})
    )
    result = result.merge(monthly, on="Month_Number", how="left")
    result["Deviation_kWh"] = (
        result[TARGET_COLUMN] - result["Expected_Consumption_kWh"]
    )
    result["Deviation_pct"] = (
        result["Deviation_kWh"]
        .div(result["Expected_Consumption_kWh"])
        .mul(100)
    )
    return result


def classify_alert(
    deviation_pct: float,
    residual_kwh: float | None = None,
    residual_std_kwh: float | None = None,
) -> tuple[str, str, str]:
    """Assign interpretable severity and a safe investigation recommendation."""
    absolute_pct = abs(float(deviation_pct))

    residual_alert = False
    if residual_kwh is not None and residual_std_kwh and residual_std_kwh > 0:
        residual_alert = abs(float(residual_kwh)) >= 2 * float(residual_std_kwh)

    if absolute_pct >= 15 or residual_alert:
        severity = "High"
    elif absolute_pct >= 8:
        severity = "Medium"
    elif absolute_pct >= 5:
        severity = "Low"
    else:
        return "Normal", "Normal", "No immediate review required; continue monitoring."

    if deviation_pct != 0:
        direction_value = float(deviation_pct)
    elif residual_kwh is not None:
        direction_value = float(residual_kwh)
    else:
        direction_value = 0.0
    direction = "High consumption" if direction_value > 0 else "Low consumption"
    recommendation = (
        "Review meter and billing records, operating schedules, and major changes "
        "in campus occupancy or equipment use."
    )
    return direction, severity, recommendation


def detect_anomalies(
    data: pd.DataFrame,
    residuals: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Generate an anomaly table using month baselines and optional residuals."""
    result = month_baseline_table(data)

    residual_lookup = None
    if residuals is not None:
        residual_lookup = {
            pd.Timestamp(month): float(residual)
            for month, residual in residuals.set_index("Month")[
                "Residual_kWh"
            ].items()
        }
        residual_std = (
            float(residual_lookup and pd.Series(residual_lookup.values()).std(ddof=1))
            if len(residual_lookup) > 1
            else None
        )
    else:
        residual_std = None

    alerts = []
    for _, row in result.iterrows():
        residual = None
        if residual_lookup is not None:
            residual = residual_lookup.get(pd.Timestamp(row["Month"]))

        direction, severity, recommendation = classify_alert(
            row["Deviation_pct"],
            residual_kwh=residual,
            residual_std_kwh=residual_std,
        )
        alerts.append(
            {
                "Alert_Type": direction,
                "Alert_Severity": severity,
                "Recommended_Investigation": recommendation,
                "Rule": (
                    "Calendar-month median baseline; 5/8/15 percent deviation thresholds"
                    + (
                        "; forecast residual rule uses 2 standard deviations"
                        if residual is not None
                        else ""
                    )
                ),
            }
        )

    alert_table = pd.DataFrame(alerts)
    return pd.concat([result, alert_table], axis=1)
