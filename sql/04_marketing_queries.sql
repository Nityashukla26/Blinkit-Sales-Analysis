-- Blinkit SQL Analysis - 04: Marketing Queries (simple)
-- Only basic SQL: GROUP BY, HAVING, ORDER BY, LIMIT

-- Q1: Overall marketing summary
SELECT
    COUNT(DISTINCT campaign_id)                       AS campaigns,
    SUM(impressions)                                  AS impressions,
    SUM(clicks)                                       AS clicks,
    SUM(conversions)                                  AS conversions,
    SUM(spend)                                        AS total_spend,
    SUM(revenue_generated)                            AS total_revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)     AS roas
FROM marketing_performance;

-- Q2: Performance by campaign
SELECT
    campaign_name                                    AS campaign,
    channel                                          AS channel,
    SUM(spend)                                       AS spend,
    SUM(revenue_generated)                           AS revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)    AS roas
FROM marketing_performance
GROUP BY campaign_name, channel
ORDER BY roas DESC;

-- Q3: Performance by channel
SELECT
    channel                                          AS channel,
    SUM(spend)                                       AS spend,
    SUM(revenue_generated)                           AS revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)    AS roas,
    ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2) AS ctr_pct
FROM marketing_performance
GROUP BY channel
ORDER BY roas DESC;

-- Q4: Performance by target audience
SELECT
    target_audience                                  AS audience,
    SUM(spend)                                       AS spend,
    SUM(revenue_generated)                           AS revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)    AS roas
FROM marketing_performance
GROUP BY target_audience
ORDER BY roas DESC;

-- Q5: Best channel x audience combination
SELECT
    channel                                          AS channel,
    target_audience                                  AS audience,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)    AS roas
FROM marketing_performance
GROUP BY channel, target_audience
ORDER BY roas DESC
LIMIT 10;

-- Q6: Campaigns below break-even (ROAS < 1)
SELECT
    campaign_name                                    AS campaign,
    channel                                          AS channel,
    SUM(spend)                                       AS spend,
    SUM(revenue_generated)                           AS revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)    AS roas
FROM marketing_performance
GROUP BY campaign_name, channel
HAVING SUM(revenue_generated) / SUM(spend) < 1
ORDER BY roas;

-- Q7: Monthly spend and revenue
SELECT
    DATE_TRUNC('month', date)                       AS month,
    SUM(spend)                                       AS spend,
    SUM(revenue_generated)                          AS revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)    AS roas
FROM marketing_performance
GROUP BY 1
ORDER BY 1;
