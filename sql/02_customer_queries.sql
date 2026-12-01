-- ============================================================
-- Blinkit SQL Analysis — 02: Customer Queries
-- Skills: CTEs, Window Functions, CASE, JOINs, aggregations
-- ============================================================

-- ── Q1: Customer overview by segment ─────────────────────────
SELECT
    customer_segment,
    COUNT(*)                        AS customer_count,
    ROUND(AVG(total_orders), 2)     AS avg_orders,
    ROUND(AVG(avg_order_value), 2)  AS avg_order_value,
    -- Estimated lifetime value = orders × avg order value
    ROUND(AVG(total_orders * avg_order_value), 2) AS avg_ltv
FROM customers
GROUP BY customer_segment
ORDER BY avg_ltv DESC;

-- ── Q2: Top 10 customers by lifetime value ────────────────────
SELECT
    customer_id,
    customer_name,
    area,
    customer_segment,
    total_orders,
    ROUND(avg_order_value, 2)                        AS avg_order_value,
    ROUND(total_orders * avg_order_value, 2)         AS estimated_ltv,
    RANK() OVER (ORDER BY total_orders * avg_order_value DESC) AS ltv_rank
FROM customers
ORDER BY estimated_ltv DESC
LIMIT 10;

-- ── Q3: New customer registrations per month ──────────────────
SELECT
    DATE_TRUNC('month', registration_date) AS reg_month,
    COUNT(*)                                AS new_customers,
    -- Running total of customers over time
    SUM(COUNT(*)) OVER (ORDER BY DATE_TRUNC('month', registration_date)) AS cumulative_customers
FROM customers
GROUP BY 1
ORDER BY 1;

-- ── Q4: Customer purchase frequency buckets ──────────────────
-- Group customers by how many orders they have placed
SELECT
    CASE
        WHEN total_orders = 1        THEN '1 order (one-time)'
        WHEN total_orders BETWEEN 2 AND 5  THEN '2–5 orders'
        WHEN total_orders BETWEEN 6 AND 10 THEN '6–10 orders'
        ELSE '11+ orders (loyal)'
    END                   AS order_frequency_bucket,
    COUNT(*)              AS customer_count,
    ROUND(AVG(avg_order_value), 2) AS avg_order_value
FROM customers
GROUP BY 1
ORDER BY customer_count DESC;

-- ── Q5: RFM scoring (Recency, Frequency, Monetary) ───────────
WITH rfm_raw AS (
    SELECT
        o.customer_id,
        -- Recency: days since last order
        CURRENT_DATE - MAX(o.order_date)::DATE            AS recency_days,
        COUNT(o.order_id)                                  AS frequency,
        ROUND(SUM(o.order_total), 2)                       AS monetary
    FROM orders o
    GROUP BY o.customer_id
),
rfm_scored AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary,
        -- Score 1-5: lower recency = better (more recent)
        NTILE(5) OVER (ORDER BY recency_days DESC)   AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC)       AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC)        AS m_score
    FROM rfm_raw
)
SELECT
    r.customer_id,
    c.customer_name,
    c.customer_segment,
    r.recency_days,
    r.frequency,
    r.monetary,
    r.r_score,
    r.f_score,
    r.m_score,
    (r.r_score + r.f_score + r.m_score) AS rfm_total,
    CASE
        WHEN (r.r_score + r.f_score + r.m_score) >= 13 THEN 'Champions'
        WHEN (r.r_score + r.f_score + r.m_score) >= 10 THEN 'Loyal Customers'
        WHEN (r.r_score + r.f_score + r.m_score) >= 7  THEN 'Potential Loyalists'
        WHEN (r.r_score + r.f_score + r.m_score) >= 5  THEN 'At Risk'
        ELSE 'Lost'
    END                                  AS rfm_segment
FROM rfm_scored r
JOIN customers c ON r.customer_id = c.customer_id
ORDER BY rfm_total DESC;

-- ── Q6: Customer feedback analysis ───────────────────────────
SELECT
    c.customer_segment,
    cf.sentiment,
    COUNT(*)                    AS feedback_count,
    ROUND(AVG(cf.rating), 2)    AS avg_rating,
    -- % of this segment's feedback that is each sentiment
    ROUND(
        COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (PARTITION BY c.customer_segment), 2
    )                           AS sentiment_share_pct
FROM customer_feedback cf
JOIN customers c ON cf.customer_id = c.customer_id
GROUP BY c.customer_segment, cf.sentiment
ORDER BY c.customer_segment, feedback_count DESC;

-- ── Q7: Average days between orders per customer ─────────────
WITH order_gaps AS (
    SELECT
        customer_id,
        order_date,
        LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev_order_date
    FROM orders
)
SELECT
    customer_id,
    COUNT(*)                                                     AS total_orders,
    ROUND(AVG(order_date - prev_order_date), 1)                  AS avg_days_between_orders
FROM order_gaps
WHERE prev_order_date IS NOT NULL
GROUP BY customer_id
ORDER BY avg_days_between_orders ASC
LIMIT 20;

-- ── Q8: Area-wise customer distribution ──────────────────────
SELECT
    area,
    COUNT(*)                        AS customer_count,
    ROUND(AVG(total_orders), 2)     AS avg_orders,
    ROUND(AVG(avg_order_value), 2)  AS avg_order_value,
    -- What % of total customers are in this area
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS area_share_pct
FROM customers
GROUP BY area
ORDER BY customer_count DESC
LIMIT 15;
