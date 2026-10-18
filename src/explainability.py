"""SHAP explanations for the saved monthly-demand model."""

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import shap

from config import MODELS_DIR, TARGET_COLUMN
from src.demand_prediction import FORECAST_FEATURES, chronological_train_test_split
from src.feature_engineering import add_all_features


def load_demand_model(path: Path | None = None):
    """Load the saved demand model pipeline."""
    model_path = Path(path or MODELS_DIR / "demand_model.pkl")
    if not model_path.exists():
        raise FileNotFoundError(f"Saved demand model not found: {model_path}")
    return joblib.load(model_path)


def get_explanation_training_data(data: pd.DataFrame) -> pd.DataFrame:
    """Return leakage-safe development data used before final holdout evaluation."""
    train, _ = chronological_train_test_split(data)
    return train


def calculate_shap_values(
    model,
    background_features: pd.DataFrame,
    explanation_features: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Calculate SHAP values and mean absolute feature contributions."""
    if explanation_features is None:
        explanation_features = background_features

    background = background_features[FORECAST_FEATURES].copy()
    explanation = explanation_features[FORECAST_FEATURES].copy()

    estimator = model
    if hasattr(model, "named_steps"):
        estimator = model.named_steps.get("model", model)

    explainer = shap.TreeExplainer(estimator)
    values = explainer.shap_values(explanation)
    if isinstance(values, list):
        values = values[0]
    shap_array = np.asarray(values)
    if shap_array.ndim == 3:
        shap_array = shap_array[:, :, 0]

    mean_absolute = np.abs(shap_array).mean(axis=0)
    importance = pd.DataFrame(
        {
            "Feature": FORECAST_FEATURES,
            "Mean_Absolute_SHAP_kWh": mean_absolute,
        }
    ).sort_values("Mean_Absolute_SHAP_kWh", ascending=False)

    return {
        "explainer": explainer,
        "shap_values": shap_array,
        "feature_names": FORECAST_FEATURES,
        "base_value": np.asarray(explainer.expected_value).reshape(-1)[0],
        "importance": importance,
        "explanation_features": explanation,
    }


def global_shap_chart(importance: pd.DataFrame):
    """Create an interactive global feature-importance chart."""
    figure = px.bar(
        importance,
        x="Mean_Absolute_SHAP_kWh",
        y="Feature",
        orientation="h",
        title="Global SHAP Feature Importance",
        labels={
            "Mean_Absolute_SHAP_kWh": "Mean Absolute SHAP Contribution (kWh)",
            "Feature": "Model Feature",
        },
    )
    figure.update_layout(yaxis={"categoryorder": "total ascending"})
    return figure


def individual_shap_table(
    shap_result: dict[str, Any],
    row_index: int = 0,
) -> pd.DataFrame:
    """Return feature-level contributions for one prediction."""
    shap_values = shap_result["shap_values"]
    if row_index < 0 or row_index >= len(shap_values):
        raise ValueError("Individual prediction row index is outside the explanation set.")

    row_features = shap_result["explanation_features"].iloc[row_index]
    contributions = pd.DataFrame(
        {
            "Feature": shap_result["feature_names"],
            "Input_Value": [
                float(row_features[name]) for name in shap_result["feature_names"]
            ],
            "SHAP_Contribution_kWh": shap_values[row_index],
        }
    )
    contributions["Direction"] = np.where(
        contributions["SHAP_Contribution_kWh"] >= 0,
        "Positive",
        "Negative",
    )
    return contributions.sort_values(
        "SHAP_Contribution_kWh",
        key=np.abs,
        ascending=False,
    )


def plain_language_explanation(
    individual: pd.DataFrame,
    prediction_kwh: float,
) -> str:
    """Summarize the largest positive and negative model contributions."""
    positive = individual[individual["Direction"] == "Positive"].head(3)
    negative = individual[individual["Direction"] == "Negative"].head(3)

    lines = [f"The model prediction was approximately {prediction_kwh:,.0f} kWh."]
    if not positive.empty:
        names = ", ".join(
            positive["Feature"].head(3).tolist()
        )
        lines.append(f"The largest upward contribution drivers were: {names}.")
    if not negative.empty:
        names = ", ".join(
            negative["Feature"].head(3).tolist()
        )
        lines.append(f"The largest downward contribution drivers were: {names}.")
    lines.append(
        "These are model associations and contributions, not proof of real-world causation."
    )
    return " ".join(lines)
