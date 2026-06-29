from statsmodels.tsa.statespace.sarimax import SARIMAX


def train_sarimax(y_train, exog_train):
    model = SARIMAX(
        y_train,
        exog=exog_train,
        order=(1, 1, 1),                # short-term relationships
        seasonal_order=(1, 1, 1, 12),   # captures yearly seasonality
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    try:
        result = model.fit(
            disp=False,
            maxiter=200
        )
    except Exception:
        result = model.fit(
            method="powell",
            disp=False
        )

    return result


def forecast_sarimax(model, steps, exog):
    forecast_obj = model.get_forecast(
        steps=steps,
        exog=exog
    )

    mean_forecast = forecast_obj.predicted_mean
    conf_int = forecast_obj.conf_int()

    lower = conf_int.iloc[:, 0]
    upper = conf_int.iloc[:, 1]

    return mean_forecast, lower, upper