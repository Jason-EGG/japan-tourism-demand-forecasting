import yfinance as yf
import pandas as pd

def get_forex_data(start="2003-01-01", end="2025-12-31"):
    tickers = {
        "forex_usd_jpy": "JPY=X",
        "forex_cny_jpy": "CNYJPY=X",
        "forex_krw_jpy": "KRWJPY=X",
        "forex_twd_jpy": "TWDJPY=X",
        "forex_hkd_jpy": "HKDJPY=X"
    }

    df_list = []

    for name, ticker in tickers.items():
        print(f"Downloading {name} ({ticker})...")

        data = yf.download(ticker, start=start, end=end, progress=False)

        if data.empty:
            print(f"Missing data for {ticker}, skipping")
            continue

        # end of the day data
        if "Close" not in data.columns:
            print(f"No Close column for {ticker}, skipping")
            continue

        series = data["Close"]
        # change DF into Series
        series = series.squeeze()
        series.name = name

        df_list.append(series)

    df_fx = pd.concat(df_list, axis=1)

    df_fx = df_fx.resample("MS").mean()
    df_fx = df_fx.ffill().bfill()

    return df_fx