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