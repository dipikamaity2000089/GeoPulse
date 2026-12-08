
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# ============================================================
# GEOPULSE - GEOGRAPHICAL CLUSTERING ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

STORE_FILE = PROCESSED_DIR / "store_locations.csv"
CANDIDATE_FILE = PROCESSED_DIR / "candidate_locations.csv"

OUTPUT_FILE = PROCESSED_DIR / "geographical_clustering_results.csv"
CHART_FILE = PROCESSED_DIR / "geographical_clustering_analysis.png"

print("=" * 65)
print("GEOPULSE - GEOGRAPHICAL CLUSTERING ANALYSIS")
print("=" * 65)

# Load datasets
stores = pd.read_csv(STORE_FILE)
candidates = pd.read_csv(CANDIDATE_FILE)

print(f"\nExisting stores loaded: {len(stores)}")
print(f"Candidate locations loaded: {len(candidates)}")

# Prepare existing stores
stores_data = stores[
    ["store_id", "store_name", "city", "latitude", "longitude"]
].copy()

stores_data["location_id"] = stores_data["store_id"]
stores_data["location_name"] = stores_data["store_name"]
stores_data["location_type"] = "Existing Store"

# Prepare candidate locations
candidate_data = candidates[
    ["candidate_id", "candidate_name", "city", "latitude", "longitude"]
].copy()

candidate_data["location_id"] = candidate_data["candidate_id"]
candidate_data["location_name"] = candidate_data["candidate_name"]
candidate_data["location_type"] = "Candidate Location"

# Combine locations
locations = pd.concat(
    [
        stores_data[
            ["location_id", "location_name", "city",
             "latitude", "longitude", "location_type"]
        ],
        candidate_data[
            ["location_id", "location_name", "city",
             "latitude", "longitude", "location_type"]
        ]
    ],
    ignore_index=True
)

print(f"\nTotal locations: {len(locations)}")

# Validate data
required_columns = ["latitude", "longitude", "city", "location_id"]

if locations[required_columns].isnull().any().any():
    raise ValueError("Missing values found in required columns.")

if locations["location_id"].duplicated().any():
    raise ValueError("Duplicate location IDs found.")

if not locations["latitude"].between(-90, 90).all():
    raise ValueError("Invalid latitude values found.")

if not locations["longitude"].between(-180, 180).all():
    raise ValueError("Invalid longitude values found.")

print("Data validation passed.")

# Perform clustering separately for each city
clustered_results = []

for city in sorted(locations["city"].unique()):

    city_data = locations[
        locations["city"] == city
    ].copy()

    coordinates = city_data[["latitude", "longitude"]]

    # Determine cluster count
    n_clusters = min(3, len(city_data))

    # Convert geographic coordinates into approximate
    # kilometre-based coordinates for clustering
    latitude_reference = city_data["latitude"].mean()

    longitude_scale = np.cos(
        np.radians(latitude_reference)
    )

    scaled_coordinates = pd.DataFrame({
        "latitude_km": city_data["latitude"] * 111.32,
        "longitude_km": (
            city_data["longitude"] * 111.32 * longitude_scale
        )
    })

    # K-Means clustering
    model = KMeans(
        n_clusters=n_clusters,
        random_state=42,
        n_init=10
    )

    city_data["cluster_id"] = (
        model.fit_predict(scaled_coordinates) + 1
    )

    clustered_results.append(city_data)

    print(
        f"{city}: {len(city_data)} locations "
        f"divided into {n_clusters} clusters"
    )

# Combine results
results = pd.concat(clustered_results, ignore_index=True)

# Cluster summary
summary = results.groupby(
    ["city", "cluster_id"]
).agg(
    total_locations=("location_id", "count"),
    existing_stores=(
        "location_type",
        lambda x: (x == "Existing Store").sum()
    ),
    candidate_locations=(
        "location_type",
        lambda x: (x == "Candidate Location").sum()
    ),
    average_latitude=("latitude", "mean"),
    average_longitude=("longitude", "mean")
).reset_index()

print("\nCLUSTER SUMMARY")
print("-" * 65)
print(summary.to_string(index=False))

# Save detailed results
results.to_csv(OUTPUT_FILE, index=False)

print(f"\nResults saved: {OUTPUT_FILE}")

# Create visualisation
fig, axes = plt.subplots(
    1, len(results["city"].unique()),
    figsize=(20, 5)
)

for ax, city in zip(axes, sorted(results["city"].unique())):

    city_data = results[results["city"] == city]

    for location_type, marker, label in [
        ("Existing Store", "o", "Existing Stores"),
        ("Candidate Location", "^", "Candidate Locations")
    ]:

        subset = city_data[
            city_data["location_type"] == location_type
        ]

        ax.scatter(
            subset["longitude"],
            subset["latitude"],
            c=subset["cluster_id"],
            cmap="viridis",
            vmin=1,
            vmax=3,
            marker=marker,
            s=65,
            label=label
        )

    ax.set_title(city)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7)

fig.suptitle("GeoPulse - Geographical Clustering Analysis")
plt.tight_layout()
plt.savefig(CHART_FILE, dpi=300, bbox_inches="tight")
plt.show()

print(f"\nVisualisation saved: {CHART_FILE}")
print("\nGEOGRAPHICAL CLUSTERING ANALYSIS COMPLETED")
