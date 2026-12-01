-- Blinkit SQL Analysis - 01: Sales & Revenue Queries (simple)
-- Only basic SQL: GROUP BY, JOIN, ORDER BY, LIMIT

-- Q1: Total revenue, orders, and average order value
SELECT
    COUNT(*)                   AS total_orders,
    SUM(order_total)           AS total_revenue,
    ROUND(AVG(order_total), 2) AS avg_order_value
FROM orders;

-- Q2: Monthly revenue
SELECT
    DATE_TRUNC('month', order_date) AS month,
    COUNT(*)                        AS order_count,
    SUM(order_total)               AS revenue
FROM orders
GROUP BY 1
ORDER BY 1;

-- Q3: Revenue by product category
SELECT
    p.category                              AS category,
    COUNT(DISTINCT oi.order_id)             AS orders,
    SUM(oi.quantity * oi.unit_price)        AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

-- Q4: Top 10 best-selling products
SELECT
    p.product_name                       AS product_name,
    p.category                           AS category,
    SUM(oi.quantity)                      AS units_sold,
    SUM(oi.quantity * oi.unit_price)      AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;

-- Q5: Revenue by payment method
SELECT
    payment_method              AS payment_method,
    COUNT(*)                    AS total_orders,
    SUM(order_total)            AS total_revenue,
    ROUND(AVG(order_total), 2)  AS avg_order_value
FROM orders
GROUP BY payment_method
ORDER BY total_revenue DESC;

-- Q6: Orders by hour of day
SELECT
    EXTRACT(HOUR FROM order_date) AS hour_of_day,
    COUNT(*)                      AS total_orders,
    SUM(order_total)             AS total_revenue
FROM orders
GROUP BY 1
ORDER BY 1;

-- Q7: Revenue by day of week
SELECT
    EXTRACT(DOW FROM order_date) AS day_of_week,   -- 0 = Sunday
    COUNT(*)                     AS total_orders,
    SUM(order_total)             AS total_revenue
FROM orders
GROUP BY 1
ORDER BY 1;

-- Q8: Top 10 stores by revenue
SELECT
    store_id          AS store_id,
    COUNT(*)         AS total_orders,
    SUM(order_total) AS total_revenue
FROM orders
GROUP BY store_id
ORDER BY total_revenue DESC
LIMIT 10;

-- Q9: Gross profit by category
-- (line revenue x product margin)
SELECT
    p.category                                             AS category,
    SUM(oi.quantity * oi.unit_price)                        AS total_revenue,
    SUM(oi.quantity * oi.unit_price * p.margin_percentage / 100) AS gross_profit
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY gross_profit DESC;
