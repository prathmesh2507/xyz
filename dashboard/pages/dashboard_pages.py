"""All Streamlit dashboard page renderers."""

from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.cards import metric_row
from src.anomaly_detection import detect_anomalies, iqr_consumption_baseline
from src.cost_carbon import analyze_cost_and_carbon
from src.data_loader import get_excel_sheet_names, load_monthly_data
from src.data_processing import clean_monthly_data, dataset_quality_report
from src.demand_prediction import (
    chronological_train_test_split,
    forecast_future_months,
)
from src.eda import (
    consumption_summary,
    consumption_trend_chart,
    seasonal_chart,
    weather_chart,
    correlation_heatmap,
    peak_load_chart,
    bill_chart,
    consumption_distribution_chart,
)
from src.energy_scheduling import create_monthly_schedule
from src.explainability import (
    calculate_shap_values,
    global_shap_chart,
    individual_shap_table,
    load_demand_model,
    plain_language_explanation,
)
from src.solar_estimation import estimate_solar_table
from src.what_if import run_scenario


@st.cache_data
def load_dashboard_data():
    source = load_monthly_data()
    cleaned, log = clean_monthly_data(source)
    return source, cleaned, log


@st.cache_resource
def load_saved_model():
    return load_demand_model()


def historical_values(cleaned):
    cleaned = cleaned.copy()
    cleaned["Demand_kWh"] = cleaned["Electricity_Consumption_kWh"]
    return estimate_solar_table(cleaned, "Demand_kWh")


def render_overview():
    st.title("Overview Dashboard")
    source, cleaned, _ = load_dashboard_data()
    summary = consumption_summary(cleaned)
    forecast = pd.read_csv(
        "data/reports/future_demand_forecast.csv",
        parse_dates=["Month"],
    )
    schedule = pd.read_csv(
        "data/reports/monthly_energy_schedule.csv",
        parse_dates=["Month"],
    )
    cost = pd.read_csv(
        "data/reports/cost_carbon_results.csv",
        parse_dates=["Month"],
    )
    anomalies = pd.read_csv(
        "data/reports/monthly_anomaly_alerts.csv",
        parse_dates=["Month"],
    )

    metric_row(
        [
            ("Historical average", f"{summary['average_kwh']:,.0f} kWh"),
            ("Latest forecast", f"{forecast.iloc[0]['Predicted_Consumption_kWh']:,.0f} kWh"),
            ("Grid dependency", f"{cost['Grid_Dependency_pct'].mean():.1f}%"),
            ("Anomaly alerts", str((anomalies["Alert_Severity"] != "Normal").sum())),
        ]
    )
    st.plotly_chart(consumption_trend_chart(cleaned), use_container_width=True)
    st.caption("Historical consumption is shown as actual/workbook-supplied monthly data.")


def render_eda():
    st.title("EDA and Analytics")
    _, cleaned, _ = load_dashboard_data()
    tab1, tab2, tab3 = st.tabs(["Trends", "Weather", "Cost and Distribution"])

    with tab1:
        st.plotly_chart(consumption_trend_chart(cleaned), use_container_width=True)
        st.plotly_chart(seasonal_chart(cleaned), use_container_width=True)
        st.plotly_chart(peak_load_chart(cleaned), use_container_width=True)

    with tab2:
        weather = st.selectbox(
            "Weather variable",
            [
                "Average_Temperature_C",
                "Average_Humidity_pct",
                "Rainfall_mm",
                "Solar_Radiation_kWh_m2_day",
            ],
        )
        st.plotly_chart(weather_chart(cleaned, weather), use_container_width=True)
        st.plotly_chart(correlation_heatmap(cleaned), use_container_width=True)

    with tab3:
        st.plotly_chart(bill_chart(cleaned), use_container_width=True)
        st.plotly_chart(consumption_distribution_chart(cleaned), use_container_width=True)


def render_prediction():
    st.title("Electricity Demand Prediction")
    source, cleaned, _ = load_dashboard_data()
    horizon = st.slider("Future forecast horizon (months)", 1, 24, 12)
    model = load_saved_model()
    forecast = forecast_future_months(cleaned, model, horizon)

    metric_row(
        [
            ("Selected model", "Gradient Boosting"),
            ("Holdout MAE", "942 kWh"),
            ("Holdout MAPE", "1.97%"),
            ("Holdout R²", "0.955"),
        ]
    )
    chart = px.line(
        forecast,
        x="Month",
        y="Predicted_Consumption_kWh",
        title="Future Monthly Electricity Demand Forecast",
        markers=True,
        labels={
            "Month": "Forecast Month",
            "Predicted_Consumption_kWh": "Predicted Demand (kWh)",
        },
    )
    st.plotly_chart(chart, use_container_width=True)
    st.dataframe(
        forecast.assign(
            Predicted_Consumption_kWh=lambda frame:
                frame["Predicted_Consumption_kWh"].round(0)
        ),
        use_container_width=True,
    )
    st.caption(
        "Predictions are estimates generated without future actual consumption "
        "or future observed weather."
    )


def render_solar():
    st.title("Solar Energy Analysis")
    _, cleaned, _ = load_dashboard_data()
    capacity = st.slider("PV capacity (kWp)", 0.0, 1000.0, 100.0, 10.0)
    performance = st.slider("Performance ratio", 0.0, 1.0, 0.80, 0.01)

    solar = historical_values(cleaned)
    from src.solar_estimation import estimate_solar_table

    solar = estimate_solar_table(
        solar.assign(Demand_kWh=cleaned["Electricity_Consumption_kWh"]),
        "Demand_kWh",
        pv_capacity_kwp=capacity,
        performance_ratio=performance,
    )
    chart = px.line(
        solar,
        x="Month",
        y=["Demand_kWh", "Estimated_Solar_Generation_kWh"],
        title="Historical Demand vs Estimated Solar Generation",
        labels={"value": "Energy (kWh)", "Month": "Month", "variable": "Series"},
    )
    st.plotly_chart(chart, use_container_width=True)
    metric_row(
        [
            ("Estimated solar", f"{solar['Estimated_Solar_Generation_kWh'].sum():,.0f} kWh"),
            ("Average contribution", f"{solar['Solar_Contribution_pct'].mean():.1f}%"),
            ("Estimated surplus", f"{solar['Potential_Solar_Surplus_kWh'].sum():,.0f} kWh"),
        ]
    )
    st.dataframe(
        solar[
            [
                "Month",
                "Demand_kWh",
                "Estimated_Solar_Generation_kWh",
                "Solar_Contribution_pct",
                "Remaining_Electricity_kWh",
                "Potential_Solar_Surplus_kWh",
            ]
        ],
        use_container_width=True,
    )
    st.caption("Solar values are estimates, not measured generation.")


def render_anomalies():
    st.title("Anomaly Detection and Alerts")
    _, cleaned, _ = load_dashboard_data()
    residuals = pd.read_csv(
        "data/reports/demand_holdout_predictions.csv",
        parse_dates=["Month"],
    )
    anomalies = detect_anomalies(cleaned, residuals)
    severity_filter = st.selectbox(
        "Severity",
        ["All", "High", "Medium", "Low", "Normal"],
    )
    shown = anomalies if severity_filter == "All" else anomalies[
        anomalies["Alert_Severity"] == severity_filter
    ]

    chart = px.scatter(
        shown,
        x="Month",
        y="Electricity_Consumption_kWh",
        color="Alert_Severity",
        title="Consumption with Anomaly Severity",
        labels={
            "Month": "Month",
            "Electricity_Consumption_kWh": "Actual Consumption (kWh)",
        },
    )
    st.plotly_chart(chart, use_container_width=True)
    st.dataframe(
        shown[
            [
                "Month",
                "Electricity_Consumption_kWh",
                "Expected_Consumption_kWh",
                "Deviation_pct",
                "Alert_Type",
                "Alert_Severity",
                "Recommended_Investigation",
            ]
        ],
        use_container_width=True,
    )
    st.caption(
        "An anomaly indicates deviation from a defined baseline; it does not prove "
        "equipment failure or electricity theft."
    )


def render_scheduling():
    st.title("Smart Energy Scheduling")
    future_solar = pd.read_csv(
        "data/reports/future_solar_estimates.csv",
        parse_dates=["Month"],
    )
    battery_capacity = st.slider("Battery capacity (kWh)", 0.0, 2000.0, 200.0, 50.0)
    battery_efficiency = st.slider("Battery efficiency", 0.0, 1.0, 0.90, 0.01)
    schedule = create_monthly_schedule(
        future_solar,
        "Predicted_Consumption_kWh",
        "Estimated_Solar_Generation_kWh",
        battery_capacity_kwh=battery_capacity,
        battery_efficiency=battery_efficiency,
    )

    chart = px.bar(
        schedule,
        x="Month",
        y=["Direct_Solar_kWh", "Battery_Energy_Delivered_kWh", "Grid_Required_kWh"],
        title="Monthly Energy Allocation",
        labels={"value": "Energy (kWh)", "variable": "Source"},
        barmode="stack",
    )
    st.plotly_chart(chart, use_container_width=True)
    metric_row(
        [
            ("Direct solar", f"{schedule['Direct_Solar_kWh'].sum():,.0f} kWh"),
            ("Battery delivered", f"{schedule['Battery_Energy_Delivered_kWh'].sum():,.0f} kWh"),
            ("Grid required", f"{schedule['Grid_Required_kWh'].sum():,.0f} kWh"),
        ]
    )
    st.dataframe(schedule, use_container_width=True)
    st.caption("Monthly planning estimates, not real-time battery control.")


def render_cost():
    st.title("Cost and Carbon Analysis")
    schedule = pd.read_csv(
        "data/reports/monthly_energy_schedule.csv",
        parse_dates=["Month"],
    )
    tariff = st.number_input("Grid tariff (INR/kWh)", 0.0, 100.0, 8.0, 0.5)
    factor = st.number_input(
        "Grid emission factor (kg CO2e/kWh)",
        0.0,
        5.0,
        0.82,
        0.01,
    )
    result = analyze_cost_and_carbon(
        schedule,
        "Predicted_Consumption_kWh",
        tariff_inr_per_kwh=tariff,
        emission_factor=factor,
    )
    metric_row(
        [
            ("Baseline cost", f"INR {result['Baseline_Cost_INR'].sum():,.0f}"),
            ("Scenario cost", f"INR {result['Estimated_Grid_Cost_INR'].sum():,.0f}"),
            ("Potential savings", f"INR {result['Potential_Cost_Savings_INR'].sum():,.0f}"),
            ("Emission reduction", f"{result['Potential_Emission_Reduction_kgCO2e'].sum():,.0f} kg"),
        ]
    )
    st.plotly_chart(
        px.bar(
            result,
            x="Month",
            y=["Baseline_Cost_INR", "Estimated_Grid_Cost_INR"],
            title="Monthly Grid Cost Comparison",
            barmode="group",
            labels={"value": "Cost (INR)", "variable": "Scenario"},
        ),
        use_container_width=True,
    )
    st.caption(
        "Simplified variable-energy-cost estimates. Fixed charges, taxes, and "
        "investment costs are excluded."
    )


def render_scenario():
    st.title("What-if Scenario Simulator")
    forecast = pd.read_csv(
        "data/reports/future_solar_estimates.csv",
        parse_dates=["Month"],
    )
    with st.sidebar:
        demand = st.slider("Demand adjustment (%)", -50.0, 50.0, 0.0, 1.0)
        solar_availability = st.slider("Solar availability (%)", -100.0, 100.0, 0.0, 1.0)
        pv_capacity = st.slider("PV capacity (kWp)", 0.0, 1000.0, 100.0, 10.0)
        performance = st.slider("Performance ratio", 0.0, 1.0, 0.80, 0.01)
        battery_capacity = st.slider("Battery capacity (kWh)", 0.0, 2000.0, 200.0, 50.0)
        battery_efficiency = st.slider("Battery efficiency", 0.0, 1.0, 0.90, 0.01)
        tariff = st.number_input("Tariff (INR/kWh)", 0.0, 100.0, 8.0, 0.5)
        emission_factor = st.number_input("Emission factor", 0.0, 5.0, 0.82, 0.01)

    baseline = run_scenario(forecast)
    modified = run_scenario(
        forecast,
        demand_adjustment_pct=demand,
        solar_availability_pct=solar_availability,
        pv_capacity_kwp=pv_capacity,
        performance_ratio=performance,
        battery_capacity_kwh=battery_capacity,
        battery_efficiency=battery_efficiency,
        tariff_inr_per_kwh=tariff,
        emission_factor=emission_factor,
    )
    metric_row(
        [
            ("Baseline grid", f"{baseline['totals']['grid_kWh']:,.0f} kWh"),
            ("Scenario grid", f"{modified['totals']['grid_kWh']:,.0f} kWh"),
            ("Cost change", f"INR {modified['totals']['cost_INR'] - baseline['totals']['cost_INR']:,.0f}"),
            ("Emission change", f"{modified['totals']['emissions_kgCO2e'] - baseline['totals']['emissions_kgCO2e']:,.0f} kg"),
        ]
    )
    comparison = pd.DataFrame(
        {
            "Scenario": ["Baseline", "Modified"],
            "Solar_kWh": [
                baseline["totals"]["solar_kWh"],
                modified["totals"]["solar_kWh"],
            ],
            "Grid_kWh": [
                baseline["totals"]["grid_kWh"],
                modified["totals"]["grid_kWh"],
            ],
        }
    )
    st.plotly_chart(
        px.bar(
            comparison,
            x="Scenario",
            y=["Solar_kWh", "Grid_kWh"],
            title="Baseline vs Modified Energy",
            barmode="group",
            labels={"value": "Energy (kWh)"},
        ),
        use_container_width=True,
    )
    st.dataframe(modified["table"], use_container_width=True)


def render_shap():
    st.title("Explainable AI")
    _, cleaned, _ = load_dashboard_data()
    train, test = chronological_train_test_split(cleaned)
    model = load_saved_model()
    result = calculate_shap_values(model, train, test)
    st.plotly_chart(global_shap_chart(result["importance"]), use_container_width=True)

    selected = st.slider("Holdout prediction row", 0, len(test) - 1, 0)
    individual = individual_shap_table(result, selected)
    st.dataframe(individual, use_container_width=True)
    prediction = float(model.predict(test[result["feature_names"]].iloc[[selected]])[0])
    st.info(plain_language_explanation(individual, prediction))


def render_data():
    st.title("Data Management")
    uploaded = st.file_uploader("Upload replacement Excel workbook", type=["xlsx"])
    if uploaded is not None:
        try:
            uploaded_bytes = BytesIO(uploaded.getvalue())
            upload_sheets = pd.ExcelFile(uploaded_bytes).sheet_names
            if "Monthly Data" not in upload_sheets:
                st.error("The uploaded workbook must contain a 'Monthly Data' sheet.")
            else:
                uploaded_bytes.seek(0)
                uploaded_data = pd.read_excel(
                    uploaded_bytes,
                    sheet_name="Monthly Data",
                )
                missing = [
                    column
                    for column in [
                        "Month",
                        "Electricity_Consumption_kWh",
                        "Average_Daily_Consumption_kWh",
                        "Peak_Load_kW",
                        "Estimated_Electricity_Bill_INR",
                        "Average_Temperature_C",
                        "Average_Humidity_pct",
                        "Rainfall_mm",
                        "Solar_Radiation_kWh_m2_day",
                        "Year",
                        "Month_Number",
                        "Season",
                        "Weather_Data_Status",
                    ]
                    if column not in uploaded_data.columns
                ]
                if missing:
                    st.error(
                        "Uploaded workbook is missing required columns: "
                        + ", ".join(missing)
                    )
                else:
                    st.success(
                        f"Upload validation passed: {len(uploaded_data)} records "
                        "and all 13 required columns."
                    )
                    st.caption(
                        "The upload was read for validation only. "
                        "The supplied raw workbook was not modified."
                    )
        except Exception as exc:
            st.error(f"The uploaded workbook could not be read: {exc}")
    source, cleaned, log = load_dashboard_data()
    quality = dataset_quality_report(source)
    sheets = get_excel_sheet_names()

    metric_row(
        [
            ("Records", str(len(source))),
            ("Missing cells", str(sum(quality["missing_values"].values()))),
            ("Duplicate rows", str(quality["exact_duplicate_rows"])),
            ("Sheets", str(len(sheets))),
        ]
    )
    st.subheader("Workbook")
    st.write("Sheets:", ", ".join(sheets))
    st.subheader("Column Data Types")
    st.dataframe(source.dtypes.rename("Data Type").rename_axis("Column").to_frame())
    st.subheader("Cleaning Log")
    st.table(pd.DataFrame({"Cleaning Step": log}))
    st.subheader("Provenance Notes")
    st.write(
        "- Weather source is undocumented.\n"
        "- Electricity provenance is undocumented.\n"
        "- Solar radiation is not measured solar generation.\n"
        "- Tariff and emission factors are configurable assumptions."
    )


def render_page(page):
    if page == "Overview Dashboard":
        render_overview()
    elif page == "EDA and Analytics":
        render_eda()
    elif page == "Demand Prediction":
        render_prediction()
    elif page == "Solar Analysis":
        render_solar()
    elif page == "Anomaly Alerts":
        render_anomalies()
    elif page == "Smart Energy Scheduling":
        render_scheduling()
    elif page == "Cost and Carbon":
        render_cost()
    elif page == "What-if Simulator":
        render_scenario()
    elif page == "Explainable AI":
        render_shap()
    elif page == "Data Management":
        render_data()
