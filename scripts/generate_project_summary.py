
from pathlib import Path
from datetime import datetime

import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("GEOPULSE - PROJECT SUMMARY REPORT GENERATOR")
print("=" * 65)

print(f"\nProject directory: {PROJECT_ROOT}")
print(f"Processed data directory: {PROCESSED_DIR}")
print(f"Report directory: {REPORT_DIR}")


# ============================================================
# 2. INPUT DATA FILES
# ============================================================

DATA_FILES = {
    "stores": "store_locations.csv",
    "candidates": "candidate_locations.csv",
    "competitors": "competitor_locations.csv",
    "footfall": "footfall_observations.csv",
    "recommendations": "store_location_recommendations.csv",
    "cannibalization": "cannibalization_analysis.csv",
    "competitor_proximity": "competitor_proximity_analysis.csv",
    "coverage": "retail_coverage_gap_analysis.csv",
    "clustering": "geographical_clustering_results.csv",
    "cluster_distribution": "cluster_distribution_analysis.csv",
    "city_opportunities": "city_level_retail_opportunity_analysis.csv",
    "what_if": "what_if_simulation_results.csv",
}


# ============================================================
# 3. LOAD DATASETS
# ============================================================

datasets = {}

print("\nLOADING PROJECT DATA")
print("-" * 65)

for name, filename in DATA_FILES.items():
    file_path = PROCESSED_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required dataset not found: {file_path}"
        )

    datasets[name] = pd.read_csv(file_path)

    print(
        f"[LOADED] {filename}: "
        f"{len(datasets[name])} records"
    )


# ============================================================
# 4. PROJECT OVERVIEW
# ============================================================

stores_df = datasets["stores"]
candidates_df = datasets["candidates"]
competitors_df = datasets["competitors"]
footfall_df = datasets["footfall"]

project_metrics = {
    "cities_analysed": candidates_df["city"].nunique(),
    "existing_stores": len(stores_df),
    "candidate_locations": len(candidates_df),
    "competitor_locations": len(competitors_df),
    "footfall_observations": len(footfall_df),
    "total_footfall_visitors": int(
        footfall_df["visitor_count"].sum()
    ),
}

print("\nPROJECT OVERVIEW")
print("-" * 65)

for metric, value in project_metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value}")


# ============================================================
# 5. STORE RECOMMENDATION INSIGHTS
# ============================================================

recommendations_df = datasets["recommendations"]

recommendation_distribution = (
    recommendations_df["recommendation_category"]
    .value_counts()
    .to_dict()
)

top_recommendations = (
    recommendations_df
    .sort_values(
        "recommendation_score",
        ascending=False
    )
    .head(5)
)

recommendation_metrics = {
    "average_recommendation_score": round(
        recommendations_df["recommendation_score"].mean(),
        2
    ),
    "excellent_recommendations": recommendation_distribution.get(
        "Excellent", 0
    ),
    "good_recommendations": recommendation_distribution.get(
        "Good", 0
    ),
    "moderate_recommendations": recommendation_distribution.get(
        "Moderate", 0
    ),
    "low_recommendations": recommendation_distribution.get(
        "Low", 0
    ),
}

print("\nSTORE RECOMMENDATION INSIGHTS")
print("-" * 65)

for metric, value in recommendation_metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value}")

print("\nTOP 5 RECOMMENDED LOCATIONS")

for _, row in top_recommendations.iterrows():
    print(
        f"{row['candidate_id']} - {row['city']} - "
        f"Score: {row['recommendation_score']:.2f} - "
        f"{row['recommendation_category']}"
    )


# ============================================================
# 6. CANNIBALIZATION AND RETAIL COVERAGE
# ============================================================

cannibalization_df = datasets["cannibalization"]
coverage_df = datasets["coverage"]

cannibalization_distribution = (
    cannibalization_df["cannibalization_risk"]
    .value_counts()
    .to_dict()
)

coverage_distribution = (
    coverage_df["coverage_status"]
    .value_counts()
    .to_dict()
)

analysis_metrics = {
    "very_high_cannibalization_risk": (
        cannibalization_distribution.get("Very High", 0)
    ),
    "high_cannibalization_risk": (
        cannibalization_distribution.get("High", 0)
    ),
    "moderate_cannibalization_risk": (
        cannibalization_distribution.get("Moderate", 0)
    ),
    "low_cannibalization_risk": (
        cannibalization_distribution.get("Low", 0)
    ),
    "covered_candidates": coverage_distribution.get("Covered", 0),
    "coverage_gap_candidates": coverage_distribution.get(
        "Coverage Gap", 0
    ),
}

print("\nCANNIBALIZATION AND RETAIL COVERAGE")
print("-" * 65)

for metric, value in analysis_metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value}")


# ============================================================
# 7. COMPETITOR PROXIMITY ANALYSIS
# ============================================================

proximity_df = datasets["competitor_proximity"]

proximity_metrics = {
    "candidates_analysed": len(proximity_df),
    "average_nearest_competitor_distance_km": round(
        proximity_df["nearest_competitor_distance_km"].mean(),
        3
    ),
    "average_competitors_within_catchment": round(
        proximity_df["competitors_within_catchment"].mean(),
        2
    ),
    "average_same_category_competitors": round(
        proximity_df["same_category_competitors"].mean(),
        2
    ),
}

print("\nCOMPETITOR PROXIMITY ANALYSIS")
print("-" * 65)

for metric, value in proximity_metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value}")


# ============================================================
# 8. GEOGRAPHICAL CLUSTERING ANALYSIS
# ============================================================

clustering_df = datasets["clustering"]
cluster_distribution_df = datasets["cluster_distribution"]

clusters_per_city = (
    clustering_df.groupby("city")["cluster_id"]
    .nunique()
)

clustering_metrics = {
    "locations_clustered": clustering_df["location_id"].nunique(),
    "cities_analysed": clustering_df["city"].nunique(),
    "total_city_cluster_groups": (
        clustering_df[["city", "cluster_id"]]
        .drop_duplicates()
        .shape[0]
    ),
    "average_clusters_per_city": round(
        clusters_per_city.mean(),
        2
    ),
    "cluster_distribution_records": len(cluster_distribution_df),
    "total_locations_in_cluster_distribution": int(
        cluster_distribution_df["total_locations"].sum()
    ),
}

print("\nGEOGRAPHICAL CLUSTERING ANALYSIS")
print("-" * 65)

for metric, value in clustering_metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value}")


# ============================================================
# 9. CITY-LEVEL RETAIL OPPORTUNITY
# ============================================================

city_df = datasets["city_opportunities"]

city_summary = city_df[
    [
        "city",
        "candidate_locations",
        "average_recommendation_score",
        "covered_candidates",
        "coverage_gap_candidates",
    ]
].sort_values(
    "average_recommendation_score",
    ascending=False
)

print("\nCITY-LEVEL RETAIL OPPORTUNITY")
print("-" * 65)

for _, row in city_summary.iterrows():
    print(
        f"{row['city']}: "
        f"{row['candidate_locations']} candidates, "
        f"Average score: {row['average_recommendation_score']:.2f}, "
        f"Covered: {row['covered_candidates']}, "
        f"Coverage gaps: {row['coverage_gap_candidates']}"
    )


# ============================================================
# 10. WHAT-IF SIMULATION INSIGHTS
# ============================================================

what_if_df = datasets["what_if"]

simulation_metrics = {
    "simulations_performed": len(what_if_df),
    "average_original_score": round(
        what_if_df["original_score"].mean(), 2
    ),
    "average_simulated_score": round(
        what_if_df["simulated_score"].mean(), 2
    ),
    "average_score_difference": round(
        what_if_df["score_difference"].mean(), 2
    ),
    "improved_simulations": int(
        (what_if_df["score_difference"] > 0).sum()
    ),
    "reduced_simulations": int(
        (what_if_df["score_difference"] < 0).sum()
    ),
}

print("\nWHAT-IF SIMULATION INSIGHTS")
print("-" * 65)

for metric, value in simulation_metrics.items():
    print(f"{metric.replace('_', ' ').title()}: {value}")


# ============================================================
# 11. GENERATE MARKDOWN REPORT
# ============================================================

report_lines = [
    "# GeoPulse - Project Summary Report",
    "",
    f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    "",
    "## 1. Project Overview",
    "",
]

for metric, value in project_metrics.items():
    report_lines.append(
        f"- **{metric.replace('_', ' ').title()}:** {value}"
    )

report_lines.extend([
    "",
    "## 2. Store Recommendation Insights",
    "",
])

for metric, value in recommendation_metrics.items():
    report_lines.append(
        f"- **{metric.replace('_', ' ').title()}:** {value}"
    )

report_lines.extend([
    "",
    "### Top 5 Recommended Locations",
    "",
    "| Candidate | City | Score | Category |",
    "|---|---|---:|---|",
])

for _, row in top_recommendations.iterrows():
    report_lines.append(
        f"| {row['candidate_id']} "
        f"| {row['city']} "
        f"| {row['recommendation_score']:.2f} "
        f"| {row['recommendation_category']} |"
    )

report_lines.extend([
    "",
    "## 3. Cannibalization and Retail Coverage",
    "",
])

for metric, value in analysis_metrics.items():
    report_lines.append(
        f"- **{metric.replace('_', ' ').title()}:** {value}"
    )

report_lines.extend([
    "",
    "## 4. Competitor Proximity",
    "",
])

for metric, value in proximity_metrics.items():
    report_lines.append(
        f"- **{metric.replace('_', ' ').title()}:** {value}"
    )

report_lines.extend([
    "",
    "## 5. Geographical Clustering",
    "",
])

for metric, value in clustering_metrics.items():
    report_lines.append(
        f"- **{metric.replace('_', ' ').title()}:** {value}"
    )

report_lines.extend([
    "",
    "## 6. City-Level Retail Opportunities",
    "",
    "| City | Candidates | Average Score | Covered | Coverage Gaps |",
    "|---|---:|---:|---:|---:|",
])

for _, row in city_summary.iterrows():
    report_lines.append(
        f"| {row['city']} "
        f"| {row['candidate_locations']} "
        f"| {row['average_recommendation_score']:.2f} "
        f"| {row['covered_candidates']} "
        f"| {row['coverage_gap_candidates']} |"
    )

report_lines.extend([
    "",
    "## 7. What-If Simulation",
    "",
])

for metric, value in simulation_metrics.items():
    report_lines.append(
        f"- **{metric.replace('_', ' ').title()}:** {value}"
    )

report_lines.extend([
    "",
    "---",
    "",
    "*This report was automatically generated using GeoPulse processed datasets.*",
])

report_content = "\n".join(report_lines)

report_path = REPORT_DIR / "geopulse_project_summary.md"

report_path.write_text(
    report_content,
    encoding="utf-8"
)


# ============================================================
# 12. FINAL STATUS
# ============================================================

print("\nREPORT GENERATION")
print("-" * 65)

print(f"[SUCCESS] Report saved: {report_path}")
print(f"Report size: {len(report_content)} characters")

print("\nProject summary report generated successfully.")
print("=" * 65)
