import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error


def calculate_metrics(actual, forecast):
    actual = pd.Series(actual)
    forecast = pd.Series(forecast, index=actual.index)

    mae = mean_absolute_error(actual, forecast)
    rmse = np.sqrt(mean_squared_error(actual, forecast))

    denominator = (np.abs(actual) + np.abs(forecast)) / 2
    mask = denominator != 0

    smape = np.mean(
        np.abs(actual[mask] - forecast[mask]) / denominator[mask]
    ) * 100

    return mae, rmse, smape


def rolling_cross_validation(
    df,
    target,
    exog_vars,
    model_train_func,
    model_forecast_func,
    horizon=12,
    min_train_size=120
):
    mae_list, rmse_list, smape_list = [], [], []

    total_obs = len(df)

    for end_train in range(min_train_size, total_obs - horizon + 1):
        train = df.iloc[:end_train]
        test = df.iloc[end_train:end_train + horizon]

        if len(test) < horizon:
            continue

        y_train = train[target]
        y_test = test[target]

        exog_train = train[exog_vars]
        exog_test = test[exog_vars]

        try:
            model = model_train_func(y_train, exog_train)
            forecast_output = model_forecast_func(model, horizon, exog_test)

            if isinstance(forecast_output, tuple):
                forecast = forecast_output[0]
            else:
                forecast = forecast_output

            forecast = pd.Series(forecast, index=y_test.index)

            if (y_test <= 0).any():
                continue

            mae, rmse, smape = calculate_metrics(y_test, forecast)

            mae_list.append(mae)
            rmse_list.append(rmse)
            smape_list.append(smape)

        except Exception:
            continue

    if len(mae_list) == 0:
        return {
            "MAE": None,
            "RMSE": None,
            "SMAPE": None,
            "Folds": 0
        }

    return {
        "MAE": round(np.mean(mae_list), 2),
        "RMSE": round(np.mean(rmse_list), 2),
        "SMAPE": round(np.mean(smape_list), 2),
        "Folds": len(mae_list)
    }