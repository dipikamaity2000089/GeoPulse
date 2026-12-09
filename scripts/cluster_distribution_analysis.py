import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# GEOPULSE - CLUSTER DISTRIBUTION ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

INPUT_FILE = PROCESSED_DIR / "geographical_clustering_results.csv"
OUTPUT_FILE = PROCESSED_DIR / "cluster_distribution_analysis.csv"
CHART_FILE = PROCESSED_DIR / "cluster_distribution_analysis.png"

print("=" * 65)
print("GEOPULSE - CLUSTER DISTRIBUTION ANALYSIS")
print("=" * 65)

# Load clustering results
data = pd.read_csv(INPUT_FILE)

print(f"\nRecords loaded: {len(data)}")

# Validate required columns
required_columns = [
    "location_id", "city", "location_type", "cluster_id"
]

missing_columns = [
    col for col in required_columns if col not in data.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

if data[required_columns].isnull().any().any():
    raise ValueError("Missing values found in required columns.")

if data["location_id"].duplicated().any():
    raise ValueError("Duplicate location IDs found.")

valid_types = {"Existing Store", "Candidate Location"}

if not set(data["location_type"].unique()).issubset(valid_types):
    raise ValueError("Unexpected location type found.")

if not pd.api.types.is_numeric_dtype(data["cluster_id"]):
    raise ValueError("Cluster IDs must be numeric.")

print("Data validation passed.")

# Count locations by city, cluster and type
summary = (
    data.groupby(["city", "cluster_id", "location_type"])
    .size()
    .unstack(fill_value=0)
    .reset_index()
)

# Ensure both columns exist
for column in valid_types:
    if column not in summary.columns:
        summary[column] = 0

summary = summary.rename(columns={
    "Existing Store": "existing_stores",
    "Candidate Location": "candidate_locations"
})

# Calculate total locations
summary["total_locations"] = (
    summary["existing_stores"] +
    summary["candidate_locations"]
)

# Calculate distribution percentages
summary["existing_store_percentage"] = (
    summary["existing_stores"] /
    summary["total_locations"] * 100
).round(2)

summary["candidate_percentage"] = (
    summary["candidate_locations"] /
    summary["total_locations"] * 100
).round(2)

# Calculate candidate-to-store ratio
summary["candidate_to_store_ratio"] = (
    summary["candidate_locations"] /
    summary["existing_stores"].replace(0, float("nan"))
).round(2)

# Describe cluster composition without assuming opportunity
def classify_cluster(row):
    if row["existing_stores"] == 0:
        return "Candidate Locations Only"
    elif row["candidate_locations"] == 0:
        return "Existing Stores Only"
    return "Both Location Types"

summary["cluster_composition"] = summary.apply(
    classify_cluster, axis=1
)

# Sort results
summary = summary.sort_values(
    ["city", "cluster_id"]
).reset_index(drop=True)

# Save results
summary.to_csv(OUTPUT_FILE, index=False)

print(f"\nClusters analysed: {len(summary)}")
print(f"Cities analysed: {summary['city'].nunique()}")

print("\nCLUSTER DISTRIBUTION SUMMARY")
print("-" * 65)

print(summary.to_string(index=False))

print(f"\nCSV saved: {OUTPUT_FILE}")

# Create grouped bar chart
summary["cluster_label"] = (
    summary["city"] + " - C" +
    summary["cluster_id"].astype(int).astype(str)
)

x = range(len(summary))
width = 0.38

fig, ax = plt.subplots(figsize=(15, 7))

ax.bar(
    [i - width / 2 for i in x],
    summary["existing_stores"],
    width,
    label="Existing Stores"
)

ax.bar(
    [i + width / 2 for i in x],
    summary["candidate_locations"],
    width,
    label="Candidate Locations"
)

ax.set_title("GeoPulse - Cluster Distribution Analysis")
ax.set_xlabel("City and Cluster")
ax.set_ylabel("Number of Locations")

ax.set_xticks(list(x))
ax.set_xticklabels(
    summary["cluster_label"],
    rotation=45,
    ha="right"
)

ax.legend()
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig(CHART_FILE, dpi=300, bbox_inches="tight")
plt.show()

print(f"\nChart saved: {CHART_FILE}")
print("\nCLUSTER DISTRIBUTION ANALYSIS COMPLETED")
