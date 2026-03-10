"""
simulate_engagement.py
-----------------------
Generates realistic synthetic streaming engagement signals
to simulate how a music video platform (e.g. Vevo) would see
viewership and ad revenue data by borough, genre, and season.

This mirrors real-world scenarios where internal platform data
is combined with external public datasets for deeper analysis.

Output:
  - data/engagement_signals.csv
  - data/master_dataset.csv  (merged with cultural_orgs + events)
"""

import pandas as pd
import numpy as np
import os

SEED = 42
np.random.seed(SEED)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Genre & Borough Configuration ─────────────────────────────────────────────
# CPM = Cost Per Mille (ad revenue per 1000 views) — varies by genre/borough
GENRE_CONFIG = {
    "Music":         {"base_views": 85000, "cpm": 7.50, "engagement_rate": 0.072},
    "Dance":         {"base_views": 42000, "cpm": 5.20, "engagement_rate": 0.065},
    "Film/Video":    {"base_views": 63000, "cpm": 6.80, "engagement_rate": 0.058},
    "Theater":       {"base_views": 38000, "cpm": 4.90, "engagement_rate": 0.061},
    "Multi-Arts":    {"base_views": 55000, "cpm": 5.80, "engagement_rate": 0.068},
    "Visual Arts":   {"base_views": 29000, "cpm": 4.20, "engagement_rate": 0.049},
    "Cultural":      {"base_views": 47000, "cpm": 5.10, "engagement_rate": 0.055},
    "Performance":   {"base_views": 71000, "cpm": 6.40, "engagement_rate": 0.070},
}

BOROUGH_MULTIPLIERS = {
    "Manhattan":   1.45,
    "Brooklyn":    1.30,
    "Queens":      1.10,
    "Bronx":       0.95,
    "Staten Island": 0.75,
}

SEASON_MULTIPLIERS = {
    "Summer": 1.35,
    "Spring": 1.20,
    "Fall":   1.10,
    "Winter": 0.85,
}

GENRES      = list(GENRE_CONFIG.keys())
BOROUGHS    = list(BOROUGH_MULTIPLIERS.keys())
SEASONS     = list(SEASON_MULTIPLIERS.keys())
PLATFORMS   = ["YouTube", "Roku", "Samsung TV Plus", "Amazon Prime Video",
               "Hulu + Live TV", "Pluto TV", "Mobile App", "Desktop Web"]
YEARS       = [2021, 2022, 2023]


def generate_engagement(n: int = 2500) -> pd.DataFrame:
    """
    Generate n synthetic rows of streaming engagement data.
    Each row = one content item on one platform for one month.
    """
    genres   = np.random.choice(GENRES,   n)
    boroughs = np.random.choice(BOROUGHS, n)
    seasons  = np.random.choice(SEASONS,  n)
    platforms = np.random.choice(PLATFORMS, n)
    years    = np.random.choice(YEARS,    n)

    rows = []
    for i in range(n):
        g = genres[i]
        b = boroughs[i]
        s = seasons[i]

        cfg   = GENRE_CONFIG[g]
        b_mul = BOROUGH_MULTIPLIERS[b]
        s_mul = SEASON_MULTIPLIERS[s]

        # Views with realistic noise
        views = int(
            cfg["base_views"] * b_mul * s_mul
            * np.random.uniform(0.70, 1.30)
        )

        # Engagement metrics
        watch_time_hrs = round(views * np.random.uniform(0.003, 0.007), 1)
        likes          = int(views * cfg["engagement_rate"] * np.random.uniform(0.8, 1.2))
        shares         = int(likes * np.random.uniform(0.10, 0.25))
        completion_rate = round(np.random.uniform(0.38, 0.72), 3)

        # Ad revenue: CPM × (views / 1000) × borough multiplier
        ad_revenue = round(
            cfg["cpm"] * (views / 1000) * b_mul
            * np.random.uniform(0.85, 1.15), 2
        )

        rows.append({
            "content_id"      : f"CONTENT_{i+1:04d}",
            "genre"           : g,
            "borough"         : b,
            "platform"        : platforms[i],
            "season"          : s,
            "year"            : years[i],
            "views"           : views,
            "watch_time_hrs"  : watch_time_hrs,
            "likes"           : likes,
            "shares"          : shares,
            "completion_rate" : completion_rate,
            "ad_revenue_usd"  : ad_revenue,
            "cpm"             : cfg["cpm"],
            "engagement_rate" : round(likes / views, 4) if views > 0 else 0,
        })

    return pd.DataFrame(rows)


def merge_with_orgs(df_eng: pd.DataFrame) -> pd.DataFrame:
    """
    Merge engagement signals with cultural org density per borough/genre
    if cultural_orgs.csv exists. Otherwise use simulated org_count.
    """
    orgs_path = os.path.join(OUTPUT_DIR, "cultural_orgs.csv")

    if os.path.exists(orgs_path):
        df_orgs = pd.read_csv(orgs_path)
        org_density = (
            df_orgs.groupby("borough")
            .size()
            .reset_index(name="org_count")
        )
        df_eng = df_eng.merge(org_density, on="borough", how="left")
        print("  Merged with real cultural_orgs.csv")
    else:
        # Fallback: simulate org density
        org_density_map = {
            "Manhattan": 312, "Brooklyn": 198, "Queens": 134,
            "Bronx": 89,      "Staten Island": 42
        }
        df_eng["org_count"] = df_eng["borough"].map(org_density_map)
        print("  cultural_orgs.csv not found — using simulated org_count")

    return df_eng


def main():
    print("=" * 60)
    print("Streaming Engagement Signal Generator")
    print("=" * 60)

    print("\nGenerating 2,500 synthetic engagement records...")
    df = generate_engagement(n=2500)

    print("Merging with cultural organization density...")
    df = merge_with_orgs(df)

    # Save engagement signals
    out_eng = os.path.join(OUTPUT_DIR, "engagement_signals.csv")
    df.to_csv(out_eng, index=False)
    print(f"\nSaved engagement_signals.csv  → {len(df):,} rows")

    # Summary stats
    print("\n── Summary ──────────────────────────────────────────")
    print(f"  Total simulated views    : {df['views'].sum():>15,.0f}")
    print(f"  Total ad revenue (USD)   : ${df['ad_revenue_usd'].sum():>14,.2f}")
    print(f"  Avg completion rate      : {df['completion_rate'].mean():>14.1%}")
    print(f"  Top borough by revenue   : {df.groupby('borough')['ad_revenue_usd'].sum().idxmax()}")
    print(f"  Top genre by views       : {df.groupby('genre')['views'].sum().idxmax()}")
    print("Done!")


if __name__ == "__main__":
    main()
