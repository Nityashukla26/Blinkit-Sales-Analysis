-- ============================================================
-- Blinkit SQL Analysis — 03: Delivery Performance Queries
-- Skills: CASE, aggregations, Window Functions, date functions
-- ============================================================

-- ── Q1: Overall delivery KPIs ─────────────────────────────────
SELECT
    COUNT(*)                                              AS total_deliveries,
    -- On-time count and percentage
    SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time_count,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                     AS on_time_pct,
    ROUND(AVG(delivery_time_minutes), 2)                  AS avg_delay_minutes,
    ROUND(AVG(distance_km), 2)                            AS avg_distance_km,
    MAX(delivery_time_minutes)                            AS max_delay_minutes
FROM delivery_performance;

-- ── Q2: On-time rate by month ─────────────────────────────────
SELECT
    DATE_TRUNC('month', promised_time)                 AS month,
    COUNT(*)                                            AS total_deliveries,
    SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                   AS on_time_pct
FROM delivery_performance
GROUP BY 1
ORDER BY 1;

-- ── Q3: Top delay reasons ─────────────────────────────────────
SELECT
    COALESCE(reasons_if_delayed, 'No Reason Given')  AS delay_reason,
    COUNT(*)                                           AS occurrence_count,
    ROUND(
        COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (), 2
    )                                                  AS share_pct
FROM delivery_performance
WHERE delivery_status = 'Delayed'
GROUP BY 1
ORDER BY occurrence_count DESC;

-- ── Q4: Delivery partner performance ─────────────────────────
SELECT
    delivery_partner_id,
    COUNT(*)                                              AS total_deliveries,
    SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time_count,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                     AS on_time_pct,
    ROUND(AVG(delivery_time_minutes), 2)                  AS avg_delay_minutes,
    ROUND(AVG(distance_km), 2)                            AS avg_distance_km,
    -- Rank by on-time % (among partners with ≥ 10 deliveries)
    RANK() OVER (ORDER BY
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) DESC
    )                                                     AS performance_rank
FROM delivery_performance
GROUP BY delivery_partner_id
HAVING COUNT(*) >= 10
ORDER BY on_time_pct DESC
LIMIT 20;

-- ── Q5: Delivery time by distance bucket ─────────────────────
SELECT
    CASE
        WHEN distance_km < 1   THEN '< 1 km'
        WHEN distance_km < 2   THEN '1–2 km'
        WHEN distance_km < 3   THEN '2–3 km'
        WHEN distance_km < 5   THEN '3–5 km'
        ELSE '5+ km'
    END                                       AS distance_bucket,
    COUNT(*)                                   AS deliveries,
    ROUND(AVG(delivery_time_minutes), 2)       AS avg_delay_minutes,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                          AS on_time_pct
FROM delivery_performance
GROUP BY 1
ORDER BY MIN(distance_km);

-- ── Q6: Hourly on-time delivery rate ─────────────────────────
SELECT
    EXTRACT(HOUR FROM promised_time)       AS hour_of_day,
    COUNT(*)                                AS total_deliveries,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                       AS on_time_pct,
    ROUND(AVG(delivery_time_minutes), 2)    AS avg_delay
FROM delivery_performance
GROUP BY 1
ORDER BY 1;

-- ── Q7: Orders with delivery details joined ───────────────────
SELECT
    o.order_id,
    o.order_date,
    o.order_total,
    o.payment_method,
    dp.delivery_partner_id,
    dp.distance_km,
    dp.delivery_time_minutes  AS delay_minutes,
    dp.delivery_status,
    dp.reasons_if_delayed
FROM orders o
JOIN delivery_performance dp ON o.order_id = dp.order_id
WHERE dp.delivery_status = 'Delayed'
ORDER BY dp.delivery_time_minutes DESC
LIMIT 20;
