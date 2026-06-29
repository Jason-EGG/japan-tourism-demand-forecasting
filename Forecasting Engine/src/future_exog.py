import pandas as pd
import numpy as np

# simulates future variables
def generate_future_exog(df, exog_vars, horizon):
    np.random.seed(42)

    future_index = pd.date_range(
        start=df.index[-1] + pd.offsets.MonthBegin(),
        periods=horizon,
        freq="MS"
    )

    future_exog = pd.DataFrame(index=future_index)

    for col in exog_vars:
        if col not in df.columns:
            continue

        series = df[col].dropna()

        if "is_" in col:
            future_exog[col] = 0

            if col == "is_osaka_expo":
                future_exog.loc[
                    (future_exog.index >= "2025-04-01") &
                    (future_exog.index <= "2025-10-01"),
                    col
                ] = 1

        # uses a recent average growth rate with decay for trends and forex
        elif "forex" in col.lower():
            recent = series.tail(12)
            growth = recent.pct_change().mean()
            growth = np.nan_to_num(growth)
            growth = np.clip(growth, -0.01, 0.01)

            last_val = series.iloc[-1]

            values = []
            for i in range(1, horizon + 1):
                decay = np.exp(-i / 3)
                val = last_val * (1 + growth * i * decay)

                val = max(val, 0)
                val = min(val, last_val * 1.1)

                values.append(val)

            future_exog[col] = values

        elif "trend" in col.lower():
            recent = series.tail(12)
            growth = recent.pct_change().mean()
            growth = np.nan_to_num(growth)
            growth = np.clip(growth, -0.01, 0.01)

            last_val = series.iloc[-1]

            trend_values = []
            for i in range(1, horizon + 1):
                decay = np.exp(-i / 6)
                val = last_val * (1 + growth * i * decay)

                val = max(val, 0)
                val = min(val, last_val * 1.1)

                trend_values.append(val)

            monthly_avg = series.groupby(series.index.month).mean()
            mean_val = series.mean() if series.mean() != 0 else 1

            seasonal_factor = [
                monthly_avg.get(m, last_val) / mean_val
                for m in future_exog.index.month
            ]

            noise = np.random.normal(0, 0.015, horizon)

            future_exog[col] = (
                np.array(trend_values)
                * np.array(seasonal_factor)
                * (1 + noise)
            )

        # for "gepu", uses a simple linear extrapolation based on recent trend
        elif "gepu" in col.lower():
            last_val = series.iloc[-1]

            recent = series.tail(12)
            trend = recent.diff().mean()

            future_exog[col] = [
                last_val + i * trend for i in range(1, horizon + 1)
            ]

        else:
            future_exog[col] = series.iloc[-1]

    return future_exog