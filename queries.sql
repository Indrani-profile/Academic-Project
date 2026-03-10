-- ============================================================
-- queries.sql
-- NYC Music & Entertainment Analytics — Key Analytical Queries
-- These mirror the types of queries a Data Analyst at a media
-- distribution company would run for ad sales & content teams.
-- ============================================================


-- ── Q1: Total revenue and views by borough (executive summary) ────────────────
-- Purpose: Quick borough-level performance snapshot for leadership
SELECT
    b.borough_name,
    COUNT(*)                                AS content_count,
    SUM(e.views)                            AS total_views,
    ROUND(AVG(e.completion_rate) * 100, 2)  AS avg_completion_pct,
    ROUND(SUM(e.ad_revenue_usd), 2)         AS total_revenue,
    ROUND(AVG(e.cpm), 2)                    AS avg_cpm
FROM fact_content_engagement e
JOIN dim_borough b ON e.borough_id = b.borough_id
GROUP BY b.borough_name
ORDER BY total_revenue DESC;


-- ── Q2: Genre performance by season (content strategy) ───────────────────────
-- Purpose: Help content & programming team decide what to promote each season
SELECT
    g.genre_name,
    d.season,
    ROUND(AVG(e.views), 0)              AS avg_views,
    ROUND(AVG(e.engagement_score), 4)   AS avg_engagement_score,
    ROUND(SUM(e.ad_revenue_usd), 2)     AS total_revenue,
    ROUND(AVG(e.completion_rate), 3)    AS avg_completion_rate
FROM fact_content_engagement e
JOIN dim_genre   g ON e.genre_id   = g.genre_id
JOIN dim_date    d ON e.date_id    = d.date_id
GROUP BY g.genre_name, d.season
ORDER BY g.genre_name, total_revenue DESC;


-- ── Q3: Platform distribution share (partner reporting) ──────────────────────
-- Purpose: Show partners their share of viewership and revenue
SELECT
    p.platform_name,
    p.platform_type,
    COUNT(*)                                        AS content_items,
    SUM(e.views)                                    AS total_views,
    ROUND(
        100.0 * SUM(e.views) / SUM(SUM(e.views)) OVER (),
    2)                                              AS views_share_pct,
    ROUND(SUM(e.ad_revenue_usd), 2)                 AS total_revenue,
    ROUND(
        100.0 * SUM(e.ad_revenue_usd)
            / SUM(SUM(e.ad_revenue_usd)) OVER (),
    2)                                              AS revenue_share_pct
FROM fact_content_engagement e
JOIN dim_platform p ON e.platform_id = p.platform_id
GROUP BY p.platform_name, p.platform_type
ORDER BY total_revenue DESC;


-- ── Q4: YoY revenue growth by genre ──────────────────────────────────────────
-- Purpose: Track business development trends year over year
WITH yearly AS (
    SELECT
        g.genre_name,
        d.year,
        ROUND(SUM(e.ad_revenue_usd), 2) AS annual_revenue
    FROM fact_content_engagement e
    JOIN dim_genre g ON e.genre_id = g.genre_id
    JOIN dim_date  d ON e.date_id  = d.date_id
    GROUP BY g.genre_name, d.year
)
SELECT
    curr.genre_name,
    curr.year,
    curr.annual_revenue,
    prev.annual_revenue                                         AS prev_year_revenue,
    ROUND(
        100.0 * (curr.annual_revenue - prev.annual_revenue)
            / NULLIF(prev.annual_revenue, 0),
    2)                                                          AS yoy_growth_pct
FROM yearly curr
LEFT JOIN yearly prev
    ON curr.genre_name = prev.genre_name
    AND curr.year      = prev.year + 1
ORDER BY curr.genre_name, curr.year;


-- ── Q5: High-value content segments (ad sales targeting) ─────────────────────
-- Purpose: Identify top-performing borough × genre combinations for ad sales
SELECT
    b.borough_name,
    g.genre_name,
    COUNT(*)                                AS content_items,
    ROUND(AVG(e.views), 0)                  AS avg_views,
    ROUND(AVG(e.cpm), 2)                    AS avg_cpm,
    ROUND(SUM(e.ad_revenue_usd), 2)         AS total_revenue,
    ROUND(AVG(e.engagement_score), 4)       AS avg_engagement_score,
    SUM(CASE WHEN e.revenue_tier = 'High' THEN 1 ELSE 0 END)   AS high_tier_count
FROM fact_content_engagement e
JOIN dim_borough b ON e.borough_id = b.borough_id
JOIN dim_genre   g ON e.genre_id   = g.genre_id
GROUP BY b.borough_name, g.genre_name
HAVING COUNT(*) >= 10
ORDER BY total_revenue DESC
LIMIT 20;


-- ── Q6: Automated QA check — data completeness ───────────────────────────────
-- Purpose: Part of recurring QA protocol to catch data issues early
SELECT
    'fact_content_engagement'                               AS table_name,
    COUNT(*)                                                AS total_rows,
    SUM(CASE WHEN views IS NULL THEN 1 ELSE 0 END)          AS null_views,
    SUM(CASE WHEN ad_revenue_usd IS NULL THEN 1 ELSE 0 END) AS null_revenue,
    SUM(CASE WHEN views < 0 THEN 1 ELSE 0 END)              AS negative_views,
    SUM(CASE WHEN ad_revenue_usd < 0 THEN 1 ELSE 0 END)     AS negative_revenue,
    SUM(CASE WHEN completion_rate > 1
              OR completion_rate < 0 THEN 1 ELSE 0 END)     AS oob_completion_rate,
    MIN(views)                                              AS min_views,
    MAX(views)                                              AS max_views,
    ROUND(AVG(ad_revenue_usd), 2)                           AS avg_revenue
FROM fact_content_engagement;


-- ── Q7: Rolling 3-month revenue trend ────────────────────────────────────────
-- Purpose: Recurring report for business development team
SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(SUM(e.ad_revenue_usd), 2)     AS monthly_revenue,
    ROUND(AVG(SUM(e.ad_revenue_usd)) OVER (
        ORDER BY d.year, d.month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2)                               AS rolling_3mo_avg_revenue
FROM fact_content_engagement e
JOIN dim_date d ON e.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;
