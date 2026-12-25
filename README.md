# Demand Forecasting & Inventory Optimization Analysis

## Business Problem
Corporación Favorita (a major grocery retailer in Ecuador) faces stockouts on high-demand items and overstock/spoilage on perishables due to demand volatility caused by paydays, holidays, promotions, and macroeconomic shifts. 

**Objective:** Analyze 3M+ historical sales records using **SQL** and **Python** to identify key demand drivers, evaluate promotional lift, and build a baseline demand forecast.

## Tech Stack
* **Database & Querying:** SQLite, SQL (Joins, Aggregations, Views, Date Functions)
* **Data Cleaning & EDA:** Python (`pandas`, `numpy`, `statsmodels`)
* **Visualization:** `matplotlib`, `seaborn`

## Project Structure
* `01_load_to_db.py` — Chunked ingestion of Kaggle CSVs into an indexed SQLite database.
* `02_sql_analysis.sql` — Business queries analyzing top product families, store performance, payday spikes, and promo lift.
* `03_eda_and_viz.py` — Data cleaning (linear interpolation for missing oil prices), seasonality analysis, time-series decomposition, and 7-day moving average baseline forecast.
* `outputs/` — Generated visualizations.

## Key Insights
1. **Weekend & Payday Spikes:** Sales peak sharply on Saturdays/Sundays and around Ecuador's bi-monthly paydays (15th and end of month).
2. **Seasonality:** Strong annual surge in December across `GROCERY I` and `BEVERAGES`.
3. **Promotions:** Promoted items show measurable lift in average daily unit sales.

## Visual Highlights
![Overall Sales Trend](outputs/01_overall_sales_trend.png)
![Seasonality Patterns](outputs/02_seasonality_patterns.png)

## How to Run Locally
1. Clone this repository.
2. Download the dataset from [Kaggle Store Sales Competition](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) and place the CSVs inside a `data/` folder.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
**Summary**
In high-volume grocery retail, inaccurate demand planning creates a costly imbalance: stockouts lead to lost revenue and dissatisfied customers, while overstocking drives operational waste and spoilage—especially for perishable goods. To solve this business problem, I built an end-to-end Demand Forecasting Analysis using the Kaggle Corporación Favorita Store Sales dataset, analyzing over 3 million historical records across 54 stores, 33 product families, holiday calendars, promotions, and macroeconomic oil prices.
To efficiently store and query the relational data in VS Code, I engineered a local SQLite database using chunked Python ingestion and indexing for fast query performance. Using SQL, I executed multi-table joins, aggregations, and analytical views to identify top revenue-generating product categories, compare regional store performance, measure promotional lift, and quantify demand surges during Ecuador’s bi-monthly paydays (the 15th and end of the month).
Next, I extracted the aggregated datasets into Python (pandas, numpy, statsmodels, matplotlib, and seaborn) for data cleaning, feature engineering, and exploratory data analysis. Data quality steps included handling calendar anomalies and applying linear interpolation to impute missing weekend WTI oil price values. I then engineered temporal features and performed annual time-series decomposition to separate long-term growth trends from recurring weekly and seasonal cycles.
The analysis uncovered three primary demand drivers: strong weekend and payday purchasing peaks, a sharp December holiday surge led by GROCERY I and BEVERAGES, and measurable sales lift from active promotions. Finally, I built a 7-day moving average baseline forecast evaluated with Mean Absolute Percentage Error (MAPE). Supported by clear stakeholder visualizations, the project concludes with actionable inventory recommendations—including scheduling Thursday/Friday perishable restocks, raising pre-payday safety stock, and shifting promotions to slower mid-week days to stabilize demand and minimize waste.
