
import pandas as pd
import numpy as np
from pathlib import Path
from itertools import combinations

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "global_staging"
PROCESSED_DIR = BASE_DIR / "data" / "global_processed"

VISITS_FILE = RAW_DIR / "store_visits.csv"
STORES_FILE = RAW_DIR / "store_metadata.csv"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

visits = pd.read_csv(VISITS_FILE)
stores = pd.read_csv(STORES_FILE)

print("=" * 65)
print("GEOPULSE — GLOBAL STORE CANNIBALIZATION ANALYSIS")
print("=" * 65)


def find_column(df, candidates):
    for name in candidates:
        if name in df.columns:
            return name

    raise ValueError(
        f"Could not find any of {candidates}. "
        f"Available columns: {list(df.columns)}"
    )


store_id_col = find_column(stores, ["Store_ID", "store_id"])
visit_store_col = find_column(visits, ["Store_ID", "store_id"])
device_id_col = find_column(visits, ["Device_ID", "device_id"])

store_lat_col = find_column(
    stores, ["Latitude", "latitude", "Lat", "lat"]
)
store_lon_col = find_column(
    stores, ["Longitude", "longitude", "Lon", "lon"]
)

store_name_col = find_column(
    stores, ["Store_Name", "store_name"]
)
store_category_col = find_column(
    stores, ["Store_Category", "store_category"]
)

if "City" not in stores.columns or "City" not in visits.columns:
    raise ValueError("Both datasets must contain a City column.")

if stores["City"].isna().any() or visits["City"].isna().any():
    raise ValueError("Missing City values found in input datasets.")

if stores[store_id_col].duplicated().any():
    raise ValueError("Duplicate Store_ID values found in store metadata.")

if visits[[visit_store_col, device_id_col, "City"]].isna().any().any():
    raise ValueError("Missing Store_ID, Device_ID, or City in visits.")

stores[store_lat_col] = pd.to_numeric(
    stores[store_lat_col], errors="coerce"
)
stores[store_lon_col] = pd.to_numeric(
    stores[store_lon_col], errors="coerce"
)

if stores[[store_lat_col, store_lon_col]].isna().any().any():
    raise ValueError("Invalid store coordinates found.")

store_city_map = stores.set_index(store_id_col)["City"].to_dict()

unknown_stores = set(visits[visit_store_col]) - set(store_city_map)

if unknown_stores:
    raise ValueError(
        f"Visits contain unknown stores: {list(unknown_stores)[:10]}"
    )

visit_city_mismatch = (
    visits["City"]
    != visits[visit_store_col].map(store_city_map)
)

if visit_city_mismatch.any():
    raise ValueError(
        "Some visits have a City that does not match their store."
    )

geography_columns = [
    column
    for column in ["Country", "State_Region", "City", "Area"]
    if column in stores.columns
]

# 1. PREPARE CITY-WISE STORE VISITOR PROFILES

store_visitors = (
    visits.groupby(["City", visit_store_col])[device_id_col]
    .apply(set)
    .to_dict()
)

store_visit_counts = (
    visits.groupby(["City", visit_store_col])
    .size()
    .to_dict()
)

store_info = stores.set_index(store_id_col).to_dict("index")

city_store_groups = {
    city: group.reset_index(drop=True)
    for city, group in stores.groupby("City")
}

# 2. DISTANCE CALCULATION USING HAVERSINE FORMULA

def calculate_distance_km(lat1, lon1, lat2, lon2):
    earth_radius = 6371.0

    lat1, lon1, lat2, lon2 = np.radians(
        [lat1, lon1, lat2, lon2]
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin(delta_lon / 2) ** 2
    )

    a = np.clip(a, 0, 1)
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

    return earth_radius * c


# 3. COMPARE STORE PAIRS WITHIN EACH CITY

results = []

MAX_DISTANCE_KM = 3.0

for city, city_stores in city_store_groups.items():

    city_store_ids = city_stores[store_id_col].tolist()

    print(f"\nProcessing {city}: {len(city_store_ids)} stores")

    for store_a, store_b in combinations(city_store_ids, 2):

        info_a = store_info[store_a]
        info_b = store_info[store_b]

        distance = calculate_distance_km(
            info_a[store_lat_col],
            info_a[store_lon_col],
            info_b[store_lat_col],
            info_b[store_lon_col]
        )

        if distance > MAX_DISTANCE_KM:
            continue

        visitors_a = store_visitors.get((city, store_a), set())
        visitors_b = store_visitors.get((city, store_b), set())

        shared_visitors = visitors_a.intersection(visitors_b)
        union_visitors = visitors_a.union(visitors_b)

        shared_count = len(shared_visitors)
        visitors_a_count = len(visitors_a)
        visitors_b_count = len(visitors_b)

        jaccard_overlap = (
            shared_count / len(union_visitors)
            if union_visitors else 0
        )

        overlap_a = (
            shared_count / visitors_a_count * 100
            if visitors_a_count else 0
        )

        overlap_b = (
            shared_count / visitors_b_count * 100
            if visitors_b_count else 0
        )

        result = {
            column: info_a[column]
            for column in geography_columns
        }

        result.update({
            "Store_A": store_a,
            "Store_A_Name": info_a[store_name_col],
            "Store_A_Category": info_a[store_category_col],
            "Store_B": store_b,
            "Store_B_Name": info_b[store_name_col],
            "Store_B_Category": info_b[store_category_col],
            "Distance_KM": round(float(distance), 3),
            "Store_A_Visitors": visitors_a_count,
            "Store_B_Visitors": visitors_b_count,
            "Shared_Visitors": shared_count,
            "Jaccard_Overlap_Percent": round(
                jaccard_overlap * 100, 2
            ),
            "Store_A_Shared_Visitor_Percent": round(
                overlap_a, 2
            ),
            "Store_B_Shared_Visitor_Percent": round(
                overlap_b, 2
            ),
            "Store_A_Total_Visits": store_visit_counts.get(
                (city, store_a), 0
            ),
            "Store_B_Total_Visits": store_visit_counts.get(
                (city, store_b), 0
            )
        })

        results.append(result)


# 4. BUILD RESULTS TABLE

cannibalization_df = pd.DataFrame(results)

if not cannibalization_df.empty:

    cannibalization_df = cannibalization_df.sort_values(
        ["City", "Jaccard_Overlap_Percent", "Shared_Visitors"],
        ascending=[True, False, False]
    )

    cannibalization_df["Overlap_Classification"] = pd.cut(
        cannibalization_df["Jaccard_Overlap_Percent"],
        bins=[-0.01, 3.81, 4.98, 6.09, 100],
        labels=[
            "Low Overlap",
            "Moderate Overlap",
            "High Overlap",
            "Very High Overlap"
        ]
    )

else:
    cannibalization_df = pd.DataFrame(
        columns=[
            *geography_columns,
            "Store_A",
            "Store_A_Name",
            "Store_A_Category",
            "Store_B",
            "Store_B_Name",
            "Store_B_Category",
            "Distance_KM",
            "Store_A_Visitors",
            "Store_B_Visitors",
            "Shared_Visitors",
            "Jaccard_Overlap_Percent",
            "Store_A_Shared_Visitor_Percent",
            "Store_B_Shared_Visitor_Percent",
            "Store_A_Total_Visits",
            "Store_B_Total_Visits",
            "Overlap_Classification"
        ]
    )


# 5. SAVE OUTPUT

output_path = (
    PROCESSED_DIR / "store_cannibalization_analysis.csv"
)

cannibalization_df.to_csv(output_path, index=False)


# 6. DISPLAY SUMMARY

print("\n" + "=" * 65)
print("CANNIBALIZATION ANALYSIS SUMMARY")
print("=" * 65)

print(f"Distance threshold: {MAX_DISTANCE_KM} km")
print(f"Stores analyzed: {len(stores)}")
print(f"Cities analyzed: {stores['City'].nunique()}")
print(f"Nearby store pairs found: {len(cannibalization_df)}")

if not cannibalization_df.empty:

    print("\nTOP 10 STORE PAIRS BY VISITOR OVERLAP")
    print("-" * 65)

    columns_to_display = [
        "City",
        "Store_A",
        "Store_B",
        "Distance_KM",
        "Shared_Visitors",
        "Jaccard_Overlap_Percent",
        "Overlap_Classification"
    ]

    print(
        cannibalization_df.sort_values(
            ["Jaccard_Overlap_Percent", "Shared_Visitors"],
            ascending=False
        )[columns_to_display]
        .head(10)
        .to_string(index=False)
    )

    print("\nOVERLAP CLASSIFICATION SUMMARY")
    print("-" * 65)

    print(
        cannibalization_df["Overlap_Classification"]
        .value_counts()
        .to_string()
    )

    print("\nCITY-WISE STORE PAIR SUMMARY")
    print(
        cannibalization_df.groupby("City")
        .size()
        .to_string()
    )

else:
    print("\nNo store pairs found within the selected distance threshold.")

print(f"\nOutput saved: {output_path}")
print("\nGLOBAL CANNIBALIZATION ANALYSIS COMPLETED")
print("=" * 65)
