"""Reusable exploratory data analysis calculations and Plotly charts."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


CONSUMPTION = "Electricity_Consumption_kWh"


def consumption_summary(data: pd.DataFrame) -> dict:
    """Calculate key monthly consumption statistics."""
    maximum = data.loc[data[CONSUMPTION].idxmax()]
    minimum = data.loc[data[CONSUMPTION].idxmin()]
    return {
        "average_kwh": float(data[CONSUMPTION].mean()),
        "maximum_kwh": float(maximum[CONSUMPTION]),
        "maximum_month": str(maximum["Month"]),
        "minimum_kwh": float(minimum[CONSUMPTION]),
        "minimum_month": str(minimum["Month"]),
        "average_daily_kwh": float(data["Average_Daily_Consumption_kWh"].mean()),
    }


def seasonal_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Return average consumption and peak load by season."""
    return (
        data.groupby("Season", as_index=False)
        .agg(
            Average_Consumption_kWh=(CONSUMPTION, "mean"),
            Average_Peak_Load_kW=("Peak_Load_kW", "mean"),
            Record_Count=(CONSUMPTION, "size"),
        )
        .sort_values("Average_Consumption_kWh", ascending=False)
    )


def yearly_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Return annual average, maximum, and total consumption."""
    return (
        data.groupby("Year", as_index=False)
        .agg(
            Total_Consumption_kWh=(CONSUMPTION, "sum"),
            Average_Consumption_kWh=(CONSUMPTION, "mean"),
            Maximum_Peak_Load_kW=("Peak_Load_kW", "max"),
            Month_Count=(CONSUMPTION, "size"),
        )
    )


def correlation_matrix(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate correlations for numeric energy and weather columns."""
    columns = [
        CONSUMPTION,
        "Peak_Load_kW",
        "Average_Temperature_C",
        "Average_Humidity_pct",
        "Rainfall_mm",
        "Solar_Radiation_kWh_m2_day",
        "Estimated_Electricity_Bill_INR",
    ]
    return data[columns].corr()


def consumption_trend_chart(data: pd.DataFrame):
    """Create an interactive monthly electricity-consumption chart."""
    figure = px.line(
        data,
        x="Month",
        y=CONSUMPTION,
        title="Monthly Electricity Consumption",
        markers=True,
        labels={
            "Month": "Month",
            CONSUMPTION: "Electricity Consumption (kWh)",
        },
    )
    figure.update_layout(hovermode="x unified")
    return figure


def seasonal_chart(data: pd.DataFrame):
    """Create an interactive average consumption-by-season chart."""
    summary = seasonal_summary(data)
    figure = px.bar(
        summary,
        x="Season",
        y="Average_Consumption_kWh",
        text_auto=".0f",
        title="Average Electricity Consumption by Season",
        labels={
            "Season": "Season",
            "Average_Consumption_kWh": "Average Consumption (kWh/month)",
        },
        color="Season",
    )
    return figure


def weather_chart(data: pd.DataFrame, weather_column: str):
    """Create a scatter chart comparing weather and electricity consumption."""
    units = {
        "Average_Temperature_C": "Average Temperature (degrees C)",
        "Average_Humidity_pct": "Average Humidity (%)",
        "Rainfall_mm": "Rainfall (mm)",
        "Solar_Radiation_kWh_m2_day": "Solar Radiation (kWh/m2/day)",
    }
    figure = px.scatter(
        data,
        x=weather_column,
        y=CONSUMPTION,
        color="Season",
        hover_data=["Month", "Peak_Load_kW"],
        title=f"{units[weather_column]} vs Electricity Consumption",
        labels={
            weather_column: units[weather_column],
            CONSUMPTION: "Electricity Consumption (kWh)",
        },
    )
    return figure


def correlation_heatmap(data: pd.DataFrame):
    """Create an interactive correlation heatmap."""
    correlations = correlation_matrix(data)
    figure = px.imshow(
        correlations,
        text_auto=".2f",
        color_continuous_scale="RdYlGn",
        zmin=-1,
        zmax=1,
        title="Correlation Between Energy and Weather Variables",
        labels={"color": "Correlation"},
    )
    return figure


def peak_load_chart(data: pd.DataFrame):
    """Create an interactive monthly peak-load chart."""
    figure = px.line(
        data,
        x="Month",
        y="Peak_Load_kW",
        title="Monthly Peak Load",
        markers=True,
        labels={"Month": "Month", "Peak_Load_kW": "Peak Load (kW)"},
    )
    return figure


def bill_chart(data: pd.DataFrame):
    """Create an interactive estimated-bill trend chart."""
    figure = px.line(
        data,
        x="Month",
        y="Estimated_Electricity_Bill_INR",
        title="Estimated Monthly Electricity Bill",
        markers=True,
        labels={
            "Month": "Month",
            "Estimated_Electricity_Bill_INR": "Estimated Bill (INR)",
        },
    )
    figure.update_layout(
        annotations=[
            go.layout.Annotation(
                text="Bill values are workbook estimates, not verified utility bills.",
                xref="paper",
                yref="paper",
                x=0,
                y=-0.25,
                showarrow=False,
            )
        ]
    )
    return figure


def consumption_distribution_chart(data: pd.DataFrame):
    """Create a histogram of monthly electricity consumption."""
    figure = px.histogram(
        data,
        x=CONSUMPTION,
        nbins=15,
        title="Distribution of Monthly Electricity Consumption",
        labels={CONSUMPTION: "Electricity Consumption (kWh)"},
    )
    return figure
