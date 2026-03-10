"""
fetch_nyc_data.py
-----------------
Fetches NYC Cultural Organizations and Permitted Events data
from the NYC Open Data Socrata API.

Data Sources:
  - NYC Cultural Organizations: https://data.cityofnewyork.us/resource/u35m-9t32.json
  - NYC Permitted Events:       https://data.cityofnewyork.us/resource/tvpp-9vvx.json

Output:
  - data/cultural_orgs.csv
  - data/nyc_events.csv
"""

import requests
import pandas as pd
import os
import time

# ── Config ────────────────────────────────────────────────────────────────────
BASE_URL_ORGS   = "https://data.cityofnewyork.us/resource/u35m-9t32.json"
BASE_URL_EVENTS = "https://data.cityofnewyork.us/resource/tvpp-9vvx.json"
OUTPUT_DIR      = os.path.dirname(os.path.abspath(__file__))
LIMIT           = 5000

# Optional: add your Socrata app token for higher rate limits
APP_TOKEN = os.getenv("NYC_OPEN_DATA_TOKEN", None)

HEADERS = {"X-App-Token": APP_TOKEN} if APP_TOKEN else {}


def fetch_all_records(url: str, limit: int = LIMIT) -> pd.DataFrame:
    """
    Paginate through a Socrata endpoint and return a full DataFrame.
    """
    all_records = []
    offset = 0

    print(f"Fetching from: {url}")
    while True:
        params = {"$limit": limit, "$offset": offset}
        response = requests.get(url, headers=HEADERS, params=params, timeout=30)
        response.raise_for_status()

        batch = response.json()
        if not batch:
            break

        all_records.extend(batch)
        print(f"  Fetched {len(all_records)} records so far...")
        offset += limit

        if len(batch) < limit:
            break

        time.sleep(0.3)  # polite rate limiting

    return pd.DataFrame(all_records)


def clean_cultural_orgs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Select and clean relevant columns from cultural organizations dataset.
    """
    cols = {
        "organization_name": "org_name",
        "discipline"        : "genre",
        "borough"           : "borough",
        "countyfips"        : "county_fips",
        "ntee_code"         : "ntee_code",
        "address"           : "address",
        "zipcode"           : "zipcode",
        "latitude"          : "latitude",
        "longitude"         : "longitude",
    }
    available = {k: v for k, v in cols.items() if k in df.columns}
    df = df[list(available.keys())].rename(columns=available)

    # Standardize borough names
    borough_map = {
        "MN": "Manhattan", "BK": "Brooklyn", "QN": "Queens",
        "BX": "Bronx",     "SI": "Staten Island"
    }
    if "borough" in df.columns:
        df["borough"] = df["borough"].map(borough_map).fillna(df["borough"])

    # Filter music/entertainment-related disciplines
    music_keywords = ["music", "dance", "film", "media", "entertainment",
                      "theater", "theatre", "arts", "cultural", "performance"]
    if "genre" in df.columns:
        mask = df["genre"].str.lower().str.contains(
            "|".join(music_keywords), na=False
        )
        df = df[mask].copy()

    df[["latitude", "longitude"]] = df[["latitude", "longitude"]].apply(
        pd.to_numeric, errors="coerce"
    )
    return df.dropna(subset=["borough"]).reset_index(drop=True)


def clean_events(df: pd.DataFrame) -> pd.DataFrame:
    """
    Select and clean relevant columns from NYC permitted events dataset.
    """
    cols = {
        "event_name"        : "event_name",
        "event_type"        : "event_type",
        "start_date_time"   : "start_date",
        "end_date_time"     : "end_date",
        "event_borough"     : "borough",
        "event_location"    : "location",
        "community_board"   : "community_board",
    }
    available = {k: v for k, v in cols.items() if k in df.columns}
    df = df[list(available.keys())].rename(columns=available)

    if "start_date" in df.columns:
        df["start_date"] = pd.to_datetime(df["start_date"], errors="coerce")
        df["year"]  = df["start_date"].dt.year
        df["month"] = df["start_date"].dt.month
        df["season"] = df["month"].map({
            12: "Winter", 1: "Winter", 2: "Winter",
            3: "Spring",  4: "Spring", 5: "Spring",
            6: "Summer",  7: "Summer", 8: "Summer",
            9: "Fall",   10: "Fall",  11: "Fall"
        })

    return df.dropna(subset=["borough"]).reset_index(drop=True)


def main():
    print("=" * 60)
    print("NYC Open Data Fetcher — Music & Entertainment Analytics")
    print("=" * 60)

    # ── Cultural Organizations ─────────────────────────────────────
    print("\n[1/2] Fetching Cultural Organizations...")
    df_orgs = fetch_all_records(BASE_URL_ORGS)
    df_orgs = clean_cultural_orgs(df_orgs)
    out_orgs = os.path.join(OUTPUT_DIR, "cultural_orgs.csv")
    df_orgs.to_csv(out_orgs, index=False)
    print(f"  Saved {len(df_orgs)} records → {out_orgs}")

    # ── Permitted Events ───────────────────────────────────────────
    print("\n[2/2] Fetching NYC Permitted Events...")
    df_events = fetch_all_records(BASE_URL_EVENTS)
    df_events = clean_events(df_events)
    out_events = os.path.join(OUTPUT_DIR, "nyc_events.csv")
    df_events.to_csv(out_events, index=False)
    print(f"  Saved {len(df_events)} records → {out_events}")

    print("\nDone! Both datasets ready for ETL pipeline.")
    print(f"  cultural_orgs.csv  : {len(df_orgs):,} rows")
    print(f"  nyc_events.csv     : {len(df_events):,} rows")


if __name__ == "__main__":
    main()
