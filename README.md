# 🇯🇵 Japan Tourism Demand Forecasting System using Machine Learning

![Python](https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-02569B?logo=flutter&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-Regression-0C7BDC)
![Time Series](https://img.shields.io/badge/Time-Series-success)
![Final Year Project](https://img.shields.io/badge/Final%20Year-Project-orange)

A machine learning-based tourism demand forecasting system that predicts monthly inbound tourism demand for Japan using multiple forecasting models. The project provides forecast visualization through an interactive Streamlit dashboard and a Flutter mobile application.

**Final Year Project**

---

# 📖 Overview

Tourism demand is influenced by seasonality, exchange rates, weather conditions, holidays, and major events. Accurate forecasting enables governments, tourism agencies, businesses, and travellers to make better-informed decisions.

This project develops an end-to-end forecasting system that compares multiple statistical and machine learning models for predicting Japan's monthly inbound tourist arrivals. The generated forecasts are presented through an interactive Streamlit dashboard and a Flutter mobile application to support tourism planning and travel decision-making.

---

# 🎯 Project Highlights

- 🤖 Compared **five forecasting approaches**
- 📈 Achieved **5.09% MAPE** using Hierarchical Bottom-Up SARIMAX
- 📊 Interactive Streamlit dashboard for model comparison
- 🎛 Scenario simulation using economic and event-based inputs
- 📱 Flutter mobile application for tourists
- 📍 Google Places API integration
- 🌏 Tourism recommendation system based on predicted crowd levels

---

# ✨ Features

## 📊 Streamlit Dashboard

- Historical tourism trend visualization
- Forecast comparison across multiple models
- Hierarchical forecasting analysis
- Interactive scenario simulation
- Forecast interpretation
- Performance evaluation metrics

## 📱 Flutter Mobile Application

- Tourism demand forecast overview
- Monthly crowd level prediction
- Travel recommendations
- Place recommendation system
- Google Places search integration

---

# 🤖 Forecasting Models

| Model | Purpose |
|--------|----------|
| SARIMAX (Top-Down) | Statistical time-series forecasting |
| SARIMAX (Bottom-Up) | Hierarchical statistical forecasting |
| Prophet | Trend & seasonality forecasting |
| Random Forest | Ensemble machine learning regression |
| XGBoost | Gradient boosting regression |

---

# 🛠 Technology Stack

### Backend

- Python
- Pandas
- NumPy
- Scikit-learn
- Statsmodels
- Prophet
- XGBoost

### Dashboard

- Streamlit
- Matplotlib

### Mobile

- Flutter
- Dart

### APIs

- Google Places API

---

# 🏗 System Architecture

```text
                    Tourism Data Sources
 ┌──────────────────────────────────────────────────────┐
 │                                                      │
 │   JNTO   Exchange Rates   Weather   Events/Holidays  │
 │                                                      │
 └──────────────────────────────────────────────────────┘
                         │
                         ▼
                Data Preprocessing
                         │
                         ▼
               Feature Engineering
                         │
                         ▼
          Forecasting Model Training
                         │
     ┌───────────────────┼───────────────────┐
     │                   │                   │
     ▼                   ▼                   ▼
 SARIMAX             Prophet          Machine Learning
 (Top/Bottom-Up)                      (RF & XGBoost)
     │                   │                   │
     └───────────────────┼───────────────────┘
                         ▼
                 Forecast Generation
                         │
              Forecast CSV Files
                  ┌───────────────┐
                  ▼               ▼
        Streamlit Dashboard   Flutter App
```

---

# 📸 Screenshots

## 📊 Dashboard Overview

<p align="center">
  <img src="images/dashboard/dashboard_homepage.png" width="900">
</p>

---

## 📈 Model Comparison

<p align="center">
  <img src="images/dashboard/dashboard_model_comparison.png" width="900">
</p>

---

## 🎛 Scenario Simulation

<p align="center">
  <img src="images/dashboard/dashboard_scenario_simulation.png" width="900">
</p>

---

## 📱 Flutter Mobile Application

<p align="center">
  <img src="images/mobile/mobile_forecast_overview.png" width="220">
  <img src="images/mobile/mobile_forecast_detail.png" width="220">
  <img src="images/mobile/mobile_recommendations.png" width="220">
  <img src="images/mobile/mobile_search.png" width="220">
</p>

---

# 📈 Results

The forecasting models were evaluated using a **12-month holdout validation** to compare statistical and machine learning approaches. Performance was measured using Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and Mean Absolute Percentage Error (MAPE).

## 🏆 Holdout Test Performance

| Model | MAE | RMSE | MAPE (%) |
|------|------:|------:|------:|
| 🥇 **SARIMAX (Bottom-Up)** | **189,024** | **247,011** | **5.09** |
| SARIMAX (Top-Down) | 218,003 | 270,027 | 6.01 |
| XGBoost | 316,583 | 363,458 | 8.60 |
| Random Forest | 435,486 | 494,507 | 11.09 |
| Prophet | 659,285 | 702,546 | 18.39 |

*Lower values indicate better forecasting accuracy.*

---

## 🔍 Key Findings

- **SARIMAX (Bottom-Up)** achieved the highest forecasting accuracy across all evaluation metrics.
- The **hierarchical Bottom-Up forecasting strategy** outperformed the conventional Top-Down approach by modelling major tourism source markets individually before aggregating them into a national forecast.
- **XGBoost** was the strongest-performing machine learning model, outperforming Random Forest and Prophet.
- **Prophet** captured long-term trends but produced the highest forecasting errors during the holdout evaluation.
- The interactive dashboard enables users to compare forecasting behaviour across all models and analyse prediction accuracy visually.

---

## 🔄 Rolling Cross Validation

The best-performing SARIMAX model was further evaluated using an expanding-window rolling cross validation.

| Metric | Value |
|--------|------:|
| Average MAE | 399,604 |
| Average RMSE | 475,759 |
| Average SMAPE | 48.63% |
| Validation Folds | 145 |

Although the average SMAPE appears relatively high, this is primarily due to the COVID-19 period (2020–2021), during which international tourist arrivals dropped close to zero. Percentage-based error metrics become unstable when actual values are extremely small, resulting in inflated SMAPE despite reasonable absolute forecasting errors.

---

## 🌏 Hierarchical Forecasting

Instead of forecasting total arrivals directly, the Bottom-Up strategy first predicts demand for the five largest tourism source markets while grouping the remaining countries into a **Rest of the World** category.

Individual forecasts are then aggregated to generate the national tourism demand forecast.

This hierarchical approach achieved:

- **MAE:** 189,024
- **RMSE:** 247,011
- **MAPE:** 5.09%
- **95% Prediction Interval Coverage:** 100%

---

## 🎛 Scenario Simulation

The dashboard includes an interactive scenario simulation module that allows users to estimate how external factors may influence future tourism demand.

Users can modify:

- USD/JPY exchange rate
- Web search trend
- Olympic event indicator

The trained forecasting model remains fixed while only the selected input assumptions are adjusted, enabling users to explore different economic and event scenarios without retraining the model.

---

# 🚀 Getting Started

## Prerequisites

Install the following software before running the project.

- Python 3.10+
- Flutter SDK
- Android Studio

---

## Backend Setup

```bash
cd "Forecasting Engine"

pip install -r requirements.txt
```

---

## Train Models

```bash
python "Forecasting Engine/src/main.py"
```

---

## Launch Dashboard

```bash
streamlit run "Forecasting Engine/notebooks/dashboard.py"
```

Open:

```
http://localhost:8501
```

---

## Run Flutter Application

```bash
cd "Mobile App/japan_tourism_app"

flutter clean

flutter pub get

flutter run
```

---

# 📂 Project Structure

```text
Japan-Tourism-Demand-Forecasting
│
├── Forecasting Engine/
│   ├── data/              # Raw and processed datasets
│   ├── models/            # Trained forecasting models
│   ├── notebooks/         # Streamlit dashboard
│   ├── src/               # Data processing & model training
│   └── requirements.txt
│
├── Mobile App/
│   └── japan_tourism_app/
│       ├── assets/        # Forecast data & images
│       ├── lib/
│       │   ├── models/
│       │   ├── screens/
│       │   └── utils/
│       └── pubspec.yaml
│
├── images/                # README screenshots
└── README.md
```

---

# 🚧 Future Improvements

- Real-time data pipeline
- Cloud deployment
- Deep learning forecasting models (LSTM / Transformer)
- Prefecture-level forecasting
- Enhanced recommendation engine
- Automated model retraining

---

# 📄 Notes

This project was developed as a Final Year Project for academic purposes.

Feel free to explore the source code for learning and reference purposes.