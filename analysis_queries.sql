-- ============================================================
-- Operational Performance Dashboard — SQL Analysis Queries
-- Amazon Customer Delivery Excellence Team
-- Author: Khyathi Lakshmi Sri Ghantasala
-- Dataset: 8,000 delivery orders | Jan 2023 – Dec 2024
-- ============================================================


-- ── 1. OVERALL KPI SUMMARY ────────────────────────────────────────────────────
SELECT
    COUNT(order_id)                                                        AS total_orders,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                           AS on_time_rate_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered Late'    THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                           AS late_rate_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'Damaged'           THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                           AS damaged_rate_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'Lost'              THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                           AS lost_rate_pct,
    ROUND(AVG(customer_satisfaction), 2)                                   AS avg_csat,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)  AS return_rate_pct,
    ROUND(SUM(order_value_usd), 2)                                         AS total_revenue_usd
FROM delivery_operations;


-- ── 2. MONTHLY ON-TIME RATE TREND (with MoM change) ──────────────────────────
WITH monthly_perf AS (
    SELECT
        year,
        month,
        month_name,
        COUNT(order_id)                                                                 AS total_orders,
        ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
        ROUND(AVG(delay_days), 2)                                                       AS avg_delay_days,
        ROUND(SUM(order_value_usd), 2)                                                  AS monthly_revenue
    FROM delivery_operations
    GROUP BY year, month, month_name
)
SELECT
    year,
    month_name,
    total_orders,
    on_time_rate_pct,
    avg_delay_days,
    monthly_revenue,
    ROUND(on_time_rate_pct - LAG(on_time_rate_pct) OVER (ORDER BY year, month), 2)
        AS mom_change_pct
FROM monthly_perf
ORDER BY year, month;


-- ── 3. CARRIER PERFORMANCE SCORECARD ─────────────────────────────────────────
SELECT
    carrier,
    COUNT(order_id)                                                                     AS total_shipments,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered Late'    THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS late_rate_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'Damaged'           THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS damage_rate_pct,
    ROUND(AVG(CASE WHEN delivery_status = 'Lost'              THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS loss_rate_pct,
    ROUND(AVG(delay_days), 2)                                                           AS avg_delay_days,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct,
    ROUND(AVG(shipping_cost_usd), 2)                                                    AS avg_shipping_cost
FROM delivery_operations
GROUP BY carrier
ORDER BY on_time_rate_pct DESC;


-- ── 4. REGIONAL PERFORMANCE ANALYSIS ─────────────────────────────────────────
SELECT
    region,
    COUNT(order_id)                                                                     AS total_orders,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(delay_days), 2)                                                           AS avg_delay_days,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat,
    ROUND(SUM(order_value_usd), 2)                                                      AS total_revenue,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct
FROM delivery_operations
GROUP BY region
ORDER BY on_time_rate_pct DESC;


-- ── 5. CARRIER × REGION PERFORMANCE MATRIX ───────────────────────────────────
SELECT
    carrier,
    region,
    COUNT(order_id)                                                                     AS shipments,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(delay_days), 2)                                                           AS avg_delay
FROM delivery_operations
GROUP BY carrier, region
ORDER BY carrier, on_time_rate_pct DESC;


-- ── 6. HOLIDAY SEASON IMPACT ANALYSIS ────────────────────────────────────────
SELECT
    CASE WHEN is_holiday_season = 1 THEN 'Holiday (Nov-Dec)' ELSE 'Regular Season' END
                                                                                        AS season,
    COUNT(order_id)                                                                     AS total_orders,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(delay_days), 2)                                                           AS avg_delay_days,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct,
    ROUND(AVG(order_value_usd), 2)                                                      AS avg_order_value
FROM delivery_operations
GROUP BY is_holiday_season;


-- ── 7. SHIPPING TYPE PERFORMANCE COMPARISON ───────────────────────────────────
SELECT
    shipping_type,
    COUNT(order_id)                                                                     AS total_orders,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(delay_days), 2)                                                           AS avg_delay_days,
    ROUND(AVG(shipping_cost_usd), 2)                                                    AS avg_shipping_cost,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct
FROM delivery_operations
GROUP BY shipping_type
ORDER BY on_time_rate_pct DESC;


-- ── 8. PRODUCT CATEGORY PERFORMANCE ──────────────────────────────────────────
SELECT
    product_category,
    COUNT(order_id)                                                                     AS total_orders,
    ROUND(SUM(order_value_usd), 2)                                                      AS total_revenue,
    ROUND(AVG(order_value_usd), 2)                                                      AS avg_order_value,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat
FROM delivery_operations
GROUP BY product_category
ORDER BY total_revenue DESC;


-- ── 9. LATE DELIVERY ROOT CAUSE — DELAY DISTRIBUTION ─────────────────────────
SELECT
    CASE
        WHEN delay_days <= 0  THEN 'On-Time or Early'
        WHEN delay_days = 1   THEN '1 Day Late'
        WHEN delay_days = 2   THEN '2 Days Late'
        WHEN delay_days = 3   THEN '3 Days Late'
        WHEN delay_days <= 5  THEN '4-5 Days Late'
        ELSE '6+ Days Late'
    END                                                                                 AS delay_bucket,
    COUNT(order_id)                                                                     AS order_count,
    ROUND(COUNT(order_id) * 100.0 / SUM(COUNT(order_id)) OVER (), 2)                   AS pct_of_total,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct
FROM delivery_operations
GROUP BY delay_bucket
ORDER BY MIN(delay_days);


-- ── 10. CSAT IMPACT ANALYSIS BY STATUS ───────────────────────────────────────
SELECT
    delivery_status,
    COUNT(order_id)                                                                     AS order_count,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat,
    ROUND(MIN(customer_satisfaction), 2)                                                AS min_csat,
    ROUND(MAX(customer_satisfaction), 2)                                                AS max_csat,
    ROUND(AVG(CASE WHEN return_flag = 1 THEN 1.0 ELSE 0.0 END) * 100, 2)               AS return_rate_pct,
    ROUND(AVG(order_value_usd), 2)                                                      AS avg_order_value
FROM delivery_operations
GROUP BY delivery_status
ORDER BY avg_csat DESC;


-- ── 11. WINDOW FUNCTION: RUNNING ON-TIME RATE (Monthly Cumulative) ────────────
WITH monthly_counts AS (
    SELECT
        year,
        month,
        month_name,
        SUM(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1 ELSE 0 END) AS on_time_count,
        COUNT(order_id)                                                          AS total_count
    FROM delivery_operations
    GROUP BY year, month, month_name
)
SELECT
    year,
    month_name,
    on_time_count,
    total_count,
    ROUND(on_time_count * 100.0 / total_count, 2)                               AS monthly_on_time_pct,
    ROUND(SUM(on_time_count) OVER (ORDER BY year, month) * 100.0
          / SUM(total_count) OVER (ORDER BY year, month), 2)                    AS cumulative_on_time_pct
FROM monthly_counts
ORDER BY year, month;


-- ── 12. TOP 10 WORST PERFORMING CARRIER-REGION COMBINATIONS ──────────────────
SELECT
    carrier,
    region,
    COUNT(order_id)                                                                     AS shipments,
    ROUND(AVG(CASE WHEN delivery_status = 'Delivered On-Time' THEN 1.0 ELSE 0.0 END) * 100, 2)
                                                                                        AS on_time_rate_pct,
    ROUND(AVG(delay_days), 2)                                                           AS avg_delay,
    ROUND(AVG(customer_satisfaction), 2)                                                AS avg_csat
FROM delivery_operations
GROUP BY carrier, region
HAVING COUNT(order_id) > 50
ORDER BY on_time_rate_pct ASC
LIMIT 10;
