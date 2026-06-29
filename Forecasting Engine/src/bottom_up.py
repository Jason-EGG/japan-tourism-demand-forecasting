import pandas as pd
from future_exog import generate_future_exog
from statsmodels.tsa.statespace.sarimax import SARIMAX


def bottom_up_forecast(arrivals_path, features_path, horizon=12):
    df_arr = pd.read_csv(arrivals_path)

    month_map = {
        "Jan.": 1, "Feb.": 2, "Mar.": 3, "Apr.": 4,
        "May": 5, "Jun.": 6, "Jul.": 7, "Aug.": 8,
        "Sep.": 9, "Oct.": 10, "Nov.": 11, "Dec.": 12
    }

    df_arr["Month_Num"] = df_arr["Month (abbr)"].map(month_map)
    df_arr["Date"] = pd.to_datetime(
        dict(year=df_arr["Year"], month=df_arr["Month_Num"], day=1)
    )

    df_arr["Visitor Arrivals"] = pd.to_numeric(
        df_arr["Visitor Arrivals"].astype(str).str.replace(",", ""),
        errors="coerce"
    )

    df_pivot = df_arr.pivot_table(
        index="Date",
        columns="Country/Area",
        values="Visitor Arrivals",
        aggfunc="sum"
    ).fillna(0)

    df_pivot = df_pivot.asfreq("MS")

    top_5 = df_pivot.sum().sort_values(ascending=False).head(5).index.tolist()

    df_pivot["Total"] = df_pivot.sum(axis=1)
    df_pivot["RestOfWorld"] = df_pivot["Total"] - df_pivot[top_5].sum(axis=1)

    components = top_5 + ["RestOfWorld"]

    df_feat = pd.read_csv(features_path)
    df_feat["Date"] = pd.to_datetime(df_feat["Date"])
    df_feat = df_feat.set_index("Date").asfreq("MS")

    df_full = df_pivot.join(df_feat, how="inner")
    df_full = df_full.ffill().bfill()
    df_full = df_full[df_full["Total"] > 0]

    train = df_full.iloc[:-horizon]
    test = df_full.iloc[-horizon:]

    mean_forecasts = {}
    lower_forecasts = {}
    upper_forecasts = {}

    currency_map = {
        "China": "forex_cny_jpy",
        "South Korea": "forex_krw_jpy",
        "Taiwan": "forex_twd_jpy",
        "Hong Kong": "forex_hkd_jpy"
    }

    base_exog = [
        "is_covid_closure",
        "is_olympics",
        "is_osaka_expo",
        "is_rugby_wc",
        "Web_Search_Trend",
        "YT_Search_Trend"
    ]

    for comp in components:
        exog_vars = base_exog.copy()

        if comp in currency_map:
            exog_vars.append(currency_map[comp])
        else:
            exog_vars.append("forex_usd_jpy")

        exog_vars = [c for c in exog_vars if c in df_full.columns]

        try:
            model = SARIMAX(
                train[comp],
                exog=train[exog_vars],
                order=(1, 1, 1),
                seasonal_order=(1, 1, 1, 12),
                enforce_stationarity=False,
                enforce_invertibility=False
            )

            fit = model.fit(disp=False)

            future_exog = generate_future_exog(df_full, exog_vars, horizon)

            forecast_obj = fit.get_forecast(
                steps=horizon,
                exog=future_exog
            )

            mean = forecast_obj.predicted_mean
            conf = forecast_obj.conf_int()

            lower = conf.iloc[:, 0]
            upper = conf.iloc[:, 1]

            mean_forecasts[comp] = mean
            lower_forecasts[comp] = lower
            upper_forecasts[comp] = upper

        except Exception:
            mean_forecasts[comp] = pd.Series(
                train[comp].mean(),
                index=test.index
            )
            lower_forecasts[comp] = mean_forecasts[comp]
            upper_forecasts[comp] = mean_forecasts[comp]

    mean_df = pd.DataFrame(mean_forecasts)
    lower_df = pd.DataFrame(lower_forecasts)
    upper_df = pd.DataFrame(upper_forecasts)

    total_mean = mean_df.sum(axis=1)
    total_lower = lower_df.sum(axis=1)
    total_upper = upper_df.sum(axis=1)

    actual_total = test["Total"]

    return total_mean, total_lower, total_upper, actual_total


def bottom_up_future_forecast(arrivals_path, features_path, horizon, exog_vars):
    import pandas as pd
    from models.sarimax_model import train_sarimax, forecast_sarimax
    from future_exog import generate_future_exog

    df_arr = pd.read_csv(arrivals_path)

    month_map = {
        "Jan.": 1, "Feb.": 2, "Mar.": 3, "Apr.": 4,
        "May": 5, "Jun.": 6, "Jul.": 7, "Aug.": 8,
        "Sep.": 9, "Oct.": 10, "Nov.": 11, "Dec.": 12
    }

    df_arr["Month_Num"] = df_arr["Month (abbr)"].map(month_map)
    df_arr["Date"] = pd.to_datetime(
        dict(year=df_arr["Year"], month=df_arr["Month_Num"], day=1)
    )

    df_arr["Visitor Arrivals"] = pd.to_numeric(
        df_arr["Visitor Arrivals"].astype(str).str.replace(",", ""),
        errors="coerce"
    )

    df_pivot = df_arr.pivot_table(
        index="Date",
        columns="Country/Area",
        values="Visitor Arrivals",
        aggfunc="sum"
    ).fillna(0)

    df_pivot = df_pivot.asfreq("MS")

    top_5 = df_pivot.sum().sort_values(ascending=False).head(5).index.tolist()
    print("Top 5 source markets:", top_5)

    df_pivot["Total"] = df_pivot.sum(axis=1)
    df_pivot["RestOfWorld"] = df_pivot["Total"] - df_pivot[top_5].sum(axis=1)

    components = top_5 + ["RestOfWorld"]

    df_feat = pd.read_csv(features_path)
    df_feat["Date"] = pd.to_datetime(df_feat["Date"])
    df_feat = df_feat.set_index("Date").asfreq("MS")

    df_full = df_pivot.join(df_feat, how="inner")
    df_full = df_full.ffill().bfill()
    df_full = df_full[df_full["Total"] > 0]

    currency_map = {
        "China": "forex_cny_jpy",
        "South Korea": "forex_krw_jpy",
        "Taiwan": "forex_twd_jpy",
        "Hong Kong": "forex_hkd_jpy"
    }

    base_exog = [
        "is_covid_closure",
        "is_olympics",
        "is_osaka_expo",
        "is_rugby_wc",
        "Web_Search_Trend"
    ]

    forecasts = []

    for comp in components:
        exog_vars_local = base_exog.copy()

        if comp in currency_map:
            exog_vars_local.append(currency_map[comp])
        else:
            exog_vars_local.append("forex_usd_jpy")

        exog_vars_local = [c for c in exog_vars_local if c in df_full.columns]

        y = df_full[comp]
        exog_clean = df_full[exog_vars_local]

        try:
            model = train_sarimax(y, exog_clean)

            future_exog = generate_future_exog(df_full, exog_vars_local, horizon)

            forecast, _, _ = forecast_sarimax(
                model,
                horizon,
                future_exog
            )

            forecasts.append(forecast)

        except Exception as e:
            print(f"[WARNING] Failed for {comp}: {e}")
            fallback = pd.Series(y.mean(), index=future_exog.index)
            forecasts.append(fallback)

    total_forecast = sum(forecasts)

    return total_forecast