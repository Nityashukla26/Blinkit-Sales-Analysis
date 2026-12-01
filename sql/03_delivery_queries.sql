-- Blinkit SQL Analysis - 03: Delivery Queries (simple)
-- Only basic SQL: GROUP BY, CASE, ORDER BY, LIMIT

-- Q1: Overall delivery numbers
SELECT
    COUNT(*)                                       AS total_deliveries,
    SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                              AS on_time_pct,
    ROUND(AVG(delivery_time_minutes), 2)           AS avg_minutes,
    ROUND(AVG(distance_km), 2)                     AS avg_distance_km
FROM delivery_performance;

-- Q2: On-time deliveries per month
SELECT
    DATE_TRUNC('month', promised_time)                          AS month,
    COUNT(*)                                                    AS deliveries,
    SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                            AS on_time_pct
FROM delivery_performance
GROUP BY 1
ORDER BY 1;

-- Q3: Top delay reasons
SELECT
    reasons_if_delayed  AS delay_reason,
    COUNT(*)            AS count
FROM delivery_performance
WHERE reasons_if_delayed IS NOT NULL
GROUP BY reasons_if_delayed
ORDER BY count DESC;

-- Q4: On-time rate by day of week
-- (each partner has only 1 delivery in this data, so we look at days instead)
SELECT
    EXTRACT(DOW FROM promised_time)                          AS day_of_week,   -- 0 = Sunday
    COUNT(*)                                                 AS deliveries,
    SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                        AS on_time_pct
FROM delivery_performance
GROUP BY 1
ORDER BY 1;

-- Q5: Delay by distance bucket
SELECT
    CASE
        WHEN distance_km < 1 THEN '< 1 km'
        WHEN distance_km < 2 THEN '1-2 km'
        WHEN distance_km < 3 THEN '2-3 km'
        WHEN distance_km < 5 THEN '3-5 km'
        ELSE '5+ km'
    END                                   AS distance_bucket,
    COUNT(*)                              AS deliveries,
    ROUND(AVG(delivery_time_minutes), 2)  AS avg_minutes
FROM delivery_performance
GROUP BY 1
ORDER BY 1;

-- Q6: On-time rate by hour of day
SELECT
    EXTRACT(HOUR FROM promised_time)                       AS hour,
    COUNT(*)                                               AS deliveries,
    ROUND(
        SUM(CASE WHEN delivery_status = 'On Time' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                     AS on_time_pct
FROM delivery_performance
GROUP BY 1
ORDER BY 1;

-- Q7: 20 most delayed orders
SELECT
    order_id                   AS order_id,
    delivery_partner_id        AS partner_id,
    distance_km                AS distance_km,
    delivery_time_minutes      AS delay_minutes,
    delivery_status            AS status,
    reasons_if_delayed         AS reason
FROM delivery_performance
ORDER BY delivery_time_minutes DESC
LIMIT 20;
