from prophet import Prophet
import pandas as pd


def train_prophet(train_df, target, exog_vars):
    prophet_df = train_df.reset_index()[["Date", target]]
    prophet_df.columns = ["ds", "y"] # rename date and target column

    model = Prophet(yearly_seasonality=True)

    for var in exog_vars:
        model.add_regressor(var)
        prophet_df[var] = train_df[var].values

    model.fit(prophet_df)

    return model


def forecast_prophet(model, df_input, exog_vars):
    future = pd.DataFrame({
        "ds": df_input.index
    })

    for var in exog_vars:
        future[var] = df_input[var].values

    forecast = model.predict(future)

    return pd.Series(
        forecast["yhat"].values,
        index=df_input.index
    )