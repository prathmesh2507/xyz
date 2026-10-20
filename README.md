# Green Energy Grid Demand Predictor for Smart Campuses

> A data-driven application that forecasts monthly campus electricity
> demand, estimates potential solar generation, detects unusual
> consumption, evaluates energy-allocation scenarios, and explains its
> predictions.

------------------------------------------------------------------------

## 1. Project Overview

Large campuses consume substantial amounts of electricity. Without a
clear view of future demand, energy managers may struggle to anticipate
high-consumption months, plan renewable-energy usage, control
electricity expenses, and reduce dependence on grid electricity.

The **Green Energy Grid Demand Predictor for Smart Campuses** is a
Python-based data analytics and machine learning project designed to
support these decisions using campus-level monthly data.

The application will:

-   Analyze historical campus electricity consumption.
-   Forecast future monthly electricity demand.
-   Estimate potential solar electricity generation.
-   Compare expected demand with estimated solar availability.
-   Flag unusually high or low monthly consumption.
-   Recommend a monthly allocation of solar, battery, and grid energy
    under stated assumptions.
-   Estimate electricity costs and potential carbon-emission reductions.
-   Allow users to test alternative energy scenarios.
-   Explain model predictions using SHAP where supported by the selected
    model.
-   Present the results through an interactive Streamlit dashboard.

### Project scope

**Included** - Campus-level monthly analysis and forecasting. - Monthly
peak-load analysis. - Solar generation estimation. - Monthly anomaly
detection and alerts. - Monthly energy-allocation and scheduling
recommendations. - What-if optimization simulator. - Electricity cost
and carbon analysis. - Explainable AI.

**Excluded** - Building-wise or room-wise consumption analysis. -
Individual building monitoring. - Real-time electricity monitoring. -
Hourly or minute-level demand forecasting. - Automatic control of
physical batteries, inverters, or electrical equipment.

The supplied data is monthly. Therefore, this project will make monthly
predictions and monthly planning recommendations. It will not claim to
identify the exact hour of a daily peak or perform real-time battery
dispatch.

------------------------------------------------------------------------

## 2. Dataset Overview

The initial dataset is:

`Green_Energy_Project_Dataset_Ready.xlsx`

It contains a `Monthly Data` sheet and a `Data Notes` sheet.

### Dataset profile

  -----------------------------------------------------------------------
  Item                                Supplied workbook
  ----------------------------------- -----------------------------------
  Monthly records                     68

  Date coverage                       January 2021 to August 2026

  Columns in Monthly Data             13

  Missing cells in Monthly Data       0 detected

  Exact duplicate rows                0 detected

  Monthly continuity                  Valid, unique, continuous months
                                      according to the Data Notes sheet
  -----------------------------------------------------------------------

### Available columns

  ----------------------------------------------------------------------------------
  Column                             Meaning                 Potential use
  ---------------------------------- ----------------------- -----------------------
  `Month`                            Monthly date            Time index

  `Electricity_Consumption_kWh`      Monthly electricity     Main prediction target
                                     consumption             

  `Average_Daily_Consumption_kWh`    Average daily           Analysis / derived
                                     electricity consumption feature check

  `Peak_Load_kW`                     Monthly peak load       Separate target or
                                                             supporting analysis

  `Estimated_Electricity_Bill_INR`   Estimated monthly       Cost analysis
                                     electricity bill        

  `Average_Temperature_C`            Average temperature     Weather feature

  `Average_Humidity_pct`             Average humidity        Weather feature

  `Rainfall_mm`                      Monthly rainfall        Weather feature

  `Solar_Radiation_kWh_m2_day`       Average daily solar     Solar resource input
                                     radiation measure       

  `Year`                             Calendar year           Time feature

  `Month_Number`                     Month number            Seasonal feature

  `Season`                           Season category         Seasonal analysis

  `Weather_Data_Status`              Weather status field    Data-quality /
                                                             provenance review
  ----------------------------------------------------------------------------------

### Data limitations that must remain visible

1.  **Weather provenance is not documented.** The workbook's Data Notes
    sheet says the source of weather values is unknown. Verify the
    source before describing these values as actual observed weather.
2.  **Electricity provenance is not documented.** The workbook does not
    contain a status field identifying which electricity values come
    from actual bills and which may be estimated or simulated. Maintain
    a separate provenance record. Never present estimated values as
    actual measurements.
3.  **Solar radiation is not solar generation.** It is a
    weather/resource variable. Solar electricity generation must be
    estimated from solar radiation and explicit photovoltaic-system
    assumptions unless actual solar-generation records are obtained.
4.  **The sample is small.** There are only 68 monthly observations.
    Keep the model simple, compare it with basic baselines, and report
    uncertainty and validation limitations.
5.  **The data is monthly.** Monthly data supports monthly demand
    forecasting and monthly planning, not hourly load profiles or
    real-time control.

------------------------------------------------------------------------

## 3. Final Technology Stack

  Technology             Responsibility
  ---------------------- -------------------------------------------------------
  Python                 Main programming language and application logic
  Pandas                 Data loading, cleaning, and transformation
  NumPy                  Numerical calculations
  Matplotlib / Seaborn   Exploratory visualizations
  Plotly                 Interactive dashboard charts
  Scikit-learn           Regression, validation, and anomaly-related utilities
  SHAP                   Model explanation
  Streamlit              Web dashboard
  Joblib                 Saving and loading trained models
  OpenPyXL               Reading Excel workbooks

The project will use a single Python application architecture. React,
Node.js, Express, and MongoDB are not required for the planned scope.

------------------------------------------------------------------------

## 4. System Architecture

``` text
                    USER
                     |
                     v
          STREAMLIT FRONTEND
     Overview | Analytics | Forecasts
     Solar | Alerts | Scheduling
     Cost & Carbon | What-if | SHAP
                     |
                     v
             PYTHON APPLICATION
                     |
       +-------------+-------------+
       |             |             |
       v             v             v
  DATA LAYER     MODEL LAYER   ENERGY LOGIC
  Pandas         Forecasting   Solar estimate
  Validation     Evaluation    Energy balance
  Features       Saved model   Cost / carbon
       |             |             |
       +-------------+-------------+
                     |
                     v
             OUTPUTS AND REPORTS
        Forecasts | Charts | Alerts
        Recommendations | Scenarios
```

### Main application flow

1.  Load the supplied Excel file.
2.  Validate the workbook and required columns.
3.  Clean and prepare monthly records.
4.  Analyze historical consumption and weather variables.
5.  Train and evaluate demand-forecasting models.
6.  Save the selected model and its metadata.
7.  Estimate solar generation from explicit assumptions.
8.  Detect unusual consumption.
9.  Calculate monthly energy allocation.
10. Calculate costs and emissions using configurable assumptions.
11. Explain predictions.
12. Display results in Streamlit.

------------------------------------------------------------------------

# 5. Phase-by-Phase Development Roadmap

Each phase must be completed and tested before moving to the next phase.
Avoid building the entire application in one large script.

## Phase 0 --- Project Setup and Planning

### Objective

Prepare the development environment, establish the project structure,
and define the boundaries of the application before writing the main
logic.

### Tasks

1.  Create a project folder named `Green-Energy-Predictor`.
2.  Open the folder in VS Code.
3.  Create and activate a Python virtual environment.
4.  Install the required libraries.
5.  Create the initial folder structure.
6.  Place the supplied Excel workbook in `data/raw/`.
7.  Create a central configuration file for paths and assumptions.
8.  Record the project scope and dataset limitations.

### Initial setup commands (Windows PowerShell)

``` powershell
mkdir Green-Energy-Predictor
cd Green-Energy-Predictor

python -m venv venv
.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install pandas numpy openpyxl
pip install matplotlib seaborn plotly
pip install scikit-learn streamlit shap joblib

pip freeze > requirements.txt
```

If PowerShell blocks environment activation, use Command Prompt:

``` cmd
venv\Scripts\activate.bat
```

### Expected folder structure

``` text
Green-Energy-Predictor/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   └── 04_model_experimentation.ipynb
│
├── models/
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── data_processing.py
│   ├── feature_engineering.py
│   ├── demand_prediction.py
│   ├── solar_estimation.py
│   ├── anomaly_detection.py
│   ├── energy_scheduling.py
│   ├── cost_carbon.py
│   └── explainability.py
│
├── dashboard/
│   ├── pages/
│   └── components/
│
├── tests/
│
├── app.py
├── config.py
├── requirements.txt
└── README.md
```

### Expected output

-   Working Python environment.
-   Required libraries installed.
-   Dataset placed in the correct location.
-   Organized project structure.
-   Initial configuration and scope documented.

### Completion checks

-   Python runs successfully inside the virtual environment.
-   Required libraries import without errors.
-   Excel file can be found from the project.
-   No project files are stored in random locations.

------------------------------------------------------------------------

## Phase 1 --- Dataset Understanding and Inspection

### Objective

Understand the supplied data before changing it or training any model.

### Tasks

1.  Load the workbook with Pandas and OpenPyXL.
2.  Inspect all sheet names.
3.  Read the `Monthly Data` sheet.
4.  Read the `Data Notes` sheet.
5.  Display the first and last records.
6.  Inspect column names and data types.
7.  Calculate descriptive statistics.
8.  Check missing values and duplicate records.
9.  Verify that `Month` contains valid, unique, continuous monthly
    dates.
10. Review the meaning and units of every feature.
11. Record data provenance and any unresolved assumptions.

### Questions to answer

-   What period does the dataset cover?
-   What does each column represent?
-   Which column is the main prediction target?
-   Which columns are weather variables?
-   Which columns are calculated or derived?
-   Are electricity values actual measurements, estimates, or simulated
    values?
-   Where did the weather data come from?
-   Does the dataset contain actual solar generation, or only solar
    radiation?

### Main prediction target

`Electricity_Consumption_kWh`

This is the target for monthly electricity-demand forecasting.

`Peak_Load_kW` can be studied as a separate monthly prediction target
only if its meaning and provenance are verified and there is enough
evidence to validate a separate model.

### Expected output

-   Dataset profile.
-   Column dictionary.
-   Data-quality report.
-   Provenance and assumptions register.
-   Decision on which variables can safely be used.

### Completion checks

-   Every feature has a documented meaning and unit.
-   Target and input variables are identified.
-   No undocumented assumption is presented as a verified fact.
-   The workbook remains unchanged in the raw-data folder.

------------------------------------------------------------------------

## Phase 2 --- Data Cleaning and Preprocessing

### Objective

Prepare a reliable dataset for analysis and machine learning while
preserving the original records.

### Tasks

1.  Create a separate processed-data copy.
2.  Convert `Month` into a Pandas datetime column.
3.  Sort all records in chronological order.
4.  Check duplicate months.
5.  Check missing values.
6.  Validate numeric columns.
7.  Check negative or physically implausible values.
8.  Verify that units are consistent.
9.  Review the `Season` and `Month_Number` columns.
10. Recalculate derived fields where necessary and compare them with the
    supplied values.
11. Maintain a log of every cleaning operation.
12. Save the validated data in the processed folder.

### Feature engineering

Potential time features:

-   Month number.
-   Year.
-   Season.
-   Month encoded as sine and cosine to represent annual cyclic
    behavior.

Potential historical features:

-   Previous month's consumption.
-   Consumption from the same month in the previous year.
-   Previous 3-month average.
-   Previous 6-month average.
-   Previous 12-month average, if enough history is available.

### Important leakage prevention

Historical features must use only information that would have been
available at the time of prediction.

For example, a forecast for a future month must not use that month's
actual electricity consumption to calculate a lag or rolling average.

Any scaler, imputer, or other preprocessing step must be fitted using
training data only, then applied to validation and test data.

### Expected output

-   Cleaned monthly dataset.
-   Feature-engineering functions.
-   Data-cleaning log.
-   Reproducible preprocessing pipeline.

### Completion checks

-   Monthly order is correct.
-   No unexpected duplicate months remain.
-   Derived features are checked.
-   No future information leaks into historical training features.

------------------------------------------------------------------------

## Phase 3 --- Exploratory Data Analysis (EDA)

### Objective

Understand historical energy behavior and identify relationships that
may help explain electricity demand.

### Analysis to perform

#### A. Electricity consumption analysis

-   Monthly electricity consumption trend.
-   Average monthly consumption.
-   Highest and lowest consumption months.
-   Month-over-month changes.
-   Year-over-year comparisons where comparable data exists.

#### B. Seasonal analysis

Compare consumption across:

-   Winter.
-   Summer.
-   Monsoon.
-   Post-Monsoon.

Use the season definitions in the supplied Data Notes sheet:

-   Winter: December--February.
-   Summer: March--May.
-   Monsoon: June--September.
-   Post-Monsoon: October--November.

#### C. Peak-load analysis

-   Monthly peak-load trend.
-   Highest monthly peak load.
-   Relationship between monthly consumption and peak load.

Do not interpret monthly peak-load records as hourly demand curves.

#### D. Weather analysis

-   Temperature vs electricity consumption.
-   Humidity vs electricity consumption.
-   Rainfall vs electricity consumption.
-   Solar radiation vs electricity consumption.

Use scatter plots and correlation analysis as exploratory tools.
Correlation does not prove that a weather variable causes a change in
consumption.

#### E. Cost analysis

-   Monthly electricity bill trend.
-   Electricity bill per kWh.
-   Changes in estimated cost over time.

Check the bill calculation and tariff assumptions before interpreting
cost changes.

### Suggested visualizations

-   Line charts.
-   Bar charts.
-   Seasonal comparison plots.
-   Scatter plots.
-   Correlation heatmap.
-   Distribution plots.
-   Monthly peak-load chart.

### Expected output

-   EDA notebook.
-   Interactive charts.
-   Summary statistics.
-   Written observations.
-   List of candidate model features.

### Completion checks

-   Each chart has a title, units, and readable axes.
-   Important findings are supported by the data.
-   Unverified causes are not stated as facts.
-   EDA observations are documented.

------------------------------------------------------------------------

## Phase 4 --- Electricity Demand Prediction (Machine Learning)

### Objective

Build and evaluate models that forecast future monthly campus
electricity consumption.

### Prediction target

`Electricity_Consumption_kWh`

### Models to compare

1.  **Seasonal Naive Baseline** --- predicts using the corresponding
    prior-year month when available.
2.  **Linear Regression** --- establishes a simple regression benchmark.
3.  **Random Forest Regressor** --- models nonlinear relationships.
4.  **Gradient Boosting Regressor** --- provides another tree-based
    comparison.

Additional forecasting methods may be considered only if they can be
validated fairly with the available data.

### Training workflow

1.  Define the target and permitted features.
2.  Sort data chronologically.
3.  Reserve the latest period as a final holdout test set.
4.  Use earlier periods for model development.
5.  Apply expanding-window or rolling-origin time-series validation.
6.  Fit preprocessing only on each training fold.
7.  Train the candidate models.
8.  Compare their validation results.
9.  Select the model based on performance, stability, and simplicity.
10. Evaluate the selected model once on the untouched final test period.
11. Save the model and metadata.

### Evaluation metrics

  -----------------------------------------------------------------------
  Metric                              Purpose
  ----------------------------------- -----------------------------------
  MAE                                 Average absolute prediction error
                                      in kWh

  RMSE                                Penalizes larger errors

  R²                                  Measures explained variance on the
                                      evaluated sample

  MAPE                                Percentage error; use only when
                                      actual values are nonzero and the
                                      metric is appropriate
  -----------------------------------------------------------------------

Do not select a model solely because it has the highest R². Compare
errors against the baseline and inspect performance across time.

### Forecasting future months

The application should allow users to select a forecast horizon, subject
to the available history and validation evidence.

For future months:

-   Generate calendar features.
-   Use known or explicitly forecast weather inputs if the model
    requires them.
-   Generate lagged features recursively where necessary.
-   Clearly label future weather assumptions.
-   Show forecast values and uncertainty limitations.

Do not use future actual weather or future actual consumption when
generating a forecast that is supposed to represent a real decision made
today.

### Expected output

-   Trained candidate models.
-   Model comparison report.
-   Validation results.
-   Final test results.
-   Saved model.
-   Monthly demand forecast function.

### Completion checks

-   Time order is preserved.
-   Random train/test splitting is not used.
-   Baseline performance is reported.
-   No future information leaks into features.
-   The selected model performs credibly on later unseen months.
-   Forecasts are labeled as estimates, not guaranteed values.

------------------------------------------------------------------------

## Phase 5 --- Solar Energy Generation Estimation

### Objective

Estimate potential monthly electricity generation from a campus
photovoltaic (PV) system.

The supplied dataset contains solar radiation, not measured solar
generation. This phase therefore uses an engineering estimate with
configurable assumptions.

### Required inputs

-   Monthly solar radiation.
-   Installed solar PV capacity in kWp.
-   Performance ratio.
-   Panel/system availability or other explicitly defined adjustment, if
    used.
-   Unit conventions and assumptions.

### Basic estimation formula

A simplified monthly estimate is:

``` text
Estimated Solar Generation (kWh)
    = Solar Radiation (kWh/m²/day)
    × Days in Month
    × PV Capacity (kWp)
    × Performance Ratio
```

This simplified formula assumes the radiation input and capacity
convention are compatible with the model. Document the assumptions and
verify units before using it. More detailed PV models may be introduced
if reliable system specifications are available.

### Tasks

1.  Define configurable PV capacity.
2.  Define panel/system performance ratio.
3.  Read monthly solar radiation.
4.  Calculate the number of days in each month.
5.  Estimate monthly solar generation.
6.  Compare estimated generation with predicted demand.
7.  Calculate solar contribution percentage.
8.  Calculate remaining demand after solar generation.
9.  Display all assumptions alongside results.

### Key outputs

-   Estimated monthly solar generation.
-   Predicted monthly demand.
-   Solar contribution percentage.
-   Estimated energy deficit or surplus.

### Completion checks

-   Units are consistent.
-   PV assumptions are visible to the user.
-   Solar generation is clearly labeled as estimated.
-   Actual generation is not fabricated.

------------------------------------------------------------------------

## Phase 6 --- Electricity Anomaly Detection

### Objective

Identify unusual monthly electricity consumption that may require
investigation.

### Approach

Use interpretable methods first because the dataset contains a limited
number of monthly records.

Candidate methods:

-   Interquartile Range (IQR).
-   Z-score, where distribution assumptions are reasonable.
-   Difference between actual and expected consumption.
-   Forecast residual analysis.

### Tasks

1.  Establish a historical reference or expected-consumption baseline.
2.  Calculate deviations from expected consumption.
3.  Apply the selected anomaly rule.
4.  Identify unusually high and unusually low months.
5.  Assign alert severity using documented thresholds.
6.  Store the month, observed value, expected value, deviation, and
    rule.
7.  Display an explanation for each alert.
8.  Allow users to review and acknowledge alerts in the dashboard if
    that feature is implemented.

### Example alert

``` text
Month: Example Month
Expected Consumption: 100,000 kWh
Actual Consumption: 122,000 kWh
Deviation: +22%
Alert: Unusually high consumption
Suggested Action: Review campus energy usage and meter/bill records.
```

The numbers above are illustrative only, not findings from the supplied
workbook.

### Important distinction

An anomaly is an unusual observation, not proof of equipment failure,
electricity theft, or wastage. The dashboard should recommend
investigation rather than claim a cause.

### Expected output

-   Anomaly detection module.
-   Monthly anomaly table.
-   Alert severity.
-   Interactive anomaly chart.

### Completion checks

-   Alert thresholds are documented.
-   Users can see why a month was flagged.
-   False certainty about the cause is avoided.
-   The method is appropriate for the small dataset.

------------------------------------------------------------------------

## Phase 7 --- Smart Energy Scheduling

### Objective

Create a monthly energy-allocation recommendation using predicted
demand, estimated solar generation, and configurable battery
assumptions.

### Energy sources

1.  Solar energy.
2.  Battery storage.
3.  Grid electricity.

### Proposed monthly logic

1.  Read predicted monthly demand.
2.  Read estimated monthly solar generation.
3.  Define how much solar energy is available for campus use.
4.  Estimate solar energy used directly.
5.  Estimate any solar surplus.
6.  Define battery capacity, charging/discharging efficiency, and
    allowed operating limits.
7.  Estimate how much surplus energy can be stored.
8.  Estimate how much stored energy can be used later, subject to
    simplified monthly constraints.
9.  Calculate remaining grid electricity requirement.
10. Calculate the resulting estimated electricity cost.

### Simplified energy balance

``` text
Predicted Demand
    - Solar Energy Used
    - Battery Energy Delivered
    = Grid Energy Required
```

The calculation must prevent:

-   Battery discharge beyond available stored energy.
-   Charging beyond battery capacity.
-   Charging and discharging the same stored energy twice.
-   Energy use beyond the defined monthly balance.
-   Treating all solar surplus as storable without considering battery
    limits and losses.

### Scheduling assumptions

Because the source data is monthly, this phase produces a monthly
energy-allocation plan. It is not a time-of-day dispatch optimizer.

A physically realistic battery schedule would require more detailed
time-series data, such as hourly demand and solar generation, battery
state-of-charge records, and system constraints. Do not claim that the
monthly model performs that task.

### Expected output

-   Monthly solar allocation.
-   Estimated battery charging and discharging.
-   Grid energy requirement.
-   Energy balance report.
-   Scheduling recommendation.

### Completion checks

-   Energy balance is mathematically consistent.
-   Battery capacity and efficiency constraints are respected.
-   All assumptions are visible.
-   Recommendations are labeled as planning estimates.

------------------------------------------------------------------------

## Phase 8 --- Electricity Cost and Carbon Analysis

### Objective

Estimate potential financial savings and carbon-emission reductions from
alternative energy allocations.

### Cost analysis

Required inputs:

-   Grid electricity tariff (INR/kWh).
-   Applicable fixed or demand charges, if included.
-   Solar system cost, if investment payback is evaluated.
-   Battery-related costs, if investment payback is evaluated.
-   Any export tariff, if surplus export is modeled.

### Basic grid cost

``` text
Estimated Grid Cost (INR)
    = Grid Electricity Required (kWh)
    × Grid Tariff (INR/kWh)
```

This is a simplified variable-energy-cost estimate. It does not include
fixed charges, demand charges, taxes, or other bill components unless
they are explicitly modeled.

### Comparison

Compare:

-   Baseline grid-only cost.
-   Estimated cost after solar usage.
-   Estimated cost after solar and battery allocation.
-   Potential savings.
-   Grid dependency percentage.

### Carbon analysis

Required input:

-   Grid electricity emission factor in kg CO2e/kWh.
-   Clearly stated source, geography, and applicable period for the
    factor.

Basic estimate:

``` text
Grid Emissions (kg CO2e)
    = Grid Electricity Used (kWh)
    × Grid Emission Factor (kg CO2e/kWh)
```

Potential reduction:

``` text
Potential Emission Reduction
    = Baseline Emissions - Scenario Emissions
```

Only compare scenarios using consistent boundaries and assumptions. Do
not count the same renewable energy benefit twice.

### Expected output

-   Estimated electricity cost.
-   Potential savings.
-   Grid dependency.
-   Estimated emissions.
-   Potential emission reduction.
-   Assumption and source notes.

### Completion checks

-   Tariff and emission-factor assumptions are configurable.
-   Units are shown.
-   Cost calculations are reproducible.
-   Savings and emission reductions are labeled as estimates.

------------------------------------------------------------------------

## Phase 9 --- What-if Optimization Simulator

### Objective

Allow users to test how different energy-system assumptions affect
demand coverage, grid dependency, estimated costs, and emissions.

### User-adjustable inputs

-   Solar PV capacity.
-   Electricity tariff.
-   Battery capacity.
-   Battery efficiency.
-   Predicted demand adjustment.
-   Solar-generation adjustment.
-   Grid emission factor.

### Suggested scenarios

**Scenario A --- Increase solar capacity**

What happens if installed solar capacity increases by 20%?

**Scenario B --- Increase campus demand**

What happens if monthly demand increases by 10%?

**Scenario C --- Increase battery capacity**

How does a larger battery change the estimated monthly energy
allocation, subject to available solar surplus?

**Scenario D --- Increase electricity tariff**

How does a higher grid tariff affect estimated costs and savings?

**Scenario E --- Reduce solar availability**

What happens when solar generation is lower than expected?

### Tasks

1.  Create input controls using Streamlit sliders and number inputs.
2.  Define a baseline scenario.
3.  Recalculate solar generation under changed assumptions.
4.  Recalculate battery and grid allocation.
5.  Recalculate cost and emissions.
6.  Compare the scenario against the baseline.
7.  Display changes using charts and summary metrics.
8.  Validate the simulator against boundary conditions.

### Expected output

-   Interactive what-if simulator.
-   Baseline vs scenario comparison.
-   Updated energy allocation.
-   Updated cost and carbon estimates.

### Completion checks

-   Changing an input updates the relevant calculations.
-   Inputs have sensible limits.
-   Results are reproducible.
-   Scenario results are not confused with historical measurements.

------------------------------------------------------------------------

## Phase 10 --- Explainable AI Using SHAP

### Objective

Explain which input features influenced the selected model's
electricity-demand predictions.

### Tasks

1.  Identify the final selected model.
2.  Confirm that the model is compatible with the chosen SHAP explainer.
3.  Select an appropriate background dataset from training data.
4.  Calculate feature contributions.
5.  Create a global feature-importance view.
6.  Explain individual predictions where supported.
7.  Display the direction and magnitude of feature contributions.
8.  Add plain-language explanations to the dashboard.

### Suggested outputs

-   SHAP summary plot.
-   Feature-importance chart.
-   Individual prediction explanation.
-   Short text explaining the main contributing features.

### Example explanation

``` text
Predicted monthly demand increased.

Possible contributing factors:
- Higher recent electricity consumption.
- Seasonal pattern.
- Higher temperature.

These are model contributions, not proof of real-world causation.
```

The example is illustrative. Actual explanations must be generated from
the trained model and its inputs.

### Expected output

-   Explainability module.
-   SHAP visualizations.
-   Prediction explanation component.

### Completion checks

-   Explanations correspond to the actual selected model.
-   Background data comes from training data.
-   Features are correctly labeled.
-   Model contribution is not described as causation.

------------------------------------------------------------------------

## Phase 11 --- Streamlit Dashboard Development

### Objective

Integrate the completed backend modules into one interactive
application.

### Proposed dashboard pages

#### 1. Overview Dashboard

Display:

-   Historical monthly consumption.
-   Latest available monthly record.
-   Forecasted demand.
-   Estimated solar contribution.
-   Grid dependency.
-   Estimated electricity cost.
-   Anomaly count.

#### 2. EDA and Analytics

Display:

-   Consumption trends.
-   Seasonal analysis.
-   Weather relationships.
-   Peak-load analysis.
-   Electricity bill trends.
-   Correlation analysis.

#### 3. Demand Prediction

Display:

-   Forecast horizon selector.
-   Monthly demand forecast.
-   Historical vs forecast chart.
-   Model comparison.
-   Validation metrics.
-   Forecast limitations.

#### 4. Solar Analysis

Display:

-   PV capacity input.
-   Performance-ratio input.
-   Solar radiation trend.
-   Estimated monthly solar generation.
-   Demand vs solar comparison.
-   Solar contribution percentage.

#### 5. Anomaly Alerts

Display:

-   High-consumption anomalies.
-   Low-consumption anomalies.
-   Expected vs actual consumption.
-   Deviation percentage.
-   Severity and recommended investigation.

#### 6. Smart Energy Scheduling

Display:

-   Predicted demand.
-   Solar allocation.
-   Battery allocation.
-   Grid requirement.
-   Monthly energy balance.

#### 7. Cost and Carbon Analysis

Display:

-   Grid electricity cost.
-   Potential savings.
-   Grid dependency.
-   Estimated emissions.
-   Potential emission reduction.

#### 8. What-if Simulator

Display:

-   Adjustable system assumptions.
-   Baseline scenario.
-   Alternative scenario.
-   Comparative charts and metrics.

#### 9. Explainable AI

Display:

-   Global feature importance.
-   SHAP summary plot.
-   Individual prediction explanation.

#### 10. Data Management

Display:

-   Dataset upload.
-   Data validation status.
-   Date coverage.
-   Missing-value summary.
-   Data provenance notes.
-   Model training status.

### Dashboard design principles

-   Use a clean green-energy visual theme.
-   Keep navigation simple.
-   Use readable charts and labels.
-   Show units for every metric.
-   Display assumptions next to calculated results.
-   Distinguish actual, estimated, predicted, and simulated values.
-   Provide useful error messages.
-   Avoid showing unsupported precision.

### Expected output

A connected Streamlit application with all completed project modules.

------------------------------------------------------------------------

## Phase 12 --- Testing, Validation, and Finalization

### Objective

Verify that every module works correctly and that the application does
not present misleading results.

### A. Data tests

-   Workbook loads correctly.
-   Required columns exist.
-   Date values are valid.
-   Monthly records are correctly ordered.
-   Missing and duplicate records are handled.
-   Invalid values are reported.

### B. Machine learning tests

-   Training and testing preserve chronological order.
-   Baseline comparison is available.
-   Validation metrics are calculated correctly.
-   No target leakage is present.
-   Saved model can be loaded.
-   Future predictions have the expected shape and units.

### C. Solar tests

-   Generation increases when capacity increases, all else equal.
-   Zero solar capacity produces zero estimated generation.
-   Invalid negative capacity is rejected.
-   Month lengths are handled correctly.

### D. Anomaly tests

-   Normal observations are not automatically flagged.
-   Injected extreme test values can be detected.
-   Alert explanations include the rule used.

### E. Scheduling tests

-   Energy balance is consistent.
-   Battery limits are respected.
-   Grid energy cannot become negative.
-   Energy is not counted twice.

### F. Cost and carbon tests

-   Zero grid usage produces zero variable grid-energy cost.
-   Cost changes correctly with tariff.
-   Emissions change correctly with the emission factor.
-   Baseline and scenario comparisons use consistent assumptions.

### G. Dashboard tests

-   All pages load.
-   Inputs update calculations.
-   Invalid uploads show useful errors.
-   Missing model files are handled.
-   Charts display correct units.
-   No page uses fabricated demo values as actual results.

### Final deliverables

-   Complete Python source code.
-   Organized project folder.
-   Cleaned and validated dataset.
-   Model training and evaluation notebooks.
-   Saved model and metadata.
-   Streamlit dashboard.
-   Requirements file.
-   README documentation.
-   Screenshots of key application pages.
-   Final project report and presentation, if required.

### Final acceptance criteria

The project is complete when:

1.  The supplied dataset loads and passes validation.
2.  Monthly electricity demand is forecast using a validated model.
3.  Model performance is compared against a baseline.
4.  Solar generation is estimated using documented assumptions.
5.  Monthly anomalies can be detected and explained.
6.  Monthly energy allocation respects energy and battery constraints.
7.  Cost and carbon estimates use configurable, documented factors.
8.  What-if scenarios recalculate correctly.
9.  SHAP explanations work for the selected model.
10. All modules are accessible through the Streamlit dashboard.
11. The application distinguishes historical facts from estimates,
    forecasts, and simulations.
12. The project can be run from the documented setup instructions.

------------------------------------------------------------------------

# 6. Development Order and Phase Tracking

Use this checklist to track progress.

  Phase   Work                              Status
  ------- --------------------------------- -------------
  0       Project setup and planning        Complete
  1       Dataset understanding             Complete
  2       Data cleaning and preprocessing   Complete
  3       Exploratory data analysis         Complete
  4       Demand prediction ML              Complete
  5       Solar estimation                  Complete
  6       Anomaly detection                 Complete
  7       Smart energy scheduling           Complete
  8       Cost and carbon analysis          Complete
  9       What-if simulator                 Complete
  10      SHAP explainability               Complete
  11      Streamlit dashboard               Complete
  12      Testing and finalization          Complete

**Development rule:** Do not move to the next phase until the current
phase has working code, verified outputs, and documented assumptions.

## Setup and Run Instructions

Open a PowerShell terminal in the project root:

```powershell
cd C:\Users\Asus\Desktop\xyz
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501` if Streamlit does not open it automatically.

## Test Commands

```powershell
.\venv\Scripts\python.exe -m pytest tests -v
.\venv\Scripts\python.exe -m compileall app.py dashboard src -q
```

The supplied workbook remains in `data/raw/`. Generated processed data,
reports, forecasts, and model files are separate project artifacts.

## Project Explanation for Viva

The application uses 68 monthly campus records to forecast monthly electricity
demand. It compares a seasonal-naive baseline with linear, random forest, and
gradient boosting models using chronological validation. The selected model
is explained with SHAP.

The solar module estimates generation from radiation, PV capacity, month
length, and performance ratio. It does not claim to use measured solar
generation. The scheduling module provides only monthly planning allocations;
it does not perform hourly dispatch or control physical equipment.

Tariffs and grid emission factors are configurable assumptions. No fixed
charges or verified official emission factor are included. An anomaly indicates
deviation from a documented baseline and does not prove failure or theft.

------------------------------------------------------------------------

# 7. Important Project Rules

1.  Preserve the original Excel workbook in `data/raw/`.
2.  Never overwrite raw data during cleaning.
3.  Do not invent actual electricity, weather, or solar-generation
    records.
4.  Keep estimated or simulated values clearly labeled.
5.  Verify data provenance before presenting a value as an actual
    measurement.
6.  Use chronological validation for forecasting.
7.  Avoid target leakage.
8.  Compare ML models with a simple baseline.
9.  Do not claim hourly or real-time forecasting from monthly data.
10. Do not claim building-wise analysis.
11. Keep tariffs, PV capacity, battery parameters, and emission factors
    configurable.
12. Show assumptions and units in the dashboard.
13. Use modular Python files instead of one oversized application
    script.
14. Test calculations independently before integrating them into
    Streamlit.
15. Prefer reliable and explainable results over unnecessary complexity.

------------------------------------------------------------------------

# 8. How the Project Works --- In One View

``` text
EXCEL DATASET
      |
      v
DATA UNDERSTANDING
      |
      v
DATA CLEANING
      |
      v
EXPLORATORY DATA ANALYSIS
      |
      v
MACHINE LEARNING
Monthly Electricity Demand Forecast
      |
      +----------------------+
      |                      |
      v                      v
SOLAR ESTIMATION       ANOMALY DETECTION
      |                      |
      v                      v
ENERGY ALLOCATION      ALERT GENERATION
      |
      v
COST AND CARBON ANALYSIS
      |
      v
WHAT-IF SIMULATOR
      |
      v
SHAP EXPLAINABILITY
      |
      v
STREAMLIT DASHBOARD
      |
      v
ENERGY PLANNING RECOMMENDATIONS
```

## 9. Final Project Description

**Green Energy Grid Demand Predictor for Smart Campuses** is a
campus-level energy analytics and machine learning application that
forecasts monthly electricity demand, estimates potential solar
generation, detects unusual consumption, and evaluates energy-allocation
scenarios. It combines predictive analytics, renewable-energy
estimation, anomaly detection, cost and carbon calculations, and
explainable AI in an interactive Streamlit dashboard.

The project aims to help campus energy planners make more informed
monthly energy decisions, understand grid dependency, and evaluate
potential savings through renewable-energy utilization.

------------------------------------------------------------------------

**Project development approach:** Build in phases, validate every
calculation, document every assumption, and integrate only tested
modules into the final application.
