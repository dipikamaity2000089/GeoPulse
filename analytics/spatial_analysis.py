
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "global_staging"
PROCESSED_DIR = BASE_DIR / "data" / "global_processed"

STORES_FILE = RAW_DIR / "store_metadata.csv"
COMPETITORS_FILE = RAW_DIR / "competitor_locations.csv"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

stores = pd.read_csv(STORES_FILE)
competitors = pd.read_csv(COMPETITORS_FILE)


def find_column(df, candidates):
    for name in candidates:
        if name in df.columns:
            return name

    raise ValueError(
        f"Could not find any of {candidates}. "
        f"Available columns: {list(df.columns)}"
    )


store_id_col = find_column(stores, ["Store_ID", "store_id"])
competitor_id_col = find_column(
    competitors, ["Competitor_ID", "competitor_id"]
)

store_lat_col = find_column(
    stores, ["Latitude", "latitude", "Lat", "lat"]
)
store_lon_col = find_column(
    stores, ["Longitude", "longitude", "Lon", "lon"]
)

competitor_lat_col = find_column(
    competitors, ["Latitude", "latitude", "Lat", "lat"]
)
competitor_lon_col = find_column(
    competitors, ["Longitude", "longitude", "Lon", "lon"]
)

if "City" not in stores.columns or "City" not in competitors.columns:
    raise ValueError("Both datasets must contain a City column.")

if stores["City"].isna().any():
    raise ValueError("Store dataset contains missing City values.")

if competitors["City"].isna().any():
    raise ValueError("Competitor dataset contains missing City values.")

geography_columns = [
    column
    for column in ["Country", "State_Region", "City", "Area"]
    if column in stores.columns
]

stores[store_lat_col] = pd.to_numeric(
    stores[store_lat_col], errors="coerce"
)
stores[store_lon_col] = pd.to_numeric(
    stores[store_lon_col], errors="coerce"
)
competitors[competitor_lat_col] = pd.to_numeric(
    competitors[competitor_lat_col], errors="coerce"
)
competitors[competitor_lon_col] = pd.to_numeric(
    competitors[competitor_lon_col], errors="coerce"
)

if stores[[store_lat_col, store_lon_col]].isna().any().any():
    raise ValueError("Store dataset contains invalid coordinates.")

if competitors[
    [competitor_lat_col, competitor_lon_col]
].isna().any().any():
    raise ValueError("Competitor dataset contains invalid coordinates.")


def haversine(lat1, lon1, lat2, lon2):
    earth_radius = 6371.0

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    a = np.clip(a, 0, 1)
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

    return earth_radius * c


print("=" * 60)
print("GEOPULSE GLOBAL SPATIAL ANALYSIS")
print("=" * 60)

print(f"Stores loaded: {len(stores)}")
print(f"Competitors loaded: {len(competitors)}")
print(f"Cities covered: {stores['City'].nunique()}")

store_city_groups = {
    city: group.reset_index(drop=True)
    for city, group in stores.groupby("City")
}

competitor_city_groups = {
    city: group.reset_index(drop=True)
    for city, group in competitors.groupby("City")
}

if set(store_city_groups) != set(competitor_city_groups):
    raise ValueError(
        "Store and competitor city lists do not match."
    )

# 1. COMPETITOR PROXIMITY ANALYSIS

competitor_results = []

for city, city_stores in store_city_groups.items():

    city_competitors = competitor_city_groups[city]

    if city_competitors.empty:
        raise ValueError(f"No competitors found for {city}.")

    competitor_latitudes = city_competitors[
        competitor_lat_col
    ].to_numpy()

    competitor_longitudes = city_competitors[
        competitor_lon_col
    ].to_numpy()

    for _, store in city_stores.iterrows():

        distances = haversine(
            store[store_lat_col],
            store[store_lon_col],
            competitor_latitudes,
            competitor_longitudes
        )

        nearest_index = int(np.argmin(distances))
        result = {
            column: store[column]
            for column in geography_columns
        }

        result.update({
            "Store_ID": store[store_id_col],
            "Nearest_Competitor_ID": city_competitors.iloc[
                nearest_index
            ][competitor_id_col],
            "Nearest_Competitor_Distance_KM": round(
                float(distances[nearest_index]), 3
            ),
            "Competitors_Within_1_KM": int(
                np.sum(distances <= 1)
            ),
            "Competitors_Within_3_KM": int(
                np.sum(distances <= 3)
            ),
            "Competitors_Within_5_KM": int(
                np.sum(distances <= 5)
            )
        })

        competitor_results.append(result)


competitor_proximity = pd.DataFrame(competitor_results)

competitor_proximity = competitor_proximity.sort_values(
    ["City", "Nearest_Competitor_Distance_KM"]
)

competitor_proximity.to_csv(
    PROCESSED_DIR / "competitor_proximity_analysis.csv",
    index=False
)

# 2. STORE-TO-STORE PROXIMITY ANALYSIS

store_results = []

for city, city_stores in store_city_groups.items():

    for i in range(len(city_stores)):

        store_a = city_stores.iloc[i]

        remaining_stores = city_stores.iloc[i + 1:]

        if remaining_stores.empty:
            continue

        distances = haversine(
            store_a[store_lat_col],
            store_a[store_lon_col],
            remaining_stores[store_lat_col].to_numpy(),
            remaining_stores[store_lon_col].to_numpy()
        )

        for j, distance in enumerate(distances):

            store_b = remaining_stores.iloc[j]

            result = {
                column: store_a[column]
                for column in geography_columns
            }

            result.update({
                "Store_A": store_a[store_id_col],
                "Store_B": store_b[store_id_col],
                "Distance_KM": round(float(distance), 3)
            })

            store_results.append(result)


store_distances = pd.DataFrame(store_results)

if not store_distances.empty:
    store_distances = store_distances.sort_values(
        ["City", "Distance_KM"]
    )

store_distances.to_csv(
    PROCESSED_DIR / "store_spatial_distances.csv",
    index=False
)

# 3. STORE DENSITY ANALYSIS

density_results = []

for city, city_stores in store_city_groups.items():

    latitudes = city_stores[store_lat_col].to_numpy()
    longitudes = city_stores[store_lon_col].to_numpy()

    for i, store in city_stores.iterrows():

        distances = haversine(
            store[store_lat_col],
            store[store_lon_col],
            latitudes,
            longitudes
        )

        other_stores = (
            city_stores[store_id_col].to_numpy()
            != store[store_id_col]
        )

        result = {
            column: store[column]
            for column in geography_columns
        }

        result.update({
            "Store_ID": store[store_id_col],
            "Stores_Within_1_KM": int(
                np.sum((distances <= 1) & other_stores)
            ),
            "Stores_Within_3_KM": int(
                np.sum((distances <= 3) & other_stores)
            ),
            "Stores_Within_5_KM": int(
                np.sum((distances <= 5) & other_stores)
            )
        })

        density_results.append(result)


store_density = pd.DataFrame(density_results)

store_density = store_density.sort_values(
    ["City", "Stores_Within_3_KM"],
    ascending=[True, False]
)

store_density.to_csv(
    PROCESSED_DIR / "store_density_analysis.csv",
    index=False
)

# SUMMARY

print("\nCLOSEST STORE-COMPETITOR PAIRS")
print(
    competitor_proximity.sort_values(
        "Nearest_Competitor_Distance_KM"
    ).head(10).to_string(index=False)
)

print("\nSTORES WITH HIGHEST COMPETITOR CONCENTRATION")
print(
    competitor_proximity.sort_values(
        "Competitors_Within_3_KM",
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nCLOSEST STORE-TO-STORE PAIRS")
print(
    store_distances.sort_values(
        "Distance_KM"
    ).head(10).to_string(index=False)
)

print("\nHIGHEST STORE DENSITY")
print(
    store_density.sort_values(
        "Stores_Within_3_KM",
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nCITY-WISE SPATIAL SUMMARY")

for city in sorted(store_city_groups):
    print(
        f"{city}: "
        f"{len(store_city_groups[city])} stores, "
        f"{len(competitor_city_groups[city])} competitors"
    )

print("\nOUTPUT FILES CREATED")
print("1. competitor_proximity_analysis.csv")
print("2. store_spatial_distances.csv")
print("3. store_density_analysis.csv")

print(f"\nOutput directory: {PROCESSED_DIR}")
print("\nGLOBAL SPATIAL ANALYSIS COMPLETED")
