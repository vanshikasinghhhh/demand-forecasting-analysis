-- ==========================================================
-- 1. DATA OVERVIEW: Date Range, Total Sales & Store Count
-- ==========================================================
SELECT 
    MIN(date) AS start_date,
    MAX(date) AS end_date,
    COUNT(DISTINCT store_nbr) AS total_stores,
    COUNT(DISTINCT family) AS product_families,
    ROUND(SUM(sales), 2) AS total_units_sold
FROM sales;

-- ==========================================================
-- 2. TOP 10 REVENUE-DRIVING PRODUCT FAMILIES
-- Business Question: Which categories require the tightest inventory control?
-- ==========================================================
SELECT 
    family,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(AVG(sales), 2) AS avg_daily_sales_per_store,
    ROUND(SUM(sales) * 100.0 / (SELECT SUM(sales) FROM sales), 2) AS pct_of_total_sales
FROM sales
GROUP BY family
ORDER BY total_sales DESC
LIMIT 10;

-- ==========================================================
-- 3. STORE PERFORMANCE BY STORE TYPE & CITY (JOIN)
-- ==========================================================
SELECT 
    st.type AS store_type,
    st.city,
    COUNT(DISTINCT st.store_nbr) AS num_stores,
    ROUND(SUM(s.sales), 2) AS total_sales,
    ROUND(SUM(s.sales) / COUNT(DISTINCT st.store_nbr), 2) AS sales_per_store
FROM sales s
JOIN stores st ON s.store_nbr = st.store_nbr
GROUP BY st.type, st.city
ORDER BY total_sales DESC
LIMIT 15;

-- ==========================================================
-- 4. PROMOTION LIFT ANALYSIS
-- Business Question: How much do promotions increase average unit sales?
-- ==========================================================
SELECT 
    CASE WHEN onpromotion > 0 THEN 'Promoted' ELSE 'Regular' END AS promo_status,
    COUNT(*) AS record_count,
    ROUND(AVG(sales), 2) AS avg_sales
FROM sales
GROUP BY promo_status;

-- ==========================================================
-- 5. PAYDAY EFFECT (15th and Last Day of the Month in Ecuador)
-- Business Question: Do paydays cause predictable demand spikes?
-- ==========================================================
SELECT 
    CASE 
        WHEN STRFTIME('%d', date) = '15' THEN 'Mid-Month Payday (15th)'
        WHEN date = DATE(date, 'start of month', '+1 month', '-1 day') THEN 'End-Month Payday'
        ELSE 'Regular Day'
    END AS day_type,
    ROUND(AVG(sales), 2) AS avg_sales
FROM sales
GROUP BY day_type
ORDER BY avg_sales DESC;

-- ==========================================================
-- 6. CREATE AN ANALYTICAL VIEW FOR PYTHON EDA
-- Aggregates 3M rows into daily company-wide & store-type metrics
-- ==========================================================
DROP VIEW IF EXISTS vw_daily_demand;

CREATE VIEW vw_daily_demand AS
SELECT 
    s.date,
    SUM(s.sales) AS total_sales,
    SUM(s.onpromotion) AS total_items_on_promo,
    o.dcoilwtico AS oil_price,
    MAX(CASE WHEN h.type = 'Holiday' AND h.transferred = 0 THEN 1 ELSE 0 END) AS is_holiday
FROM sales s
LEFT JOIN oil o ON s.date = o.date
LEFT JOIN holidays h ON s.date = h.date
GROUP BY s.date;