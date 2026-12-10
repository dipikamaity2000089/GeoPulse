import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# GEOPULSE - RETAIL COVERAGE GAP ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

STORE_FILE = PROCESSED_DIR / "store_locations.csv"
CANDIDATE_FILE = PROCESSED_DIR / "candidate_locations.csv"

OUTPUT_FILE = PROCESSED_DIR / "retail_coverage_gap_analysis.csv"
CHART_FILE = PROCESSED_DIR / "retail_coverage_gap_analysis.png"

print("=" * 65)
print("GEOPULSE - RETAIL COVERAGE GAP ANALYSIS")
print("=" * 65)

# Load datasets
stores = pd.read_csv(STORE_FILE)
candidates = pd.read_csv(CANDIDATE_FILE)

print(f"\nExisting stores loaded: {len(stores)}")
print(f"Candidate locations loaded: {len(candidates)}")

# Validate required columns
store_columns = [
    "store_id", "city", "latitude", "longitude",
    "catchment_radius_km"
]

candidate_columns = [
    "candidate_id", "city", "latitude", "longitude",
    "target_catchment_radius_km"
]

for column in store_columns:
    if column not in stores.columns:
        raise ValueError(f"Missing store column: {column}")

for column in candidate_columns:
    if column not in candidates.columns:
        raise ValueError(f"Missing candidate column: {column}")

if stores[store_columns].isnull().any().any():
    raise ValueError("Missing values found in store data.")

if candidates[candidate_columns].isnull().any().any():
    raise ValueError("Missing values found in candidate data.")

if stores["store_id"].duplicated().any():
    raise ValueError("Duplicate store IDs found.")

if candidates["candidate_id"].duplicated().any():
    raise ValueError("Duplicate candidate IDs found.")

for frame, name in [
    (stores, "store"),
    (candidates, "candidate")
]:
    if not frame["latitude"].between(-90, 90).all():
        raise ValueError(f"Invalid latitude in {name} data.")

    if not frame["longitude"].between(-180, 180).all():
        raise ValueError(f"Invalid longitude in {name} data.")

    if (frame["catchment_radius_km" if name == "store"
          else "target_catchment_radius_km"] <= 0).any():
        raise ValueError(f"Invalid catchment radius in {name} data.")

print("Data validation passed.")

# Haversine distance calculation
def haversine_distance(lat1, lon1, lat2, lon2):
    earth_radius_km = 6371.0

    lat1, lon1, lat2, lon2 = map(
        np.radians, [lat1, lon1, lat2, lon2]
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin(delta_lon / 2) ** 2
    )

    c = 2 * np.arcsin(np.sqrt(a))

    return earth_radius_km * c


# Analyse each candidate against stores in the same city
results = []

for _, candidate in candidates.iterrows():

    city_stores = stores[
        stores["city"] == candidate["city"]
    ].copy()

    if city_stores.empty:
        raise ValueError(
            f"No existing stores found for {candidate['city']}."
        )

    city_stores["distance_km"] = haversine_distance(
        candidate["latitude"],
        candidate["longitude"],
        city_stores["latitude"].to_numpy(),
        city_stores["longitude"].to_numpy()
    )

    nearest_index = city_stores["distance_km"].idxmin()
    nearest_store = city_stores.loc[nearest_index]

    target_radius = candidate["target_catchment_radius_km"]

    stores_within_radius = city_stores[
        city_stores["distance_km"]
        <= city_stores["catchment_radius_km"]
    ]

    covered = len(stores_within_radius) > 0

    results.append({
        "candidate_id": candidate["candidate_id"],
        "candidate_name": candidate["candidate_name"],
        "city": candidate["city"],
        "proposed_store_category": candidate["proposed_store_category"],
        "nearest_store_id": nearest_store["store_id"],
        "nearest_store_distance_km": round(
            nearest_store["distance_km"], 3
        ),
        "target_catchment_radius_km": round(target_radius, 2),
        "existing_stores_covering_candidate": len(stores_within_radius),
        "coverage_status": "Covered" if covered else "Coverage Gap"
    })

# Create results DataFrame
results_df = pd.DataFrame(results)

# Save detailed results
results_df.to_csv(OUTPUT_FILE, index=False)

print(f"\nCandidates analysed: {len(results_df)}")
print(f"Cities analysed: {results_df['city'].nunique()}")

# Coverage summary
coverage_summary = (
    results_df.groupby(["city", "coverage_status"])
    .size()
    .unstack(fill_value=0)
)

for column in ["Covered", "Coverage Gap"]:
    if column not in coverage_summary.columns:
        coverage_summary[column] = 0

coverage_summary = coverage_summary[
    ["Covered", "Coverage Gap"]
]

print("\nCITY-WISE COVERAGE SUMMARY")
print("-" * 65)
print(coverage_summary.to_string())

print("\nOVERALL COVERAGE SUMMARY")
print("-" * 65)

covered_count = (
    results_df["coverage_status"] == "Covered"
).sum()

gap_count = (
    results_df["coverage_status"] == "Coverage Gap"
).sum()

print(f"Covered candidates: {covered_count}")
print(f"Coverage gap candidates: {gap_count}")
print(
    f"Coverage gap percentage: "
    f"{gap_count / len(results_df) * 100:.2f}%"
)

print(f"\nCSV saved: {OUTPUT_FILE}")

# Create city-wise grouped bar chart
coverage_summary.plot(
    kind="bar",
    figsize=(11, 6),
    width=0.75
)

plt.title("GeoPulse - Retail Coverage Gap Analysis")
plt.xlabel("City")
plt.ylabel("Number of Candidate Locations")
plt.xticks(rotation=0)
plt.legend(title="Coverage Status")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(CHART_FILE, dpi=300, bbox_inches="tight")
plt.show()

print(f"\nChart saved: {CHART_FILE}")
print("\nRETAIL COVERAGE GAP ANALYSIS COMPLETED")
