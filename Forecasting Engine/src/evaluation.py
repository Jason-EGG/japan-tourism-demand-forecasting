import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error


def evaluate(actual, forecast):
    mae = mean_absolute_error(actual, forecast)
    rmse = np.sqrt(mean_squared_error(actual, forecast))

    denominator = (np.abs(actual) + np.abs(forecast)) / 2
    mask = denominator != 0

    smape = np.mean(
        np.abs(actual[mask] - forecast[mask]) / denominator[mask]
    ) * 100

    return {
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "SMAPE": round(smape, 2)
    }