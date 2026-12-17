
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

EXPECTED_CITIES = 10
EXPECTED_STORES_PER_CITY = 100

stores = pd.read_csv(STAGING_DIR / "store_metadata.csv")
visits = pd.read_csv(STAGING_DIR / "store_visits.csv")
competitors = pd.read_csv(
    PROCESSED_DIR / "competitor_proximity_analysis.csv"
)
density = pd.read_csv(
    PROCESSED_DIR / "store_density_analysis.csv"
)
mobility = pd.read_csv(
    PROCESSED_DIR / "store_transition_analysis.csv"
)


def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    return None


def validate_unique_keys(df, keys, name):
    if df.duplicated(keys).any():
        raise ValueError(
            f"Duplicate records found in {name} for keys {keys}."
        )


def percentile_score_by_city(df, column, higher_is_better=True):
    values = pd.to_numeric(df[column], errors="coerce")

    scores = values.groupby(df["City"]).rank(pct=True) * 100

    if not higher_is_better:
        scores = 100 - scores

    return scores.round(2)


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


# 1. STANDARDIZE AND VALIDATE INPUT DATA

store_id_col = find_column(stores, ["Store_ID", "store_id"])

if store_id_col is None:
    raise ValueError("Store_ID column not found in store metadata.")

if store_id_col != "Store_ID":
    stores = stores.rename(
        columns={store_id_col: "Store_ID"}
    )

required_geo = [
    "Country",
    "State_Region",
    "City",
    "Area"
]

for column in required_geo:
    if column not in stores.columns:
        raise ValueError(
            f"Missing geography column: {column}"
        )

for name, df in [
    ("visits", visits),
    ("competitors", competitors),
    ("density", density),
    ("mobility", mobility)
]:
    if "City" not in df.columns:
        raise ValueError(
            f"City column missing in {name} data."
        )

if "Store_ID" not in visits.columns:
    raise ValueError("Store_ID missing in visits.")

if "Visit_ID" not in visits.columns:
    raise ValueError("Visit_ID missing in visits.")

if "Device_ID" not in visits.columns:
    raise ValueError("Device_ID missing in visits.")

if "Store_ID" not in competitors.columns:
    raise ValueError("Store_ID missing in competitor analysis.")

if "Competitors_Within_3_KM" not in competitors.columns:
    raise ValueError("Competitors_Within_3_KM missing.")

if "Store_ID" not in density.columns:
    raise ValueError("Store_ID missing in density analysis.")

if "Stores_Within_3_KM" not in density.columns:
    raise ValueError("Stores_Within_3_KM missing.")

if not {"Store_A", "Store_B", "Transition_Count"}.issubset(
    mobility.columns
):
    raise ValueError("Required mobility columns are missing.")

# Standardize identifier and geography formats.

for df in [stores, visits, competitors, density, mobility]:
    df["City"] = df["City"].astype("string").str.strip()

for df in [stores, visits, competitors, density]:
    df["Store_ID"] = df["Store_ID"].astype("string").str.strip()

mobility["Store_A"] = (
    mobility["Store_A"].astype("string").str.strip()
)

mobility["Store_B"] = (
    mobility["Store_B"].astype("string").str.strip()
)

if stores[required_geo].isna().any().any():
    raise ValueError("Missing geography values in store metadata.")

if stores["Store_ID"].isna().any():
    raise ValueError("Missing Store_ID values in store metadata.")

if stores["City"].isna().any():
    raise ValueError("Missing City values in store metadata.")

validate_unique_keys(
    stores, ["Store_ID"], "store metadata"
)

store_city_map = stores.set_index(
    "Store_ID"
)["City"].to_dict()

valid_store_ids = set(store_city_map)

# Validate visits.

if visits[["Store_ID", "City"]].isna().any().any():
    raise ValueError("Missing store or city values in visits.")

unknown_visit_stores = (
    set(visits["Store_ID"].dropna()) - valid_store_ids
)

if unknown_visit_stores:
    raise ValueError(
        f"Unknown stores in visits: {list(unknown_visit_stores)[:10]}"
    )

visit_city_mismatch = (
    visits["City"] != visits["Store_ID"].map(store_city_map)
)

if visit_city_mismatch.any():
    raise ValueError("Visit and store city mismatch found.")

# Validate competitor and density source records.

for name, df in [
    ("competitor analysis", competitors),
    ("density analysis", density)
]:

    if df[["Store_ID", "City"]].isna().any().any():
        raise ValueError(f"Missing store or city in {name}.")

    unknown_ids = (
        set(df["Store_ID"].dropna()) - valid_store_ids
    )

    if unknown_ids:
        raise ValueError(
            f"Unknown stores in {name}: {list(unknown_ids)[:10]}"
        )

    mismatch = (
        df["City"] != df["Store_ID"].map(store_city_map)
    )

    if mismatch.any():
        raise ValueError(
            f"Store and city mismatch in {name}."
        )

# Validate source uniqueness.

store_keys = ["City", "Store_ID"]

validate_unique_keys(
    stores, store_keys, "stores"
)

validate_unique_keys(
    competitors, store_keys, "competitor analysis"
)

validate_unique_keys(
    density, store_keys, "density analysis"
)

# Validate mobility references.

if mobility[["City", "Store_A", "Store_B"]].isna().any().any():
    raise ValueError("Missing store or city in mobility analysis.")

for column in ["Store_A", "Store_B"]:

    unknown_ids = (
        set(mobility[column].dropna()) - valid_store_ids
    )

    if unknown_ids:
        raise ValueError(
            f"Unknown stores in mobility {column}: "
            f"{list(unknown_ids)[:10]}"
        )

    mismatch = (
        mobility["City"]
        != mobility[column].map(store_city_map)
    )

    if mismatch.any():
        raise ValueError(
            f"Cross-city store references found in {column}."
        )

# Validate dataset size.

city_counts = (
    stores.groupby("City")["Store_ID"].nunique()
)

if len(city_counts) != EXPECTED_CITIES:
    raise ValueError(
        f"Expected {EXPECTED_CITIES} cities, "
        f"found {len(city_counts)}."
    )

if not city_counts.eq(EXPECTED_STORES_PER_CITY).all():
    raise ValueError(
        "Expected 100 stores per city. "
        f"Actual counts:\n{city_counts}"
    )


# 2. FOOTFALL SCORE

footfall = visits.groupby(
    store_keys
).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Visitors=("Device_ID", "nunique")
).reset_index()

footfall["Footfall_Score"] = percentile_score_by_city(
    footfall,
    "Total_Visits",
    higher_is_better=True
)


# 3. COMPETITOR SCORE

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

competitor_data = competitors[
    competitor_columns
].copy()


# 4. STORE DENSITY SCORE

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


# 5. MOBILITY SCORE

mobility["Transition_Count"] = pd.to_numeric(
    mobility["Transition_Count"],
    errors="coerce"
)

mobility["Transition_Count"] = (
    mobility["Transition_Count"].fillna(0)
)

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


# 6. ACCESSIBILITY SCORE

transit_col = find_column(
    stores,
    [
        "Nearby_Transit_Access",
        "Transit_Access",
        "Transit_Accessibility"
    ]
)

parking_col = find_column(
    stores,
    [
        "Parking_Available",
        "Parking_Availability",
        "Parking_Access"
    ]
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

    accessibility_values = pd.concat(
        accessibility_parts,
        axis=1
    )

    stores["Accessibility_Score"] = (
        accessibility_values.mean(axis=1)
    )

else:
    stores["Accessibility_Score"] = np.nan


# 7. MERGE ALL SCORES

recommendations = stores[
    ["Store_ID"] + required_geo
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
    stores["Accessibility_Score"].to_numpy()
)


# 8. DATA COMPLETENESS AND MISSING SCORE HANDLING

score_columns = list(WEIGHTS.keys())

recommendations["Missing_Input_Factors"] = (
    recommendations[score_columns]
    .isna()
    .apply(
        lambda row: ", ".join(
            [
                column.replace("_Score", "")
                for column in row.index
                if row[column]
            ]
        ),
        axis=1
    )
)

recommendations["Data_Completeness_Percent"] = (
    recommendations[score_columns]
    .notna()
    .sum(axis=1)
    / len(score_columns)
    * 100
).round(2)

# Preserve the existing neutral score for missing factors.

recommendations[score_columns] = (
    recommendations[score_columns].fillna(50)
)


# 9. WEIGHTED SCORE

recommendations["Weighted_Score"] = sum(
    recommendations[column] * weight
    for column, weight in WEIGHTS.items()
)

recommendations["Weighted_Score"] = (
    recommendations["Weighted_Score"].round(2)
)


# 10. CITY-WISE RANKING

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


# 11. FINAL COLUMN ORDER

final_columns = [
    "Country",
    "State_Region",
    "City",
    "Area",
    "Location_Rank",
    "Store_ID",
    "Weighted_Score",
    "Recommendation_Category",
    "Data_Completeness_Percent",
    "Missing_Input_Factors",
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


# 12. FINAL VALIDATION

if recommendations["Store_ID"].duplicated().any():
    raise ValueError("Duplicate Store_ID values found.")

if recommendations["City"].isna().any():
    raise ValueError("Missing City values found.")

if recommendations[required_geo].isna().any().any():
    raise ValueError("Missing geography values in recommendations.")

if len(recommendations) != len(stores):
    raise ValueError(
        "Recommendation row count does not match store count."
    )

final_city_counts = (
    recommendations.groupby("City")["Store_ID"].nunique()
)

if not final_city_counts.eq(EXPECTED_STORES_PER_CITY).all():
    raise ValueError("City-wise store count validation failed.")

rank_counts = (
    recommendations.groupby("City")["Location_Rank"].max()
)

if not rank_counts.eq(final_city_counts).all():
    raise ValueError("City-wise ranking validation failed.")

if not recommendations["Weighted_Score"].between(0, 100).all():
    raise ValueError("Weighted score outside valid range.")


# 13. SAVE RESULTS

output_path = (
    PROCESSED_DIR / "store_location_recommendations.csv"
)

recommendations.to_csv(
    output_path,
    index=False
)


# 14. DISPLAY RESULTS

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
    "Data_Completeness_Percent",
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
print(final_city_counts.to_string())

print("\nRECOMMENDATION CATEGORY SUMMARY")

print(
    recommendations["Recommendation_Category"]
    .value_counts()
    .to_string()
)

print("\nDATA COMPLETENESS SUMMARY")

print(
    recommendations["Data_Completeness_Percent"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nOUTPUT CREATED")
print(output_path)

print("\nGLOBAL STORE LOCATION RECOMMENDATION ANALYSIS COMPLETED")
print("=" * 70)
