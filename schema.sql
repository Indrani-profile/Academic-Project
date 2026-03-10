-- ============================================================
-- schema.sql
-- NYC Music & Entertainment Analytics — Data Warehouse Schema
-- Compatible with: PostgreSQL / Amazon Redshift
-- ============================================================

-- ── Dimension: Boroughs ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_borough (
    borough_id      SMALLINT        PRIMARY KEY,
    borough_name    VARCHAR(50)     NOT NULL UNIQUE,
    region          VARCHAR(20),                        -- e.g. 'Inner', 'Outer'
    population_est  INTEGER,
    area_sq_miles   NUMERIC(6,2)
);

INSERT INTO dim_borough VALUES
(1, 'Manhattan',    'Inner', 1628706, 22.83),
(2, 'Brooklyn',     'Inner', 2576771, 69.40),
(3, 'Queens',       'Outer', 2252196, 108.53),
(4, 'Bronx',        'Inner', 1379946, 42.10),
(5, 'Staten Island','Outer', 476143,  57.50);


-- ── Dimension: Genre ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_genre (
    genre_id    SMALLINT        PRIMARY KEY,
    genre_name  VARCHAR(50)     NOT NULL UNIQUE,
    category    VARCHAR(30)     -- e.g. 'Music', 'Visual', 'Performing'
);

INSERT INTO dim_genre VALUES
(1,  'Music',       'Performing'),
(2,  'Dance',       'Performing'),
(3,  'Film/Video',  'Media'),
(4,  'Theater',     'Performing'),
(5,  'Multi-Arts',  'Mixed'),
(6,  'Visual Arts', 'Visual'),
(7,  'Cultural',    'Mixed'),
(8,  'Performance', 'Performing');


-- ── Dimension: Platform ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_platform (
    platform_id     SMALLINT        PRIMARY KEY,
    platform_name   VARCHAR(60)     NOT NULL UNIQUE,
    platform_type   VARCHAR(30),    -- 'CTV', 'Mobile', 'Desktop', 'Streaming'
    is_active       BOOLEAN         DEFAULT TRUE
);

INSERT INTO dim_platform VALUES
(1, 'YouTube',              'Desktop/Mobile', TRUE),
(2, 'Roku',                 'CTV',            TRUE),
(3, 'Samsung TV Plus',      'CTV',            TRUE),
(4, 'Amazon Prime Video',   'CTV',            TRUE),
(5, 'Hulu + Live TV',       'CTV',            TRUE),
(6, 'Pluto TV',             'Streaming',      TRUE),
(7, 'Mobile App',           'Mobile',         TRUE),
(8, 'Desktop Web',          'Desktop',        TRUE);


-- ── Dimension: Date ───────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_date (
    date_id     INTEGER         PRIMARY KEY,  -- YYYYMMDD
    year        SMALLINT        NOT NULL,
    month       SMALLINT        NOT NULL,
    quarter     SMALLINT        NOT NULL,
    season      VARCHAR(10)     NOT NULL,
    month_name  VARCHAR(15)     NOT NULL
);


-- ── Fact: Content Engagement ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fact_content_engagement (
    engagement_id       BIGINT          GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    content_id          VARCHAR(20)     NOT NULL,
    borough_id          SMALLINT        REFERENCES dim_borough(borough_id),
    genre_id            SMALLINT        REFERENCES dim_genre(genre_id),
    platform_id         SMALLINT        REFERENCES dim_platform(platform_id),
    date_id             INTEGER         REFERENCES dim_date(date_id),

    -- Viewership metrics
    views               INTEGER         NOT NULL DEFAULT 0,
    views_capped        INTEGER,
    watch_time_hrs      NUMERIC(10,2),
    completion_rate     NUMERIC(5,4),

    -- Engagement metrics
    likes               INTEGER         DEFAULT 0,
    shares              INTEGER         DEFAULT 0,
    engagement_rate     NUMERIC(7,4),
    engagement_score    NUMERIC(7,4),

    -- Revenue metrics
    ad_revenue_usd      NUMERIC(12,2),
    cpm                 NUMERIC(8,2),
    revenue_per_view    NUMERIC(10,6),
    revenue_tier        VARCHAR(10),    -- 'Low', 'Medium', 'High'

    -- Metadata
    org_count           INTEGER         DEFAULT 0,
    created_at          TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
)
DISTKEY(borough_id)
SORTKEY(date_id, genre_id);


-- ── Fact: Cultural Organizations (snapshot) ───────────────────────────────────
CREATE TABLE IF NOT EXISTS fact_cultural_orgs (
    org_id          BIGINT          GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    org_name        VARCHAR(200),
    borough_id      SMALLINT        REFERENCES dim_borough(borough_id),
    genre_id        SMALLINT        REFERENCES dim_genre(genre_id),
    zipcode         VARCHAR(10),
    latitude        NUMERIC(9,6),
    longitude       NUMERIC(9,6),
    snapshot_date   DATE            DEFAULT CURRENT_DATE
);
