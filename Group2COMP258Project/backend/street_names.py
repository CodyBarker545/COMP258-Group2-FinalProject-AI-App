# This script:
# - Extracts MAIN street names (text before ':')
# - Computes average latitude & longitude per main street
# - Writes a JSON file directly to frontend/src/data/streets.json for AutoCompleteMap
# - ALSO picks 10 random streets and writes them to backend/data/under_construction.txt for RAG

import pandas as pd
import json
import random
from pathlib import Path


def write_streets_with_avg_coords_json(
    df: pd.DataFrame,
    street_column: str,
    lat_column: str,
    lon_column: str,
    output_file: Path,
):
    """
    Output JSON format:
    [
      {
        "name": "Street Name",
        "latitude": 43.123456,
        "longitude": -79.123456
      }
    ]
    Returns the list of street dicts.
    """

    df = df.copy()

    # Extract main street name (before ':')
    df["main_street"] = (
        df[street_column]
        .dropna()
        .astype(str)
        .str.strip()
        .str.split(":", n=1)
        .str[0]
        .str.strip()
    )

    # Group by main street and compute averages
    grouped = (
        df.groupby("main_street")
        .agg(
            latitude=(lat_column, "mean"),
            longitude=(lon_column, "mean"),
        )
        .reset_index()
        .sort_values("main_street")
    )

    streets = [
        {
            "name": row["main_street"],
            "latitude": round(row["latitude"], 6),
            "longitude": round(row["longitude"], 6),
        }
        for _, row in grouped.iterrows()
    ]

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(streets, f, indent=2)

    print(f"Wrote {len(streets)} streets to {output_file}")

    return streets


if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent

    # JSON for frontend
    FRONTEND_DATA_DIR = BASE_DIR.parent / "frontend" / "src" / "data"
    OUTPUT_FILE = FRONTEND_DATA_DIR / "streets.json"

    # Parquet input
    PARQUET_FILE = BASE_DIR / "data" / "merged_svc_data_2020_2024.parquet"
    df = pd.read_parquet(PARQUET_FILE)

    # Write streets.json and get list of streets back
    streets = write_streets_with_avg_coords_json(
        df=df,
        street_column="location_name",
        lat_column="latitude",
        lon_column="longitude",
        output_file=OUTPUT_FILE,
    )

    # Pick 10 random streets and mark them UNDER CONSTRUCTION
    k = min(10, len(streets)) 
    chosen = random.sample(streets, k=k)

    under_construction_path = BASE_DIR / "data" / "under_construction.txt"
    with open(under_construction_path, "w", encoding="utf-8") as f:
        for s in chosen:
            f.write(f"{s['name']} | UNDER_CONSTRUCTION\n")

    print(f"Wrote {k} under-construction streets to {under_construction_path}")
