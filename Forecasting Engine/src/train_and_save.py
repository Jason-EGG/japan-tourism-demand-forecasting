import pickle
import pandas as pd


# Model imports
from models.sarimax_model import train_sarimax, forecast_sarimax
from models.prophet_model import train_prophet, forecast_prophet
from models.rf_model import train_rf, forecast_rf
from models.xgb_model import train_xgb, forecast_xgb
from bottom_up import bottom_up_forecast as sarimax_bottom_up, bottom_up_future_forecast
from evaluation import evaluate
from config import TARGET, FORECAST_HORIZON, EXOG_VARS, PROJECT_ROOT, MODELS_PATH, PROCESSED_PATH

MODELS_PATH.mkdir(exist_ok=True)
PROCESSED_PATH.mkdir(exist_ok=True)


print("Loading dataset...")

df = pd.read_csv(PROCESSED_PATH / "final_dataset_v2.csv")
df["Date"] = pd.to_datetime(df["Date"])
df = df.set_index("Date").sort_index().asfreq("MS")
df = df.dropna()
df = df[df[TARGET] > 0]

# Train-test split
train = df.iloc[:-FORECAST_HORIZON]
test = df.iloc[-FORECAST_HORIZON:]

y_train = train[TARGET]
y_test = test[TARGET]


# SARIMAX (Top-Down)
print("Training SARIMAX (Top-Down)...")

sarimax_model = train_sarimax(y_train, train[EXOG_VARS])

with open(MODELS_PATH / "sarimax.pkl", "wb") as f:
    pickle.dump(sarimax_model, f)

sarimax_forecast, _, _ = forecast_sarimax(
    sarimax_model,
    FORECAST_HORIZON,
    test[EXOG_VARS]
)

metrics = {}
metrics["SARIMAX (Top-Down)"] = evaluate(y_test, sarimax_forecast)


# Prophet
print("Training Prophet...")

prophet_model = train_prophet(train, TARGET, EXOG_VARS)
prophet_forecast = forecast_prophet(prophet_model, test, EXOG_VARS)
prophet_forecast = pd.Series(prophet_forecast, index=y_test.index)

metrics["Prophet"] = evaluate(y_test, prophet_forecast)


# Machine Learning models (RF, XGB)
print("Training RF & XGB...")

df_ml = df.copy()

for lag in [1, 2, 3, 6, 12]:
    df_ml[f"lag_{lag}"] = df_ml[TARGET].shift(lag)

df_ml = df_ml.dropna()

X = df_ml.drop(columns=[TARGET])
y = df_ml[TARGET]

X_train = X.iloc[:-FORECAST_HORIZON]
X_test = X.iloc[-FORECAST_HORIZON:]
y_test_ml = y.iloc[-FORECAST_HORIZON:]

rf_model = train_rf(X_train, y.iloc[:-FORECAST_HORIZON])
rf_forecast = forecast_rf(rf_model, X_test)
metrics["Random Forest"] = evaluate(y_test_ml, rf_forecast)

xgb_model = train_xgb(X_train, y.iloc[:-FORECAST_HORIZON])
xgb_forecast = forecast_xgb(xgb_model, X_test)
metrics["XGBoost"] = evaluate(y_test_ml, xgb_forecast)


# SARIMAX (Bottom-Up)
print("Computing SARIMAX (Bottom-Up)...")

bu_mean, bu_lower, bu_upper, bu_actual = sarimax_bottom_up(
    PROJECT_ROOT / "data" / "raw" / "jnto_arrivals_2003-2025.csv",
    PROJECT_ROOT / "data" / "processed" / "final_exog_only.csv"
)

bu_mean = bu_mean.reindex(y_test.index)
bu_actual = bu_actual.reindex(y_test.index)

metrics["SARIMAX (Bottom-Up)"] = evaluate(bu_actual, bu_mean)

# Save bottom-up results
bu_results = pd.DataFrame({
    "date": bu_mean.index,
    "actual": bu_actual.values,
    "forecast": bu_mean.values,
    "lower": bu_lower.values,
    "upper": bu_upper.values
})

bu_results.to_csv(PROCESSED_PATH / "hierarchical_results.csv", index=False)

# Save metrics
metrics_df = pd.DataFrame(metrics).T
metrics_df.to_csv(PROCESSED_PATH / "model_comparison.csv")

# Save forecasts
print("Saving holdout forecasts...")

forecast_df = pd.DataFrame({
    "date": test.index,
    "actual": y_test.values,
    "SARIMAX (Top-Down)": sarimax_forecast.values,
    "Prophet": prophet_forecast.values,
    "Random Forest": rf_forecast,
    "XGBoost": xgb_forecast,
    "SARIMAX (Bottom-Up)": bu_mean.values
})

forecast_df.to_csv(PROCESSED_PATH / "model_forecasts.csv", index=False)


# Export for mobile app
print("Exporting forecast for mobile app...")

history_years = 3
history = df.iloc[-(history_years * 12):][TARGET]

future_horizon = FORECAST_HORIZON

bu_future = bottom_up_future_forecast(
    PROJECT_ROOT / "data" / "raw" / "jnto_arrivals_2003-2025.csv",
    PROJECT_ROOT / "data" / "processed" / "final_exog_only.csv",
    future_horizon,
    EXOG_VARS
)

forecast_series = bu_future
combined = pd.concat([history, forecast_series])

mobile_df = pd.DataFrame({
    "date": combined.index,
    "arrivals": combined.values
})

mobile_path = (
    PROJECT_ROOT.parent / "Mobile App" / "japan_tourism_app" / "assets" / "data" / "forecast_output.csv"
)

mobile_path.parent.mkdir(parents=True, exist_ok=True)
mobile_df.to_csv(mobile_path, index=False)

print(f"Saved mobile forecast to {mobile_path}")
print("All models trained and saved successfully.")