"""Application entry point for the Green Energy Predictor."""

import streamlit as st

from src.data_loader import get_excel_sheet_names, load_monthly_data


st.set_page_config(
    page_title="Green Energy Grid Demand Predictor",
    page_icon="",
    layout="wide",
)

st.title("Green Energy Grid Demand Predictor")
st.info("Phase 0 setup is complete. Dashboard pages will be added in later phases.")

try:
    sheets = get_excel_sheet_names()
    data = load_monthly_data()
    st.success(f"Workbook loaded successfully. Sheets: {', '.join(sheets)}")
    st.caption(
        f"{len(data)} monthly records loaded. "
        "The raw workbook is preserved and has not been modified."
    )
except (FileNotFoundError, ValueError) as exc:
    st.error(str(exc))
