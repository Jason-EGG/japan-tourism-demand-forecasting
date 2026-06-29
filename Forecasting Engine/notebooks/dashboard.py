import sys
from pathlib import Path
import pickle
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
sys.path.append(str(SRC_PATH))

from config import TARGET, EXOG_VARS, PROCESSED_PATH, MODELS_PATH
from models.sarimax_model import forecast_sarimax


st.set_page_config(page_title="Japan Tourism Forecasting", layout="centered")

st.title("Japan Tourism Forecasting")
st.caption("Final Year Project - Forecasting, Simulation, & Model Interpretation")


@st.cache_data
def load_metrics():
    return pd.read_csv(PROCESSED_PATH / "model_comparison.csv", index_col=0)


@st.cache_data
def load_forecasts():
    df = pd.read_csv(PROCESSED_PATH / "model_forecasts.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df


@st.cache_data
def load_hierarchical():
    df = pd.read_csv(PROCESSED_PATH / "hierarchical_results.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df


@st.cache_data
def load_dataset():
    df = pd.read_csv(PROCESSED_PATH / "final_dataset_v2.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df.set_index("Date").sort_index().asfreq("MS")


@st.cache_resource
def load_model():
    with open(MODELS_PATH / "sarimax.pkl", "rb") as f:
        return pickle.load(f)


metrics_df = load_metrics()
forecasts_df = load_forecasts()
hier_df = load_hierarchical()
df = load_dataset()
sarimax_model = load_model()


tabs = st.tabs([
    "Overview",
    "Model Comparison",
    "Hierarchical",
    "Scenario",
    "Interpretation",
    "Conclusion"
])


# Overview
with tabs[0]:
    st.subheader("Historical Tourism Arrivals")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df.index, df[TARGET], color="black")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)

    st.caption("Monthly tourist arrivals to Japan over time.")

    st.markdown("""
This dashboard presents forecasts of tourist arrivals to Japan.
It allows comparison between different models and provides a simple scenario tool to explore potential future changes.
""")


# Model Comparison
with tabs[1]:
    st.subheader("Model Comparison (12-Month Holdout)")

    model_list = [c for c in forecasts_df.columns if c not in ["date", "actual"]]

    selected_model = st.selectbox("Select model", model_list)
    show_all = st.checkbox("Show all models", value=False)

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        forecasts_df["date"],
        forecasts_df["actual"],
        label="Actual",
        color="black",
        linewidth=2
    )

    if show_all:
        for m in model_list:
            ax.plot(forecasts_df["date"], forecasts_df[m], label=m)
    else:
        for m in model_list:
            ax.plot(
                forecasts_df["date"],
                forecasts_df[m],
                linewidth=3 if m == selected_model else 1,
                alpha=1 if m == selected_model else 0.3,
                label=m if m == selected_model else None
            )

    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)

    st.caption("Black line represents actual values; other lines show model predictions.")

    metric_col = "SMAPE" if "SMAPE" in metrics_df.columns else "MAPE"

    col1, col2, col3 = st.columns(3)
    col1.metric("MAE", f"{metrics_df.loc[selected_model, 'MAE']:,.0f}")
    col2.metric("RMSE", f"{metrics_df.loc[selected_model, 'RMSE']:,.0f}")
    col3.metric(metric_col, f"{metrics_df.loc[selected_model, metric_col]:.2f}")

    st.markdown("### Full Results")
    st.dataframe(metrics_df.sort_values(metric_col))

    st.markdown("Lower values indicate better model performance.")


# Hierarchical
with tabs[2]:
    st.subheader("Bottom-Up Forecast")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(hier_df["date"], hier_df["actual"], label="Actual", color="black")
    ax.plot(hier_df["date"], hier_df["forecast"], label="Forecast")
    ax.fill_between(hier_df["date"], hier_df["lower"], hier_df["upper"], alpha=0.2)

    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)

    st.markdown("""
The bottom-up approach models each country of origin separately before aggregating them.
This allows the model to capture differences in behaviour across markets.
""")


# Scenario
with tabs[3]:
    st.subheader("Scenario Simulation")

    forex_change = st.slider("Exchange rate change (%)", -30, 30, 0)
    search_change = st.slider("Search trend change (%)", -50, 50, 0)
    trigger_olympics = st.checkbox("Trigger Olympics")

    st.markdown("""
Adjust the inputs to explore how changes in exchange rates or search interest may affect the forecast.
The model remains fixed; only the inputs are modified.
""")

    horizon = 12
    last_date = df.index[-1]

    future_dates = pd.date_range(
        last_date + pd.DateOffset(months=1),
        periods=horizon,
        freq="MS"
    )

    baseline_exog = df[EXOG_VARS].iloc[-12:].mean().to_frame().T
    baseline_exog = pd.concat([baseline_exog] * horizon)
    baseline_exog.index = future_dates

    baseline_forecast, _, _ = forecast_sarimax(
        sarimax_model,
        horizon,
        baseline_exog
    )

    baseline_total = baseline_forecast.sum()

    scenario_exog = baseline_exog.copy()

    for col in scenario_exog.columns:
        if "forex" in col:
            scenario_exog[col] *= (1 + forex_change / 100)

    scenario_exog["Web_Search_Trend"] *= (1 + search_change / 100)

    if trigger_olympics:
        scenario_exog["is_olympics"] = 1

    scenario_forecast, lower, upper = forecast_sarimax(
        sarimax_model,
        horizon,
        scenario_exog
    )

    scenario_total = scenario_forecast.sum()
    delta_pct = (scenario_total - baseline_total) / baseline_total * 100

    fig, ax = plt.subplots(figsize=(8, 4))
    history = df[TARGET].iloc[-24:]

    ax.plot(history.index, history, label="History", color="black")
    ax.plot(scenario_forecast.index, scenario_forecast, label="Scenario")
    ax.fill_between(scenario_forecast.index, lower, upper, alpha=0.2)

    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)

    st.caption("Forecast changes based on adjusted inputs.")

    col1, col2 = st.columns(2)
    col1.metric("Baseline (12-month total)", f"{baseline_total:,.0f}")
    col2.metric("Impact (%)", f"{delta_pct:.2f}")


# Interpretation
with tabs[4]:
    st.subheader("Model Interpretation")

    params = sarimax_model.params
    pvalues = sarimax_model.pvalues

    coef_df = pd.DataFrame({
        "Coefficient": [params.get(v, np.nan) for v in EXOG_VARS],
        "p-value": [pvalues.get(v, np.nan) for v in EXOG_VARS]
    }, index=EXOG_VARS)

    stds = df[EXOG_VARS].std()
    coef_df["Impact"] = coef_df.index.map(
        lambda x: params.get(x, 0) * stds.get(x, 0)
    )

    coef_df = coef_df.sort_values("Impact", key=lambda x: abs(x), ascending=False)

    st.dataframe(coef_df)

    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(coef_df[["Impact"]], annot=True, cmap="coolwarm", center=0)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)

    st.markdown("""
This section highlights which variables have the strongest influence on the model.
Positive values indicate an increase in arrivals, while negative values indicate a decrease.
Lower p-values suggest more reliable estimates.
""")


# Conclusion
with tabs[5]:
    st.subheader("Key Findings")

    metric_col = "SMAPE" if "SMAPE" in metrics_df.columns else "MAPE"
    best_model = metrics_df.sort_values(metric_col).index[0]

    st.markdown(f"""
• **{best_model}** achieved the best performance across evaluation metrics  
• The bottom-up approach outperformed the aggregate model  
• External shocks (e.g. COVID-19) had the largest impact on demand  
• Exchange rates and search trends showed moderate influence  
• SARIMAX was selected for scenario analysis due to interpretability  
""")