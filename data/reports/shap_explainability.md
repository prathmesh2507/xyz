# Phase 10 — SHAP Explainable AI

## Model

The selected demand-prediction model is the Gradient Boosting pipeline saved
as `demand_model.pkl`.

## Explainer

SHAP uses a TreeExplainer on the fitted Gradient Boosting estimator. The
background and explanation rows come from the chronological development
dataset. No random holdout selection or future actual consumption is used to
create explanations.

## Outputs

- Mean absolute SHAP contribution per feature
- Global feature-importance bar chart
- Individual prediction contribution table
- Plain-language summary of positive and negative contributors

## Interpretation Limitations

SHAP values explain how this model's inputs changed a prediction relative to
the explainer baseline. They do not prove real-world causation. SHAP
contributions depend on the supplied feature values and the fitted model.
