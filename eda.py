# %% [markdown]
# # Demand Forecasting: Data Cleaning, EDA & Visualization
# Connecting to SQLite, cleaning macroeconomic data, and uncovering demand drivers.

# %% 1. Imports & Data Extraction from SQL
import sqlite3
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.tsa.seasonal import seasonal_decompose

os.makedirs("outputs", exist_ok=True)
sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams["figure.figsize"] = (14, 6)

conn = sqlite3.connect("favorita.db")

# Pull the aggregated daily view created in SQL (or run the query directly)
query_daily = """
SELECT 
    s.date,
    SUM(s.sales) AS total_sales,
    SUM(s.onpromotion) AS total_onpromotion,
    o.dcoilwtico AS oil_price,
    MAX(CASE WHEN h.type = 'Holiday' AND h.transferred = 0 THEN 1 ELSE 0 END) AS is_holiday
FROM sales s
LEFT JOIN oil o ON s.date = o.date
LEFT JOIN holidays h ON s.date = h.date
GROUP BY s.date
ORDER BY s.date;
"""
df_daily = pd.read_sql_query(query_daily, conn)

# Also pull top 5 product families over time for category-level EDA
query_families = """
SELECT 
    STRFTIME('%Y-%m', date) AS year_month,
    family,
    SUM(sales) AS monthly_sales
FROM sales
WHERE family IN ('GROCERY I', 'BEVERAGES', 'PRODUCE', 'CLEANING', 'DAIRY')
GROUP BY year_month, family
ORDER BY year_month;
"""
df_families = pd.read_sql_query(query_families, conn)
conn.close()

print(df_daily.info())
df_daily.head()

# %% 2. Data Cleaning & Feature Engineering
# Convert date strings to datetime
df_daily["date"] = pd.to_datetime(df_daily["date"])
df_daily = df_daily.set_index("date").asfreq("D")

# Check missing values
print("Missing values BEFORE cleaning:\n", df_daily.isna().sum())

# 1) Oil prices are missing on weekends/holidays -> Use linear interpolation + backfill
df_daily["oil_price"] = df_daily["oil_price"].interpolate(method="linear").bfill()

# 2) Notice Christmas Day (Dec 25) stores are closed -> check 0 or NaN sales
# Fill missing calendar days (like Dec 25 if missing from train.csv) with 0
df_daily["total_sales"] = df_daily["total_sales"].fillna(0)
df_daily["total_onpromotion"] = df_daily["total_onpromotion"].fillna(0)
df_daily["is_holiday"] = df_daily["is_holiday"].fillna(0)

# 3) Engineer Calendar Features for Demand Analysis
df_daily["year"] = df_daily.index.year
df_daily["month"] = df_daily.index.month
df_daily["day_of_week"] = df_daily.index.day_name()
df_daily["is_weekend"] = df_daily.index.dayofweek >= 5
df_daily["rolling_30d_sales"] = df_daily["total_sales"].rolling(window=30).mean()

print("\nMissing values AFTER cleaning:\n", df_daily.isna().sum())

# Save cleaned dataset
df_daily.to_csv("outputs/cleaned_daily_demand.csv")

# %% 3. Visualization 1: Overall Sales Trend + 30-Day Moving Average
fig, ax = plt.subplots(figsize=(15, 6))
ax.plot(df_daily.index, df_daily["total_sales"], alpha=0.4, color="steelblue", label="Daily Sales")
ax.plot(df_daily.index, df_daily["rolling_30d_sales"], color="darkred", linewidth=2, label="30-Day Moving Avg")

ax.set_title("Daily Total Store Sales & Trend (2013 - 2017)", fontsize=15, fontweight="bold")
ax.set_xlabel("Date")
ax.set_ylabel("Total Units Sold")
ax.legend()
plt.tight_layout()
plt.savefig("outputs/01_overall_sales_trend.png", dpi=300)
plt.show()

# %% 4. Visualization 2: Weekly & Monthly Seasonality (Boxplots)
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
sns.boxplot(
    data=df_daily[df_daily["total_sales"] > 0],  # exclude closed days
    x="day_of_week", y="total_sales", order=day_order, ax=axes[0]
)
axes[0].set_title("Sales Distribution by Day of Week", fontsize=13, fontweight="bold")
axes[0].tick_params(axis="x", rotation=45)

sns.boxplot(
    data=df_daily[df_daily["total_sales"] > 0],
    x="month", y="total_sales", ax=axes[1]
)
axes[1].set_title("Sales Distribution by Month (Seasonality)", fontsize=13, fontweight="bold")

plt.tight_layout()
plt.savefig("outputs/02_seasonality_patterns.png", dpi=300)
plt.show()

# %% 5. Visualization 3: Top 5 Product Families Over Time
df_families["year_month"] = pd.to_datetime(df_families["year_month"])

plt.figure(figsize=(15, 6))
sns.lineplot(data=df_families, x="year_month", y="monthly_sales", hue="family", linewidth=2)
plt.title("Monthly Demand Trend: Top 5 Product Families", fontsize=15, fontweight="bold")
plt.xlabel("Month")
plt.ylabel("Monthly Units Sold")
plt.legend(title="Product Family")
plt.tight_layout()
plt.savefig("outputs/03_top_families_trend.png", dpi=300)
plt.show()

# %% 6. Visualization 4: Promotions & Oil Price Correlation
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Promotions vs Sales
sns.regplot(
    data=df_daily[df_daily["total_sales"] > 0],
    x="total_onpromotion", y="total_sales",
    scatter_kws={"alpha": 0.3, "color": "teal"},
    line_kws={"color": "red"}, ax=axes[0]
)
axes[0].set_title("Impact of Promotions on Total Daily Sales", fontsize=13, fontweight="bold")
axes[0].set_xlabel("Total Items on Promotion")
axes[0].set_ylabel("Total Sales")

# Oil Price vs Sales (Ecuador's economy is heavily oil-dependent)
sns.scatterplot(
    data=df_daily[df_daily["total_sales"] > 0],
    x="oil_price", y="total_sales", hue="year", palette="coolwarm", alpha=0.6, ax=axes[1]
)
axes[1].set_title("Oil Price vs. Store Sales (Colored by Year)", fontsize=13, fontweight="bold")
axes[1].set_xlabel("WTI Oil Price (USD)")
axes[1].set_ylabel("Total Sales")

plt.tight_layout()
plt.savefig("outputs/04_promo_and_oil_impact.png", dpi=300)
plt.show()

# %% 7. Visualization 5: Time-Series Decomposition (Trend, Seasonality, Residuals)
# Useful for Demand Forecasting Readiness
decomp = seasonal_decompose(df_daily["total_sales"], model="additive", period=365)
fig = decomp.plot()
fig.set_size_inches(14, 10)
plt.suptitle("Time-Series Decomposition of Daily Demand (Annual Period)", fontsize=15, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig("outputs/05_time_series_decomposition.png", dpi=300)
plt.show()

# %% 8. Visualization 6: Simple Baseline Demand Forecast (Moving Average vs Actuals - Last 90 Days)
test_period = df_daily.tail(90).copy()
# 7-day rolling forecast (predicting today using past 7 days' average)
test_period["forecast_7d_ma"] = df_daily["total_sales"].shift(1).rolling(7).mean().tail(90)

# Calculate MAPE (Mean Absolute Percentage Error) excluding 0-sales days
valid = test_period[test_period["total_sales"] > 0]
mape = np.mean(np.abs((valid["total_sales"] - valid["forecast_7d_ma"]) / valid["total_sales"])) * 100
print(f"7-Day Moving Average Baseline MAPE: {mape:.2f}%")

plt.figure(figsize=(14, 5))
plt.plot(test_period.index, test_period["total_sales"], label="Actual Demand", marker="o", markersize=4)
plt.plot(test_period.index, test_period["forecast_7d_ma"], label=f"7-Day MA Forecast (MAPE: {mape:.1f}%)", linestyle="--", color="orange", linewidth=2)
plt.title("Baseline Demand Forecast vs. Actuals (Last 90 Days)", fontsize=14, fontweight="bold")
plt.legend()
plt.tight_layout()
plt.savefig("outputs/06_baseline_forecast.png", dpi=300)
plt.show()