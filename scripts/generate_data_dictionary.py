
from pathlib import Path
import pandas as pd
from datetime import datetime

# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("GEOPULSE - DATA DICTIONARY GENERATOR")
print("=" * 65)

print(f"\nProject directory: {PROJECT_ROOT}")
print(f"Processed data directory: {PROCESSED_DIR}")
print(f"Report directory: {REPORT_DIR}")


# ============================================================
# 2. DATASET DESCRIPTIONS
# ============================================================

DATASET_DESCRIPTIONS = {
    "store_locations.csv": "Existing retail store locations and their attributes.",
    "candidate_locations.csv": "Proposed locations evaluated for potential new stores.",
    "competitor_locations.csv": "Competitor store locations and category information.",
    "footfall_observations.csv": "Observed visitor counts associated with stores and timestamps.",
    "hourly_footfall_summary.csv": "Aggregated footfall information by hour.",
    "store_footfall_by_hour.csv": "Store-level footfall summaries for different hours.",
    "store_location_recommendations.csv": "Weighted recommendation scores and categories for candidate locations.",
    "cannibalization_analysis.csv": "Analysis of overlap between candidate locations and existing stores.",
    "competitor_proximity_analysis.csv": "Competitor distance and catchment analysis for candidate locations.",
    "retail_coverage_gap_analysis.csv": "Analysis of existing retail coverage around candidate locations.",
    "geographical_clustering_results.csv": "Geographical cluster assignments for existing and candidate locations.",
    "cluster_distribution_analysis.csv": "Distribution of stores and candidates across geographical clusters.",
    "city_level_retail_opportunity_analysis.csv": "Aggregated retail opportunity metrics for each city.",
    "what_if_simulation_results.csv": "Results of simulated changes to candidate recommendation scores.",
}


# ============================================================
# 3. DISCOVER PROCESSED CSV FILES
# ============================================================

csv_files = sorted(PROCESSED_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError(
        f"No CSV files found in {PROCESSED_DIR}"
    )

print(f"\nCSV datasets discovered: {len(csv_files)}")


# ============================================================
# 4. INITIALIZE DATA DICTIONARY
# ============================================================

dictionary_entries = []

print("\nANALYSING DATASETS")
print("-" * 65)

for file_path in csv_files:
    df = pd.read_csv(file_path)

    dataset_name = file_path.name

    dataset_info = {
        "dataset": dataset_name,
        "description": DATASET_DESCRIPTIONS.get(
            dataset_name,
            "Processed GeoPulse dataset."
        ),
        "records": len(df),
        "columns": len(df.columns),
    }

    dictionary_entries.append({
        "dataset": dataset_name,
        "description": dataset_info["description"],
        "records": dataset_info["records"],
        "columns": dataset_info["columns"],
        "dataframe": df,
    })

    print(
        f"[ANALYSED] {dataset_name}: "
        f"{len(df)} records, {len(df.columns)} columns"
    )


print("\nDataset analysis completed.")

# ============================================================
# 5. ANALYSE COLUMN-LEVEL METADATA
# ============================================================

column_metadata = []

print("\nCOLUMN-LEVEL DATA ANALYSIS")
print("-" * 65)

for entry in dictionary_entries:
    df = entry["dataframe"]

    for column in df.columns:
        column_info = {
            "dataset": entry["dataset"],
            "column": column,
            "data_type": str(df[column].dtype),
            "missing_values": int(df[column].isna().sum()),
            "unique_values": int(df[column].nunique()),
        }

        column_metadata.append(column_info)

        print(
            f"{entry['dataset']} | {column} | "
            f"Type: {column_info['data_type']} | "
            f"Missing: {column_info['missing_values']} | "
            f"Unique: {column_info['unique_values']}"
        )

print(f"\nTotal columns documented: {len(column_metadata)}")

# ============================================================
# 6. GENERATE MARKDOWN DATA DICTIONARY
# ============================================================

report_lines = [
    "# GeoPulse - Data Dictionary",
    "",
    f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    "",
    "## Overview",
    "",
    f"- Total datasets documented: {len(dictionary_entries)}",
    f"- Total columns documented: {len(column_metadata)}",
    f"- Total records across datasets: "
    f"{sum(entry['records'] for entry in dictionary_entries)}",
    "",
    "This document describes the processed datasets used in the GeoPulse project.",
    "",
]

for entry in dictionary_entries:
    report_lines.extend([
        f"## {entry['dataset']}",
        "",
        f"**Description:** {entry['description']}",
        "",
        f"- Records: {entry['records']}",
        f"- Columns: {entry['columns']}",
        "",
        "| Column | Data Type | Missing Values | Unique Values |",
        "|---|---|---:|---:|",
    ])

    dataset_columns = [
        item for item in column_metadata
        if item["dataset"] == entry["dataset"]
    ]

    for item in dataset_columns:
        report_lines.append(
            f"| {item['column']} "
            f"| {item['data_type']} "
            f"| {item['missing_values']} "
            f"| {item['unique_values']} |"
        )

    report_lines.append("")

report_lines.extend([
    "---",
    "",
    "*Automatically generated from GeoPulse processed CSV datasets.*",
])

report_content = "\n".join(report_lines)

report_path = REPORT_DIR / "geopulse_data_dictionary.md"

report_path.write_text(
    report_content,
    encoding="utf-8"
)

print("\nDATA DICTIONARY GENERATION")
print("-" * 65)
print(f"[SUCCESS] Report saved: {report_path}")
print(f"Report size: {len(report_content)} characters")
print("\nDATA DICTIONARY SUMMARY")
print("-" * 65)
print(f"Datasets documented: {len(dictionary_entries)}")
print(f"Columns documented: {len(column_metadata)}")
print(
    "Total records documented: "
    f"{sum(entry['records'] for entry in dictionary_entries)}"
)
print("\nData dictionary generated successfully.")
print("=" * 65)