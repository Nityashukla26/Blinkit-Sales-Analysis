-- ============================================================
-- Blinkit SQL Analysis — 04: Marketing Performance Queries
-- Skills: calculated columns, GROUP BY, CASE, CTEs, RANK
-- ============================================================

-- ── Q1: Overall marketing summary ────────────────────────────
SELECT
    COUNT(DISTINCT campaign_id)             AS total_campaigns,
    SUM(impressions)                         AS total_impressions,
    SUM(clicks)                              AS total_clicks,
    SUM(conversions)                         AS total_conversions,
    ROUND(SUM(spend), 2)                     AS total_spend,
    ROUND(SUM(revenue_generated), 2)         AS total_revenue,
    -- Click-through rate
    ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2)     AS overall_ctr_pct,
    -- Conversion rate
    ROUND(SUM(conversions) * 100.0 / SUM(clicks), 2)     AS overall_conv_rate_pct,
    -- Return on ad spend
    ROUND(SUM(revenue_generated) / SUM(spend), 2)        AS overall_roas,
    -- Net profit from marketing
    ROUND(SUM(revenue_generated) - SUM(spend), 2)        AS total_profit
FROM marketing_performance;

-- ── Q2: Performance by campaign ──────────────────────────────
SELECT
    campaign_id,
    campaign_name,
    channel,
    target_audience,
    SUM(impressions)                                        AS total_impressions,
    SUM(clicks)                                             AS total_clicks,
    SUM(conversions)                                        AS total_conversions,
    ROUND(SUM(spend), 2)                                    AS total_spend,
    ROUND(SUM(revenue_generated), 2)                        AS total_revenue,
    ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2)        AS ctr_pct,
    ROUND(SUM(conversions) * 100.0 / SUM(clicks), 2)        AS conversion_rate_pct,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)           AS roas,
    ROUND(SUM(spend) / SUM(conversions), 2)                 AS cost_per_acquisition,
    RANK() OVER (ORDER BY SUM(revenue_generated) / SUM(spend) DESC) AS roas_rank
FROM marketing_performance
GROUP BY campaign_id, campaign_name, channel, target_audience
ORDER BY roas DESC;

-- ── Q3: Performance by channel ───────────────────────────────
SELECT
    channel,
    COUNT(DISTINCT campaign_id)                             AS campaign_count,
    SUM(impressions)                                        AS total_impressions,
    SUM(clicks)                                             AS total_clicks,
    ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2)        AS ctr_pct,
    ROUND(SUM(conversions) * 100.0 / SUM(clicks), 2)        AS conversion_rate_pct,
    ROUND(SUM(spend), 2)                                    AS total_spend,
    ROUND(SUM(revenue_generated), 2)                        AS total_revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)           AS roas
FROM marketing_performance
GROUP BY channel
ORDER BY roas DESC;

-- ── Q4: Performance by target audience ──────────────────────
SELECT
    target_audience,
    COUNT(DISTINCT campaign_id)                             AS campaign_count,
    ROUND(SUM(spend), 2)                                    AS total_spend,
    ROUND(SUM(revenue_generated), 2)                        AS total_revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)           AS roas,
    ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2)        AS ctr_pct,
    ROUND(SUM(conversions) * 100.0 / SUM(clicks), 2)        AS conversion_rate_pct
FROM marketing_performance
GROUP BY target_audience
ORDER BY roas DESC;

-- ── Q5: Best channel × audience combination ──────────────────
-- Which channel + audience pairing has the highest ROAS?
SELECT
    channel,
    target_audience,
    ROUND(SUM(spend), 2)                                   AS total_spend,
    ROUND(SUM(revenue_generated), 2)                       AS total_revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2)          AS roas,
    RANK() OVER (ORDER BY SUM(revenue_generated) / SUM(spend) DESC) AS combo_rank
FROM marketing_performance
GROUP BY channel, target_audience
ORDER BY roas DESC;

-- ── Q6: Campaigns below break-even (ROAS < 1) ────────────────
SELECT
    campaign_name,
    channel,
    target_audience,
    ROUND(SUM(spend), 2)                          AS total_spend,
    ROUND(SUM(revenue_generated), 2)              AS total_revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2) AS roas,
    ROUND(SUM(revenue_generated) - SUM(spend), 2) AS profit_loss
FROM marketing_performance
GROUP BY campaign_name, channel, target_audience
HAVING SUM(revenue_generated) / SUM(spend) < 1
ORDER BY roas ASC;

-- ── Q7: Monthly marketing spend vs revenue trend ─────────────
SELECT
    DATE_TRUNC('month', date)              AS month,
    ROUND(SUM(spend), 2)                    AS total_spend,
    ROUND(SUM(revenue_generated), 2)        AS total_revenue,
    ROUND(SUM(revenue_generated) / SUM(spend), 2) AS monthly_roas
FROM marketing_performance
GROUP BY 1
ORDER BY 1;
