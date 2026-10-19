"""Reusable Streamlit dashboard components."""

import streamlit as st


def metric_row(metrics: list[tuple[str, str]]) -> None:
    """Display a row of KPI cards."""
    columns = st.columns(len(metrics))
    for column, (label, value) in zip(columns, metrics):
        column.metric(label, value)
