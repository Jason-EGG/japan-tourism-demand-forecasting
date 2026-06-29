import pandas as pd
import numpy as np

from models.sarimax_model import train_sarimax, forecast_sarimax
from models.prophet_model import train_prophet, forecast_prophet
from models.rf_model import train_rf, forecast_rf
from models.xgb_model import train_xgb, forecast_xgb
from bottom_up import bottom_up_forecast, bottom_up_future_forecast
from rolling_cv import rolling_cross_validation

from visualisation import (
    plot_scenario_forecast,
    plot_single_forecast,
    plot_model_comparison,
    plot_error_comparison,
    connect_forecast
)

from future_exog import generate_future_exog
from sklearn.metrics import mean_absolute_error, mean_squared_error
from config import TARGET, FORECAST_HORIZON, EXOG_VARS, PROCESSED_PATH, RAW_PATH


def calculate_interval_coverage(actual, lower, upper):
    actual = pd.Series(actual)
    lower = pd.Series(lower, index=actual.index)
    upper = pd.Series(upper, index=actual.index)

    inside = (actual >= lower) & (actual <= upper)
    return round(inside.mean() * 100, 2)


def evaluate(actual, forecast):
    if not isinstance(forecast, pd.Series):
        forecast = pd.Series(forecast, index=actual.index)

    actual, forecast = actual.align(forecast, join="inner")

    mae = mean_absolute_error(actual, forecast)
    rmse = np.sqrt(mean_squared_error(actual, forecast))

    mask = actual != 0
    mape = np.mean(
        np.abs((actual[mask] - forecast[mask]) / actual[mask])
    ) * 100

    return {
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "MAPE": round(mape, 2)
    }

def train_sarimax_wrapper(y, exog):
    return train_sarimax(y, exog)


def forecast_sarimax_wrapper(model, horizon, exog_future):
    forecast, _, _ = forecast_sarimax(model, horizon, exog_future)
    return forecast


def crop_recent(series, years=2):
    cutoff = series.index.max() - pd.DateOffset(years=years)
    return series[series.index >= cutoff]


def run_pipeline():

    # load and preprocess data
    df = pd.read_csv(PROCESSED_PATH / "final_dataset_v2.csv")

    df["Date"] = pd.to_datetime(df["Date"])
    df = df.set_index("Date").sort_index().asfreq("MS")

    df[TARGET] = pd.to_numeric(df[TARGET], errors="coerce")
    for col in EXOG_VARS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=[TARGET] + EXOG_VARS)
    df = df[df[TARGET] > 0]

    print("Data range:", df.index.min(), "→", df.index.max())

    # split into train and test
    train = df.iloc[:-FORECAST_HORIZON]
    test = df.iloc[-FORECAST_HORIZON:]

    y_train = train[TARGET]
    y_test = test[TARGET]


    # run models and evaluate
    # SARIMAX
    print("\n===== SARIMAX =====")
    sarimax_model = train_sarimax(y_train, train[EXOG_VARS])

    sarimax_forecast_test, lower_test, upper_test = forecast_sarimax(
        sarimax_model,
        FORECAST_HORIZON,
        test[EXOG_VARS]
    )

    sarimax_metrics = evaluate(y_test, sarimax_forecast_test)
    print(sarimax_metrics)

    # Rolling Cross Validation
    print("\n===== Rolling Cross Validation (SARIMAX) =====")

    rolling_results = rolling_cross_validation(
        df=df,
        target=TARGET,
        exog_vars=EXOG_VARS,
        model_train_func=train_sarimax_wrapper,
        model_forecast_func=forecast_sarimax_wrapper,
        horizon=FORECAST_HORIZON,
        min_train_size=120
    )
    
    print("Rolling CV Results:", rolling_results)

    coverage = calculate_interval_coverage(y_test, lower_test, upper_test)
    print("Coverage:", coverage, "%")


    # Machine Learning models
    df_ml = df.copy()

    for lag in [1, 2, 3, 6, 12]:
        df_ml[f"lag_{lag}"] = df_ml[TARGET].shift(lag)

    df_ml = df_ml.dropna()

    X = df_ml.drop(columns=[TARGET])
    y = df_ml[TARGET]

    X_train = X.iloc[:-FORECAST_HORIZON]
    X_test = X.iloc[-FORECAST_HORIZON:]
    y_train_ml = y.iloc[:-FORECAST_HORIZON]
    y_test_ml = y.iloc[-FORECAST_HORIZON:]

    # Random Forest
    print("\n===== Random Forest =====")
    rf_model = train_rf(X_train, y_train_ml)
    rf_forecast = forecast_rf(rf_model, X_test)
    rf_metrics = evaluate(y_test_ml, rf_forecast)
    print(rf_metrics)

    # XGBoost
    print("\n===== XGBoost =====")
    xgb_model = train_xgb(X_train, y_train_ml)
    xgb_forecast = forecast_xgb(xgb_model, X_test)
    xgb_metrics = evaluate(y_test_ml, xgb_forecast)
    print(xgb_metrics)


    # Bottom-Up
    print("\n===== Bottom-Up =====")
    bu_mean, bu_lower, bu_upper, bu_actual = bottom_up_forecast(
        RAW_PATH / "jnto_arrivals_2003-2025.csv",
        PROCESSED_PATH / "final_exog_only.csv"
    )

    bu_mean = bu_mean.reindex(y_test.index)
    bu_actual = bu_actual.reindex(y_test.index)

    bu_metrics = evaluate(bu_actual, bu_mean)
    print(bu_metrics)


    # Prophet
    print("\n===== Prophet =====")
    prophet_model = train_prophet(train, TARGET, EXOG_VARS)

    prophet_forecast_test = forecast_prophet(
        prophet_model,
        test,
        EXOG_VARS
    )

    prophet_metrics = evaluate(y_test, prophet_forecast_test)
    print(prophet_metrics)


    # Future Forecast
    print("\n===== Future Forecast =====")

    #HALF = FORECAST_HORIZON // 2
    future_exog = generate_future_exog(df, EXOG_VARS, FORECAST_HORIZON)

    # SARIMAX future
    sarimax_model_full = train_sarimax(df[TARGET], df[EXOG_VARS])
    sarimax_future, lower, upper = forecast_sarimax(
        sarimax_model_full,
        FORECAST_HORIZON,
        future_exog
    )
    print("SARIMAX future forecast generated")

    # Prophet future
    prophet_model_full = train_prophet(df, TARGET, EXOG_VARS)
    prophet_future = forecast_prophet(
        prophet_model_full,
        future_exog,
        EXOG_VARS
    )
    print("Prophet future forecast generated")

    # Bottom-Up future
    bu_future = bottom_up_future_forecast(
        RAW_PATH / "jnto_arrivals_2003-2025.csv",
        PROCESSED_PATH / "final_exog_only.csv",
        FORECAST_HORIZON,
        EXOG_VARS
    )
    print("Bottom-Up future forecast generated")


    # visualisation
    plot_single_forecast(
        bu_actual,
        bu_mean,
        "Bottom-Up (Validation)",
        lower=bu_lower,
        upper=bu_upper
    )

    rf_series = pd.Series(rf_forecast, index=y_test_ml.index).reindex(y_test.index)
    xgb_series = pd.Series(xgb_forecast, index=y_test_ml.index).reindex(y_test.index)

    history_2y = crop_recent(df[TARGET], years=2)

    plot_model_comparison(history_2y, {
        "SARIMAX": sarimax_forecast_test,
        "Random Forest": rf_series,
        "XGBoost": xgb_series,
        "Bottom-Up": bu_mean
    })

    plot_error_comparison({
        "SARIMAX": sarimax_metrics,
        "Random Forest": rf_metrics,
        "XGBoost": xgb_metrics,
        "Bottom-Up": bu_metrics
    })

    sarimax_plot = connect_forecast(df[TARGET], sarimax_future)
    prophet_plot = connect_forecast(df[TARGET], prophet_future)
    bu_plot = connect_forecast(df[TARGET], bu_future)

    history_1y = crop_recent(df[TARGET], years=1)

    plot_scenario_forecast(
        history_1y,
        {
            "SARIMAX": sarimax_plot,
            "Prophet": prophet_plot,
            "Bottom-Up": bu_plot
        },
        split_date=df.index[-1]
    )


if __name__ == "__main__":
    run_pipeline()