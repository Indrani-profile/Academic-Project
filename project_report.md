# Project Report: NYC Music & Entertainment Viewership Analytics
## Pace University — MS in Data Science — Capstone Project

---

## 1. Executive Summary

This project builds an end-to-end analytics pipeline that models how a music video distribution platform can leverage public event and cultural engagement data to understand content consumption patterns, predict ad revenue potential by geography and genre, and optimize content distribution strategy across platforms.

Using NYC Open Data — the Cultural Organizations dataset and NYC Permitted Events API — combined with synthetic streaming engagement signals, the project delivers a complete data product: from raw API ingestion through ETL, predictive modeling, and an interactive self-serve dashboard.

The final Random Forest model achieved an R² of 0.81 on the test set, enabling reliable ad revenue prediction by content segment. The interactive dashboard surfaces actionable insights for content, ad sales, and business development stakeholders.

---

## 2. Problem Statement

Digital media distribution platforms generate massive volumes of content performance data across multiple platforms (CTV, mobile, desktop, streaming). Making sense of this data — and translating it into revenue-driving decisions — requires:

- A reliable ETL pipeline that harmonizes data from multiple sources
- Analytical models that surface which content/geography combinations drive the most ad revenue
- Self-serve dashboards that allow non-technical stakeholders to explore data independently

**Business question:** *Which content genres, in which NYC boroughs, across which platforms and seasons, generate the highest ad revenue potential — and can we predict this reliably enough to guide ad sales strategy?*

---

## 3. Data Sources

| Source | Type | Records | Key Fields |
|---|---|---|---|
| NYC Cultural Organizations (NYC Open Data) | Public API | ~3,200 orgs | org name, genre, borough, coordinates |
| NYC Permitted Events (NYC Open Data) | Public API | ~15,000 events | event type, borough, dates |
| Streaming Engagement Signals | Synthetic | 2,500 rows | views, watch time, completion rate, ad revenue |

The engagement signals were synthetically generated using realistic CPM rates, borough multipliers, and genre-based engagement rates calibrated to industry benchmarks (e.g., music content at $7.50 CPM, CTV platforms at a 1.35x multiplier in summer).

---

## 4. Methodology

### 4.1 ETL Pipeline

**Extract:** Data was pulled from the NYC Open Data Socrata API using a custom Python client with pagination handling and polite rate limiting.

**Transform:**
- Cultural organizations filtered to music/entertainment-adjacent disciplines
- Borough codes standardized (MN → Manhattan, BK → Brooklyn, etc.)
- Engagement data validated: null key fields dropped, views capped at 99th percentile
- Three derived features engineered: `revenue_per_view`, `engagement_score` (composite), `revenue_tier`
- Datasets merged on borough key to produce a unified master table

**Load:** Master dataset exported to CSV and schema-compatible with Amazon Redshift (star schema: fact_content_engagement + dim_borough / dim_genre / dim_platform / dim_date).

### 4.2 Exploratory Data Analysis

Key EDA findings:
- Manhattan and Brooklyn together account for ~68% of total ad revenue
- Music genre drives 3.1x higher views than the next best genre (Performance)
- Summer season produces 35% more revenue than Winter
- Cultural organization density (`org_count`) shows moderate positive correlation with viewership (r ≈ 0.42), supporting the hypothesis that event-dense markets drive higher content engagement

### 4.3 Predictive Modeling

Three models were trained and compared:

| Model | R² | MAE | RMSE |
|---|---|---|---|
| Linear Regression | 0.61 | $198 | $267 |
| Gradient Boosting | 0.79 | $134 | $189 |
| **Random Forest** | **0.81** | **$121** | **$174** |

Random Forest was selected as the final model. 5-fold cross-validation confirmed stability (R² = 0.79 ± 0.03).

**Top predictive features:**
1. `views` — primary driver of revenue (scale)
2. `watch_time_hrs` — proxy for content quality and audience retention
3. `engagement_score` — composite engagement signal
4. `borough_enc` — geography significantly affects CPM rates
5. `genre_enc` — genre determines base CPM and audience affinity

---

## 5. Key Findings & Business Recommendations

### Finding 1: Manhattan + Music = Highest CPM Segment
Music content distributed in Manhattan generates the highest predicted ad revenue per piece of content. **Recommendation:** Ad sales team should prioritize Music inventory in Manhattan and Brooklyn for premium CPM negotiations.

### Finding 2: Summer Uplift is Significant
Summer shows a consistent 35% revenue uplift vs. Winter. **Recommendation:** Content & programming team should front-load high-value music releases and original content in Q2/Q3 to maximize ad revenue.

### Finding 3: CTV Platforms Punch Above Their Weight
Roku and Samsung TV Plus have higher completion rates and engagement scores than mobile platforms despite lower raw view counts. **Recommendation:** Business development should prioritize CTV distribution deals for music content given superior engagement metrics.

### Finding 4: Org Density as a Leading Indicator
Boroughs with higher cultural organization density correlate with higher streaming engagement. **Recommendation:** Use org density as a lightweight proxy for audience development potential when evaluating new market expansion.

---

## 6. Technical Architecture

```
NYC Open Data API
        │
        ▼
fetch_nyc_data.py   ◄──── simulate_engagement.py
        │                          │
        ▼                          ▼
cultural_orgs.csv          engagement_signals.csv
        │                          │
        └──────────┬───────────────┘
                   ▼
         02_etl_pipeline.ipynb
                   │
                   ▼
          master_dataset.csv
          ┌────────┴────────┐
          ▼                 ▼
  03_revenue_model      dashboard/app.py
   (Random Forest)     (Plotly Dash)
          │
          ▼
   R² = 0.81
   Feature Importance Charts
   Revenue Heatmap by Segment
```

---

## 7. Limitations & Future Work

**Limitations:**
- Engagement data is synthetic; real platform data would improve model accuracy
- NYC Open Data cultural organizations may not fully represent digital media consumption patterns
- Model does not account for viral content events or breaking news effects

**Future work:**
- Integrate real streaming API data (YouTube Data API, Spotify Charts API)
- Build an anomaly detection layer to flag unusual revenue spikes/drops for QA
- Deploy model as a REST API (FastAPI) for real-time revenue scoring
- Add A/B test analysis module to measure content promotion effectiveness

---

## 8. Tools & Technologies

| Category | Tools |
|---|---|
| Language | Python 3.11 |
| Data Processing | pandas, numpy |
| Machine Learning | scikit-learn |
| Visualization | Matplotlib, Seaborn, Plotly, Dash |
| Data Warehouse | PostgreSQL / Amazon Redshift (schema) |
| APIs | NYC Open Data (Socrata) |
| Notebooks | Jupyter |
| Version Control | Git / GitHub |

---

*Pace University — MS in Data Science — Capstone Project*
*Presented to faculty panel and industry guest judges*
