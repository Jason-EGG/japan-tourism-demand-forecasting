import matplotlib.pyplot as plt
import pandas as pd


def connect_forecast(history, forecast):
    last_actual = history.iloc[-1]

    bridge = pd.Series(
        [last_actual, forecast.iloc[0]],
        index=[history.index[-1], forecast.index[0]]
    )

    return pd.concat([bridge, forecast.iloc[1:]])


def plot_single_forecast(actual_series, forecast_series, title,
                         lower=None, upper=None):
    plt.figure(figsize=(12, 6))

    plt.plot(
        actual_series.index,
        actual_series,
        label="Actual",
        color="black"
    )

    plt.plot(
        forecast_series.index,
        forecast_series,
        label="Forecast",
        color="blue",
        linewidth=2
    )

    if lower is not None and upper is not None:
        plt.fill_between(
            forecast_series.index,
            lower,
            upper,
            color="blue",
            alpha=0.2,
            label="95% CI"
        )

    plt.title(title)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.show()


def plot_model_comparison(history, forecasts_dict):
    plt.figure(figsize=(12, 6))

    history_slice = history.iloc[-36:]

    plt.plot(
        history_slice.index,
        history_slice.values,
        label="Historical",
        linewidth=2
    )

    for name, forecast in forecasts_dict.items():
        plt.plot(
            forecast.index,
            forecast.values,
            label=name,
            linewidth=2
        )

    plt.title("Model Forecast Comparison")
    plt.ylabel("Visitor Arrivals")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def plot_error_comparison(metrics_dict):
    model_names = list(metrics_dict.keys())

    metric_key = (
        "SMAPE"
        if "SMAPE" in list(metrics_dict.values())[0]
        else "MAPE"
    )

    metric_values = [metrics_dict[m][metric_key] for m in model_names]

    plt.figure(figsize=(8, 5))

    bars = plt.bar(model_names, metric_values)

    plt.title(f"Model Comparison ({metric_key})")
    plt.ylabel(f"{metric_key} (%)")

    for bar, value in zip(bars, metric_values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.2f}",
            ha="center",
            va="bottom"
        )

    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.show()


def plot_scenario_forecast(actual, scenario_dict, split_date, years=3):
    plt.figure(figsize=(12, 6))

    cutoff = actual.index.max() - pd.DateOffset(years=years)
    actual_recent = actual[actual.index >= cutoff]

    plt.plot(actual_recent, label="Historical", linewidth=2)

    for name, forecast in scenario_dict.items():
        plt.plot(forecast, label=name, linewidth=2)

    plt.axvline(
        split_date,
        linestyle="--",
        color="black",
        label="Forecast Start"
    )

    plt.title("Tourism Demand Forecast (Scenario-Based)")
    plt.xlabel("Date")
    plt.ylabel("Visitor Arrivals")
    plt.legend()
    plt.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()