-- Blinkit SQL Analysis - 02: Customer Queries (simple)
-- Only basic SQL: GROUP BY, JOIN, CASE, ORDER BY, LIMIT

-- Q1: Customer overview by segment
SELECT
    customer_segment                                     AS segment,
    COUNT(*)                                             AS customers,
    ROUND(AVG(total_orders), 2)                          AS avg_orders,
    ROUND(AVG(avg_order_value), 2)                       AS avg_order_value,
    ROUND(AVG(total_orders * avg_order_value), 2)        AS avg_ltv
FROM customers
GROUP BY customer_segment
ORDER BY avg_ltv DESC;

-- Q2: Top 10 customers by lifetime value
SELECT
    customer_name                        AS name,
    customer_segment                     AS segment,
    area                                 AS area,
    total_orders * avg_order_value        AS ltv
FROM customers
ORDER BY ltv DESC
LIMIT 10;

-- Q3: New customers per month
SELECT
    DATE_TRUNC('month', registration_date) AS month,
    COUNT(*)                               AS new_customers
FROM customers
GROUP BY 1
ORDER BY 1;

-- Q4: Customers by order frequency
SELECT
    CASE
        WHEN total_orders = 1              THEN '1 order'
        WHEN total_orders BETWEEN 2 AND 5  THEN '2-5 orders'
        WHEN total_orders BETWEEN 6 AND 10 THEN '6-10 orders'
        ELSE '11+ orders'
    END          AS frequency_bucket,
    COUNT(*)    AS customers
FROM customers
GROUP BY 1
ORDER BY customers DESC;

-- Q5: Orders, spend and last order per customer (RFM inputs)
SELECT
    o.customer_id                    AS customer_id,
    c.customer_name                  AS name,
    COUNT(o.order_id)                AS frequency,
    SUM(o.order_total)               AS monetary,
    MAX(o.order_date)                AS last_order
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY o.customer_id, c.customer_name
ORDER BY monetary DESC
LIMIT 20;

-- Q6: Average rating by customer segment
SELECT
    c.customer_segment          AS segment,
    COUNT(*)                    AS feedback_count,
    ROUND(AVG(cf.rating), 2)    AS avg_rating
FROM customer_feedback cf
JOIN customers c ON cf.customer_id = c.customer_id
GROUP BY c.customer_segment
ORDER BY avg_rating DESC;

-- Q7: Feedback count by sentiment
SELECT
    sentiment       AS sentiment,
    COUNT(*)        AS feedback_count
FROM customer_feedback
GROUP BY sentiment
ORDER BY feedback_count DESC;

-- Q8: Top 15 areas by customer count
SELECT
    area           AS area,
    COUNT(*)       AS customers
FROM customers
GROUP BY area
ORDER BY customers DESC
LIMIT 15;
