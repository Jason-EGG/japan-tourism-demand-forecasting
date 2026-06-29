import pandas as pd
from finance_data import get_forex_data
from config import PROCESSED_PATH, RAW_PATH

print("RAW PATH:", RAW_PATH)
print("PROCESSED PATH:", PROCESSED_PATH)


df_arr = pd.read_csv(RAW_PATH / "jnto_arrivals_2003-2025.csv")

# clean month values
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

df_total = df_pivot.sum(axis=1).to_frame(name="Visitors")


events = pd.read_csv(RAW_PATH / "jnto_with_event_flags_without_arrival.csv")

event_cols = [
    "is_covid_closure",
    "is_olympics",
    "is_osaka_expo",
    "is_rugby_wc"
]

events = events[["Date"] + event_cols]

events["Date"] = pd.to_datetime(events["Date"])
events = events.set_index("Date").asfreq("MS")

# trends data
web = pd.read_csv(RAW_PATH / "WebSearch.csv")
yt = pd.read_csv(RAW_PATH / "YTSearch.csv")

web = web.rename(columns={
    web.columns[0]: "Date",
    web.columns[1]: "Web_Search_Trend"
})

web["Date"] = pd.to_datetime(web["Date"])
web = web.set_index("Date").sort_index()

yt = yt.rename(columns={
    yt.columns[0]: "Date",
    yt.columns[1]: "YT_Search_Trend"
})

yt["Date"] = pd.to_datetime(yt["Date"])
yt = yt.set_index("Date").sort_index()

web = web.resample("MS").mean()
yt = yt.resample("MS").mean()

trends = web.join(yt, how="outer")
trends = trends.reindex(df_total.index)

trends["Web_Search_Trend"] = trends["Web_Search_Trend"].ffill().fillna(0)
trends["YT_Search_Trend"] = trends["YT_Search_Trend"].ffill().fillna(0)

# Apply lag (1 month)
trends["Web_Search_Trend"] = trends["Web_Search_Trend"].shift(1)
trends["YT_Search_Trend"] = trends["YT_Search_Trend"].shift(1)

# Fill first row after shift
trends = trends.ffill().fillna(0)

# GEPU data
gepu = pd.read_excel(RAW_PATH / "Global_Policy_Uncertainty_Data.xlsx")

print("\nGEPU columns:", gepu.columns.tolist())

gepu = gepu[pd.to_numeric(gepu["Year"], errors="coerce").notna()]
gepu = gepu[pd.to_numeric(gepu["Month"], errors="coerce").notna()]

gepu["Year"] = gepu["Year"].astype(int)
gepu["Month"] = gepu["Month"].astype(int)

gepu["Date"] = pd.to_datetime(
    dict(year=gepu["Year"], month=gepu["Month"], day=1)
)

gepu = gepu.set_index("Date").asfreq("MS")
gepu = gepu[["GEPU_current"]]
gepu["GEPU_current"] = pd.to_numeric(gepu["GEPU_current"], errors="coerce")

gepu = gepu.ffill().bfill()

# finance data
df_fx = get_forex_data()

print("\nFOREX COLUMNS:")
print(df_fx.columns)
print(df_fx.head())

# Combine all data
df = df_total.copy()

df = df.join(events, how="left")
df = df.join(trends, how="left")
df = df.join(gepu, how="left")
df = df.join(df_fx, how="left")

df = df.sort_index()
df = df.ffill()

print("\nFinal dataset preview:")
print(df.head())
print(df.tail())

print("\nColumns:")
print(df.columns.tolist())

# save final dataset
output_main = PROCESSED_PATH / "final_dataset_v2.csv"
df.to_csv(output_main)

df_exog = df.drop(columns=["Visitors"])
output_exog = PROCESSED_PATH / "final_exog_only.csv"
df_exog.to_csv(output_exog)

print("\nSaved files:")
print(f"- {output_main}")
print(f"- {output_exog}")