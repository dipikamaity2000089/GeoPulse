
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
STAGING_DIR = BASE_DIR / "data" / "global_staging"
PROCESSED_DIR = BASE_DIR / "data" / "global_processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

WEIGHTS = {
    "Footfall_Score": 0.35,
    "Competitor_Score": 0.25,
    "Density_Score": 0.15,
    "Mobility_Score": 0.15,
    "Accessibility_Score": 0.10
}

stores = pd.read_csv(STAGING_DIR / "store_metadata.csv")
visits = pd.read_csv(STAGING_DIR / "store_visits.csv")
competitors = pd.read_csv(PROCESSED_DIR / "competitor_proximity_analysis.csv")
density = pd.read_csv(PROCESSED_DIR / "store_density_analysis.csv")
mobility = pd.read_csv(PROCESSED_DIR / "store_transition_analysis.csv")

def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    return None

store_id = find_column(stores, ["Store_ID", "store_id"])

if store_id is None:
    raise ValueError("Store_ID column not found in store metadata.")

if store_id != "Store_ID":
    stores = stores.rename(columns={store_id: "Store_ID"})

required_geo = ["Country", "State_Region", "City", "Area"]

for column in required_geo:
    if column not in stores.columns:
        raise ValueError(f"Missing geography column in stores: {column}")

for name, df in [
    ("visits", visits),
    ("competitors", competitors),
    ("density", density),
    ("mobility", mobility)
]:
    if "City" not in df.columns:
        raise ValueError(f"City column missing in {name} data.")

if "Store_ID" not in visits.columns:
    raise ValueError("Store_ID missing in visits data.")

if "Visit_ID" not in visits.columns or "Device_ID" not in visits.columns:
    raise ValueError("Visit_ID or Device_ID missing in visits data.")

if "Store_ID" not in competitors.columns:
    raise ValueError("Store_ID missing in competitor analysis.")

if "Store_ID" not in density.columns:
    raise ValueError("Store_ID missing in density analysis.")

if "Store_A" not in mobility.columns or "Store_B" not in mobility.columns:
    raise ValueError("Store_A or Store_B missing in mobility analysis.")

if "Transition_Count" not in mobility.columns:
    raise ValueError("Transition_Count missing in mobility analysis.")

store_keys = ["City", "Store_ID"]

stores["City"] = stores["City"].astype(str).str.strip()
visits["City"] = visits["City"].astype(str).str.strip()
competitors["City"] = competitors["City"].astype(str).str.strip()
density["City"] = density["City"].astype(str).str.strip()
mobility["City"] = mobility["City"].astype(str).str.strip()

def percentile_score_by_city(df, column, higher_is_better=True):
    values = pd.to_numeric(df[column], errors="coerce")

    scores = values.groupby(df["City"]).rank(pct=True) * 100

    if not higher_is_better:
        scores = 100 - scores

    return scores.fillna(50).round(2)

def normalize_accessibility(series):
    true_values = {
        "true", "1", "yes", "y", "available",
        "present", "nearby", "accessible"
    }

    false_values = {
        "false", "0", "no", "n", "unavailable",
        "absent", "not available", "not nearby"
    }

    def convert(value):
        if pd.isna(value):
            return np.nan

        if isinstance(value, (bool, np.bool_)):
            return 100.0 if value else 0.0

        text = str(value).strip().lower()

        if text in true_values:
            return 100.0

        if text in false_values:
            return 0.0

        return np.nan

    return series.map(convert)

# 1. FOOTFALL SCORE

footfall = visits.groupby(store_keys).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Visitors=("Device_ID", "nunique")
).reset_index()

footfall["Footfall_Score"] = percentile_score_by_city(
    footfall,
    "Total_Visits",
    higher_is_better=True
)

# 2. COMPETITOR SCORE

competitors["Competitors_Within_3_KM"] = pd.to_numeric(
    competitors["Competitors_Within_3_KM"],
    errors="coerce"
)

competitors["Competitor_Score"] = percentile_score_by_city(
    competitors,
    "Competitors_Within_3_KM",
    higher_is_better=False
)

competitor_columns = [
    "City",
    "Store_ID",
    "Nearest_Competitor_Distance_KM",
    "Competitors_Within_3_KM",
    "Competitor_Score"
]

competitor_columns = [
    column for column in competitor_columns
    if column in competitors.columns
]

competitor_data = competitors[competitor_columns].copy()

# 3. STORE DENSITY SCORE

density["Stores_Within_3_KM"] = pd.to_numeric(
    density["Stores_Within_3_KM"],
    errors="coerce"
)

density["Density_Score"] = percentile_score_by_city(
    density,
    "Stores_Within_3_KM",
    higher_is_better=False
)

density_data = density[
    [
        "City",
        "Store_ID",
        "Stores_Within_3_KM",
        "Density_Score"
    ]
].copy()

# 4. MOBILITY SCORE

mobility["Transition_Count"] = pd.to_numeric(
    mobility["Transition_Count"],
    errors="coerce"
).fillna(0)

mobility_score = mobility.groupby(
    ["City", "Store_A"]
).agg(
    Outgoing_Transitions=("Transition_Count", "sum"),
    Mobility_Destinations=("Store_B", "nunique")
).reset_index()

mobility_score = mobility_score.rename(
    columns={"Store_A": "Store_ID"}
)

mobility_score["Mobility_Score"] = percentile_score_by_city(
    mobility_score,
    "Outgoing_Transitions",
    higher_is_better=True
)

# 5. ACCESSIBILITY SCORE

transit_col = find_column(
    stores,
    ["Nearby_Transit_Access", "Transit_Access", "Transit_Accessibility"]
)

parking_col = find_column(
    stores,
    ["Parking_Available", "Parking_Availability", "Parking_Access"]
)

accessibility_parts = []

if transit_col:
    accessibility_parts.append(
        normalize_accessibility(stores[transit_col])
    )

if parking_col:
    accessibility_parts.append(
        normalize_accessibility(stores[parking_col])
    )

if accessibility_parts:
    stores["Accessibility_Score"] = pd.concat(
        accessibility_parts,
        axis=1
    ).mean(axis=1)
else:
    stores["Accessibility_Score"] = 50.0

stores["Accessibility_Score"] = (
    stores["Accessibility_Score"].fillna(50).round(2)
)

# 6. MERGE ALL SCORES

geography_columns = [
    "Country",
    "State_Region",
    "City",
    "Area"
]

recommendations = stores[
    ["Store_ID"] + geography_columns
].copy()

recommendations = recommendations.merge(
    footfall,
    on=store_keys,
    how="left",
    validate="one_to_one"
)

recommendations = recommendations.merge(
    competitor_data,
    on=store_keys,
    how="left",
    validate="one_to_one"
)

recommendations = recommendations.merge(
    density_data,
    on=store_keys,
    how="left",
    validate="one_to_one"
)

recommendations = recommendations.merge(
    mobility_score[
        [
            "City",
            "Store_ID",
            "Outgoing_Transitions",
            "Mobility_Destinations",
            "Mobility_Score"
        ]
    ],
    on=store_keys,
    how="left",
    validate="one_to_one"
)

recommendations["Accessibility_Score"] = (
    stores["Accessibility_Score"].values
)

score_columns = list(WEIGHTS.keys())

recommendations[score_columns] = (
    recommendations[score_columns].fillna(50)
)

# 7. WEIGHTED SCORE

recommendations["Weighted_Score"] = sum(
    recommendations[column] * weight
    for column, weight in WEIGHTS.items()
)

recommendations["Weighted_Score"] = (
    recommendations["Weighted_Score"].round(2)
)

# 8. CITY-WISE RANKING

recommendations = recommendations.sort_values(
    ["City", "Weighted_Score", "Store_ID"],
    ascending=[True, False, True]
).reset_index(drop=True)

recommendations["Location_Rank"] = (
    recommendations.groupby("City").cumcount() + 1
)

recommendations["Recommendation_Category"] = pd.cut(
    recommendations["Weighted_Score"],
    bins=[-1, 40, 60, 75, 100],
    labels=[
        "Low Potential",
        "Moderate Potential",
        "Good Potential",
        "High Potential"
    ]
)

# 9. FINAL COLUMN ORDER

final_columns = [
    "Country",
    "State_Region",
    "City",
    "Area",
    "Location_Rank",
    "Store_ID",
    "Weighted_Score",
    "Recommendation_Category",
    "Total_Visits",
    "Unique_Visitors",
    "Footfall_Score",
    "Nearest_Competitor_Distance_KM",
    "Competitors_Within_3_KM",
    "Competitor_Score",
    "Stores_Within_3_KM",
    "Density_Score",
    "Outgoing_Transitions",
    "Mobility_Destinations",
    "Mobility_Score",
    "Accessibility_Score"
]

final_columns = [
    column for column in final_columns
    if column in recommendations.columns
]

recommendations = recommendations[final_columns]

# 10. VALIDATION

if recommendations["Store_ID"].duplicated().any():
    raise ValueError("Duplicate Store_ID values found.")

if recommendations["City"].isna().any():
    raise ValueError("Missing City values found.")

if len(recommendations) != len(stores):
    raise ValueError("Recommendation row count does not match stores.")

city_counts = recommendations.groupby("City")["Store_ID"].nunique()

if len(city_counts) != 10:
    raise ValueError("Expected 10 cities in recommendation output.")

if not recommendations.groupby("City")["Location_Rank"].max().eq(
    recommendations.groupby("City")["Store_ID"].nunique()
).all():
    raise ValueError("City-wise ranking validation failed.")

# 11. SAVE RESULTS

output_path = (
    PROCESSED_DIR / "store_location_recommendations.csv"
)

recommendations.to_csv(output_path, index=False)

# 12. DISPLAY RESULTS

print("=" * 70)
print("GEOPULSE GLOBAL STORE LOCATION RECOMMENDATION ENGINE")
print("=" * 70)

print(f"Stores evaluated: {len(recommendations):,}")
print(f"Cities evaluated: {recommendations['City'].nunique()}")

print("\nSCORING WEIGHTS")

for factor, weight in WEIGHTS.items():
    print(f"{factor:<25} {weight * 100:.0f}%")

display_columns = [
    "Location_Rank",
    "Store_ID",
    "Weighted_Score",
    "Recommendation_Category",
    "Footfall_Score",
    "Competitor_Score",
    "Density_Score",
    "Mobility_Score",
    "Accessibility_Score"
]

print("\nTOP 5 STORES IN EACH CITY")

for city in sorted(recommendations["City"].unique()):
    city_data = recommendations[
        recommendations["City"] == city
    ]

    print(f"\n{city.upper()}")
    print(
        city_data[display_columns]
        .head(5)
        .to_string(index=False)
    )

print("\nCITY-WISE STORE COUNTS")

print(city_counts.to_string())

print("\nRECOMMENDATION CATEGORY SUMMARY")

print(
    recommendations["Recommendation_Category"]
    .value_counts()
    .to_string()
)

print("\nOUTPUT CREATED")
print(output_path)

print("\nGLOBAL STORE LOCATION RECOMMENDATION ANALYSIS COMPLETED")
