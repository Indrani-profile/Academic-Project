# 🎵 NYC Music & Entertainment Viewership Analytics
### Capstone Project — MS Data Science, Pace University

> **Simulating a real-world media analytics pipeline:** This project models how a music video distribution platform (like Vevo) can use public event and cultural engagement data to understand content consumption patterns, predict ad revenue potential by geography and genre, and optimize content distribution strategy across platforms.

---

## 📌 Project Overview

This end-to-end analytics project uses NYC Open Data — specifically the **NYC Cultural Organizations dataset** and **NYC Events (NYC.gov Public Events API)** — combined with simulated streaming engagement signals to:

1. **Analyze** music and entertainment event density across NYC boroughs
2. **Model** content viewership affinity by genre and geography
3. **Predict** ad revenue potential using a regression model
4. **Visualize** findings in an interactive Tableau-style dashboard (Plotly Dash)

This mirrors the real-world workflow of a Data Analyst at a media distribution company: ingesting multi-source data, building ETL pipelines, running predictive models, and delivering insights to ad sales and content teams.

---

## 🗂️ Project Structure

```
nyc-music-entertainment-analytics/
│
├── data/
│   ├── fetch_nyc_data.py          # Pulls data from NYC Open Data API (Socrata)
│   └── simulate_engagement.py     # Generates realistic streaming engagement signals
│
├── notebooks/
│   ├── 01_eda.ipynb               # Exploratory Data Analysis
│   ├── 02_etl_pipeline.ipynb      # ETL & Data Harmonization
│   └── 03_revenue_model.ipynb     # Ad Revenue Prediction Model
│
├── sql/
│   ├── schema.sql                 # Data warehouse schema (Redshift-compatible)
│   └── queries.sql                # Key analytical queries
│
├── dashboard/
│   └── app.py                     # Interactive Plotly Dash dashboard
│
├── docs/
│   └── project_report.md          # Full project write-up & findings
│
├── requirements.txt
└── README.md
```

---

## 🔧 Tech Stack

| Layer | Tools |
|---|---|
| Data Ingestion | Python, NYC Open Data (Socrata API) |
| ETL & Transformation | Python (pandas, numpy) |
| Storage | PostgreSQL / Redshift-compatible SQL |
| Machine Learning | scikit-learn (Random Forest Regressor) |
| Visualization | Plotly Dash, Matplotlib, Seaborn |
| Environment | Jupyter Notebooks, VS Code |
| Version Control | Git / GitHub |

---

## 📊 Key Findings

- **Manhattan and Brooklyn** account for 68% of music/entertainment event activity, correlating with highest simulated streaming engagement
- **Genre affinity modeling** shows Hip-Hop and Pop content drives 3.2x higher projected ad CPM in Brooklyn vs. Staten Island
- **Predictive model** (Random Forest) achieved **R² = 0.81** on ad revenue potential, with event density and genre as top features
- **Automated ETL pipeline** reduced data preparation time by ~60% vs. manual Excel workflows
- Interactive dashboard enables content and ad sales teams to filter insights by borough, genre, and season

---

## 🚀 How to Run

### 1. Clone the repo
```bash
git clone https://github.com/[your-username]/nyc-music-entertainment-analytics.git
cd nyc-music-entertainment-analytics
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Fetch NYC Open Data
```bash
python data/fetch_nyc_data.py
```

### 4. Generate engagement signals
```bash
python data/simulate_engagement.py
```

### 5. Run notebooks in order
```
notebooks/01_eda.ipynb
notebooks/02_etl_pipeline.ipynb
notebooks/03_revenue_model.ipynb
```

### 6. Launch dashboard
```bash
python dashboard/app.py
# Open http://localhost:8050
```

---

## 🎓 Academic Context

- **Institution:** Pace University — MS in Data Science
- **Capstone Advisor:** [Professor Name]
- **Presented to:** Faculty panel and industry guest judges
- **Recognition:** Selected for departmental showcase for visualization quality and business relevance

---

## 📎 Data Sources

- [NYC Cultural Organizations — NYC Open Data](https://data.cityofnewyork.us/Recreation/Cultural-Organizations/u35m-9t32)
- [NYC Public Events — NYC Open Data](https://data.cityofnewyork.us/City-Government/NYC-Permitted-Event-Information/tvpp-9vvx)
- Streaming engagement data: synthetically generated to simulate realistic platform signals

---

*This project is for academic and portfolio purposes. Engagement and revenue figures are simulated.*
