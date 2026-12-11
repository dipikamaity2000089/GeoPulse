from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ================================================================
# GEOPULSE - CITY-LEVEL RETAIL OPPORTUNITY ANALYSIS
# ================================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

recommendations_file = DATA_DIR / "store_location_recommendations.csv"
competitor_file = DATA_DIR / "competitor_proximity_analysis.csv"
cannibalization_file = DATA_DIR / "cannibalization_analysis.csv"
coverage_file = DATA_DIR / "retail_coverage_gap_analysis.csv"
clustering_file = DATA_DIR / "geographical_clustering_results.csv"


def load_data(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"Missing input file: {file_path.name}")

    return pd.read_csv(file_path)


def validate_candidate_data(dataframes):
    reference_ids = set(dataframes[0]["candidate_id"])

    for name, df in zip(
        ["Recommendations", "Competitor", "Cannibalization", "Coverage"],
        dataframes
    ):
        if df["candidate_id"].isnull().any():
            raise ValueError(f"{name}: missing candidate IDs.")

        if df["candidate_id"].duplicated().any():
            raise ValueError(f"{name}: duplicate candidate IDs.")

        if set(df["candidate_id"]) != reference_ids:
            raise ValueError(f"{name}: candidate IDs do not match.")

    print("Candidate data validation passed.")


def main():
    print("=" * 65)
    print("GEOPULSE - CITY-LEVEL RETAIL OPPORTUNITY ANALYSIS")
    print("=" * 65)

    print("\nLoading existing analysis datasets...")

    recommendations = load_data(recommendations_file)
    competitor = load_data(competitor_file)
    cannibalization = load_data(cannibalization_file)
    coverage = load_data(coverage_file)
    clustering = load_data(clustering_file)

    print(f"Recommendation records: {len(recommendations)}")
    print(f"Competitor records: {len(competitor)}")
    print(f"Cannibalization records: {len(cannibalization)}")
    print(f"Coverage records: {len(coverage)}")
    print(f"Geographical records: {len(clustering)}")

    # Validate candidate-level datasets
    validate_candidate_data([
        recommendations,
        competitor,
        cannibalization,
        coverage
    ])

    # Validate geographical dataset
    if clustering["location_id"].duplicated().any():
        raise ValueError("Duplicate geographical location IDs found.")

    if clustering[["city", "location_type"]].isnull().any().any():
        raise ValueError("Missing city or location type in clustering data.")

    # Combine candidate-level analysis results
    combined = recommendations[
        [
            "candidate_id",
            "city",
            "recommendation_score",
            "recommendation_category",
            "footfall_score",
            "competitor_opportunity_score",
            "rent_affordability_score"
        ]
    ].copy()

    combined = combined.merge(
        competitor[
            [
                "candidate_id",
                "nearest_competitor_distance_km",
                "competitors_within_catchment"
            ]
        ],
        on="candidate_id",
        how="inner",
        validate="one_to_one"
    )

    combined = combined.merge(
        cannibalization[
            ["candidate_id", "cannibalization_risk"]
        ],
        on="candidate_id",
        how="inner",
        validate="one_to_one"
    )

    combined = combined.merge(
        coverage[
            [
                "candidate_id",
                "coverage_status",
                "existing_stores_covering_candidate"
            ]
        ],
        on="candidate_id",
        how="inner",
        validate="one_to_one"
    )

    if len(combined) != len(recommendations):
        raise ValueError("Candidate data merge validation failed.")

    print("\nCombined candidate records:", len(combined))

    # Aggregate recommendation and analytical metrics by city
    city_summary = combined.groupby("city").agg(
        candidate_locations=("candidate_id", "count"),
        average_recommendation_score=("recommendation_score", "mean"),
        highest_recommendation_score=("recommendation_score", "max"),
        average_footfall_score=("footfall_score", "mean"),
        average_competitor_opportunity_score=(
            "competitor_opportunity_score", "mean"
        ),
        average_rent_affordability_score=(
            "rent_affordability_score", "mean"
        ),
        average_nearest_competitor_distance_km=(
            "nearest_competitor_distance_km", "mean"
        ),
        average_competitors_within_catchment=(
            "competitors_within_catchment", "mean"
        ),
        average_existing_stores_covering_candidate=(
            "existing_stores_covering_candidate", "mean"
        )
    )

    # Recommendation category distribution
    category_counts = pd.crosstab(
        combined["city"],
        combined["recommendation_category"]
    )

    for category in ["Excellent", "Good", "Moderate", "Low"]:
        if category not in category_counts.columns:
            category_counts[category] = 0

    category_counts = category_counts[
        ["Excellent", "Good", "Moderate", "Low"]
    ].add_prefix("recommendation_")

    # Cannibalization risk distribution
    risk_counts = pd.crosstab(
        combined["city"],
        combined["cannibalization_risk"]
    )

    for risk in ["Very High", "High", "Moderate", "Low"]:
        if risk not in risk_counts.columns:
            risk_counts[risk] = 0

    risk_counts = risk_counts[
        ["Very High", "High", "Moderate", "Low"]
    ].add_prefix("risk_")

    # Coverage status distribution
    coverage_counts = pd.crosstab(
        combined["city"],
        combined["coverage_status"]
    )

    for status in ["Covered", "Coverage Gap"]:
        if status not in coverage_counts.columns:
            coverage_counts[status] = 0

    coverage_counts = coverage_counts[
        ["Covered", "Coverage Gap"]
    ].rename(
        columns={
            "Covered": "covered_candidates",
            "Coverage Gap": "coverage_gap_candidates"
        }
    )

    # Count existing stores and candidates from clustering results
    clustering["location_type"] = (
        clustering["location_type"].astype(str).str.lower()
    )

    is_candidate = clustering["location_type"].str.contains("candidate")
    is_existing = (
        clustering["location_type"].str.contains("existing")
        | clustering["location_type"].str.contains("store")
    )

    if not (is_candidate | is_existing).all():
        raise ValueError("Unrecognised location type in clustering data.")

    clustering["location_group"] = "Other"
    clustering.loc[is_candidate, "location_group"] = "Candidate"
    clustering.loc[is_existing, "location_group"] = "Existing Store"

    location_counts = pd.crosstab(
        clustering["city"],
        clustering["location_group"]
    )

    for group in ["Existing Store", "Candidate"]:
        if group not in location_counts.columns:
            location_counts[group] = 0

    location_counts = location_counts[
        ["Existing Store", "Candidate"]
    ].rename(
        columns={
            "Existing Store": "existing_stores",
            "Candidate": "candidate_locations_from_clustering"
        }
    )

    # Combine city-level results
    city_summary = city_summary.join(category_counts)
    city_summary = city_summary.join(risk_counts)
    city_summary = city_summary.join(coverage_counts)
    city_summary = city_summary.join(location_counts)

    city_summary = city_summary.fillna(0)

    city_summary = city_summary.sort_values(
        "average_recommendation_score",
        ascending=False
    )

    city_summary = city_summary.round(2)

    # Save city-level CSV
    output_csv = DATA_DIR / "city_level_retail_opportunity_analysis.csv"
    city_summary.to_csv(output_csv, index=True)

    print("\nCITY-LEVEL ANALYSIS SUMMARY")
    print("-" * 65)
    print(city_summary.to_string())

    # Create comparison visualisation
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    # Average recommendation score by city
    city_summary["average_recommendation_score"].sort_values().plot(
        kind="barh",
        ax=axes[0]
    )

    axes[0].set_title("Average Recommendation Score by City")
    axes[0].set_xlabel("Average Recommendation Score")
    axes[0].set_ylabel("City")

    # Coverage and high cannibalization risk comparison
    comparison = city_summary[
        [
            "covered_candidates",
            "coverage_gap_candidates",
            "risk_Very High",
            "risk_High"
        ]
    ].rename(
        columns={
            "covered_candidates": "Covered",
            "coverage_gap_candidates": "Coverage Gaps",
            "risk_Very High": "Very High Risk",
            "risk_High": "High Risk"
        }
    )

    comparison.plot(
        kind="bar",
        ax=axes[1]
    )

    axes[1].set_title("Coverage and Cannibalization by City")
    axes[1].set_xlabel("City")
    axes[1].set_ylabel("Number of Candidate Locations")
    axes[1].tick_params(axis="x", rotation=30)
    axes[1].legend(title="Analysis Result")

    plt.suptitle("GeoPulse - City-Level Retail Opportunity Analysis")
    plt.tight_layout()

    output_png = DATA_DIR / "city_level_retail_opportunity_analysis.png"
    plt.savefig(output_png, dpi=300, bbox_inches="tight")
    plt.close()

    print("\nOUTPUT FILES")
    print("-" * 65)
    print(f"CSV: {output_csv}")
    print(f"Chart: {output_png}")

    print("\nCity-level analysis completed successfully.")


if __name__ == "__main__":
    main()
