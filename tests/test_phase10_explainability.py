"""Tests for SHAP explainability compatibility."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd
import pytest

from src.data_loader import load_monthly_data
from src.data_processing import clean_monthly_data
from src.demand_prediction import FORECAST_FEATURES
from src.explainability import (
    calculate_shap_values,
    global_shap_chart,
    individual_shap_table,
    plain_language_explanation,
)
from src.demand_prediction import chronological_train_test_split
from src.demand_prediction import get_candidate_models


def get_training_and_test():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    train, test = chronological_train_test_split(cleaned)
    model = get_candidate_models()["Gradient Boosting"]
    model.fit(train[FORECAST_FEATURES], train["Electricity_Consumption_kWh"])
    return model, train, test


def test_saved_model_feature_names_match_explanation_module():
    assert len(FORECAST_FEATURES) == 9
    assert "Consumption_Lag_1" in FORECAST_FEATURES
    assert "Month_Sin" in FORECAST_FEATURES


def test_shap_values_are_generated_for_gradient_boosting():
    model, train, test = get_training_and_test()
    result = calculate_shap_values(model, train, test)
    assert result["shap_values"].shape[0] == len(test)
    assert result["shap_values"].shape[1] == len(FORECAST_FEATURES)
    assert len(result["importance"]) == len(FORECAST_FEATURES)


def test_individual_shap_table_is_complete():
    model, train, test = get_training_and_test()
    result = calculate_shap_values(model, train, test)
    individual = individual_shap_table(result, 0)
    assert len(individual) == len(FORECAST_FEATURES)
    assert {"Feature", "Input_Value", "SHAP_Contribution_kWh", "Direction"} == set(
        individual.columns
    )


def test_individual_index_is_validated():
    model, train, test = get_training_and_test()
    result = calculate_shap_values(model, train, test)
    with pytest.raises(ValueError):
        individual_shap_table(result, 999)


def test_global_shap_chart_has_title():
    model, train, test = get_training_and_test()
    result = calculate_shap_values(model, train, test)
    chart = global_shap_chart(result["importance"])
    assert chart.layout.title.text == "Global SHAP Feature Importance"


def test_plain_language_explanation_disclaims_causation():
    individual = pd.DataFrame(
        {
            "Feature": ["Month_Sin", "Consumption_Lag_1"],
            "Input_Value": [0.5, 40000],
            "SHAP_Contribution_kWh": [1000, -500],
            "Direction": ["Positive", "Negative"],
        }
    )
    text = plain_language_explanation(individual, 42000)
    assert "not proof" in text
