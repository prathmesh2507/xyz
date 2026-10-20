# Phase 12 — Testing and Final Acceptance

## Deliverables

- Modular Python source code
- Validated raw and processed datasets
- Exploratory analysis reports and charts
- Trained and persisted Gradient Boosting demand model
- Model metadata and holdout predictions
- 12-month future demand forecast
- Historical and future solar estimates
- Anomaly alert report
- Monthly energy schedule
- Cost and carbon report
- What-if scenario report
- SHAP global and individual explanations
- Ten-page Streamlit dashboard
- Automated tests
- Setup and viva documentation

## Acceptance Criteria

| Requirement | Status |
|---|---|
| Workbook loads and passes validation | Complete |
| Chronological monthly forecasting | Complete |
| Baseline model comparison | Complete |
| Solar estimate with documented assumptions | Complete |
| Monthly anomaly detection | Complete |
| Battery and energy-balance constraints | Complete |
| Configurable cost and carbon factors | Complete |
| What-if scenarios | Complete |
| SHAP explanations | Complete |
| Streamlit pages accessible | Complete |
| Actual/estimated/predicted/simulated values distinguished | Complete |
| Windows run instructions documented | Complete |

## Verification Scope

Automated tests cover setup, loading, validation, cleaning, feature leakage,
EDA calculations, metrics, holdout splitting, solar boundaries, anomaly rules,
energy scheduling, cost/carbon equations, scenarios, SHAP compatibility, and
dashboard integration.

The dashboard's uploaded-workbook path validates required columns and sheets
without modifying the supplied raw workbook.

## Remaining External Inputs

No project input supplies:

- Verified electricity provenance
- Verified weather provenance
- Measured campus solar generation
- Campus-specific PV specifications
- Verified electricity tariff
- Verified geography-specific grid emission factor

These items remain visible assumptions or limitations rather than verified facts.
