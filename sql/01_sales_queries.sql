-- ============================================================
-- Blinkit SQL Analysis — 01: Sales & Revenue Queries
-- Skills: GROUP BY, JOINs, Window Functions, CTEs, DATE functions
-- ============================================================

-- ── Q1: Total Revenue, Orders, and Avg Order Value ────────────
SELECT
    COUNT(DISTINCT order_id)        AS total_orders,
    ROUND(SUM(order_total), 2)      AS total_revenue,
    ROUND(AVG(order_total), 2)      AS avg_order_value,
    ROUND(MIN(order_total), 2)      AS min_order,
    ROUND(MAX(order_total), 2)      AS max_order,
    ROUND(STDDEV(order_total), 2)   AS stddev_order
FROM orders;

-- ── Q2: Monthly Revenue & Growth ─────────────────────────────
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)  AS month,
        COUNT(*)                          AS order_count,
        ROUND(SUM(order_total), 2)        AS revenue
    FROM orders
    GROUP BY 1
    ORDER BY 1
)
SELECT
    TO_CHAR(month, 'YYYY-MM')                                              AS month,
    order_count,
    revenue,
    LAG(revenue) OVER (ORDER BY month)                                      AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 2
    )                                                                       AS mom_growth_pct
FROM monthly_revenue;

-- ── Q3: Revenue by Product Category ──────────────────────────
SELECT
    p.category,
    COUNT(DISTINCT oi.order_id)               AS total_orders,
    SUM(oi.quantity)                           AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
    ROUND(AVG(oi.unit_price), 2)               AS avg_unit_price,
    ROUND(
        SUM(oi.quantity * oi.unit_price) * 100.0
        / SUM(SUM(oi.quantity * oi.unit_price)) OVER (), 2
    )                                          AS revenue_share_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

-- ── Q4: Top 10 Best-Selling Products ─────────────────────────
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    SUM(oi.quantity)                           AS total_units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
    ROUND(AVG(oi.unit_price), 2)               AS avg_selling_price,
    RANK() OVER (ORDER BY SUM(oi.quantity * oi.unit_price) DESC) AS revenue_rank
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category, p.brand
ORDER BY total_revenue DESC
LIMIT 10;

-- ── Q5: Revenue by Payment Method ────────────────────────────
SELECT
    payment_method,
    COUNT(*)                       AS total_orders,
    ROUND(SUM(order_total), 2)     AS total_revenue,
    ROUND(AVG(order_total), 2)     AS avg_order_value,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    )                              AS order_share_pct
FROM orders
GROUP BY payment_method
ORDER BY total_revenue DESC;

-- ── Q6: Peak Sales Hours ──────────────────────────────────────
SELECT
    EXTRACT(HOUR FROM order_date)  AS hour_of_day,
    COUNT(*)                        AS total_orders,
    ROUND(SUM(order_total), 2)      AS total_revenue,
    ROUND(AVG(order_total), 2)      AS avg_order_value
FROM orders
GROUP BY 1
ORDER BY total_orders DESC;

-- ── Q7: Revenue by Day of Week ────────────────────────────────
SELECT
    TO_CHAR(order_date, 'Day')     AS day_of_week,
    EXTRACT(DOW FROM order_date)   AS dow_num,
    COUNT(*)                        AS total_orders,
    ROUND(SUM(order_total), 2)      AS total_revenue,
    ROUND(AVG(order_total), 2)      AS avg_order
FROM orders
GROUP BY 1, 2
ORDER BY dow_num;

-- ── Q8: Store Performance ─────────────────────────────────────
SELECT
    store_id,
    COUNT(*)                       AS total_orders,
    ROUND(SUM(order_total), 2)     AS total_revenue,
    ROUND(AVG(order_total), 2)     AS avg_order,
    RANK() OVER (ORDER BY SUM(order_total) DESC) AS revenue_rank
FROM orders
GROUP BY store_id
ORDER BY total_revenue DESC
LIMIT 10;

-- ── Q9: Cumulative Revenue (Running Total) ────────────────────
SELECT
    DATE_TRUNC('month', order_date)       AS month,
    ROUND(SUM(order_total), 2)            AS monthly_revenue,
    ROUND(SUM(SUM(order_total)) OVER (
        ORDER BY DATE_TRUNC('month', order_date)
    ), 2)                                  AS cumulative_revenue
FROM orders
GROUP BY 1
ORDER BY 1;

-- ── Q10: Margin Analysis by Category ─────────────────────────
SELECT
    p.category,
    ROUND(AVG(p.margin_percentage), 2)        AS avg_margin_pct,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
    ROUND(
        SUM(oi.quantity * oi.unit_price * p.margin_percentage / 100), 2
    )                                          AS estimated_gross_profit
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY estimated_gross_profit DESC;
