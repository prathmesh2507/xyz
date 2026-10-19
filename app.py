"""Streamlit application entry point."""

import streamlit as st

from dashboard.pages.dashboard_pages import render_page


st.set_page_config(
    page_title="Green Energy Grid Demand Predictor",
    page_icon="",
    layout="wide",
)

st.markdown(
    """
    <style>
    [data-testid="stMetric"] {
        background: #f3faf6;
        border: 1px solid #dcebe2;
        border-radius: 10px;
        padding: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Navigate",
    [
        "Overview Dashboard",
        "EDA and Analytics",
        "Demand Prediction",
        "Solar Analysis",
        "Anomaly Alerts",
        "Smart Energy Scheduling",
        "Cost and Carbon",
        "What-if Simulator",
        "Explainable AI",
        "Data Management",
    ],
)

try:
    render_page(page)
except Exception as exc:
    st.error(f"The dashboard could not render this page: {exc}")
