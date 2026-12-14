from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# Validation report
errors = []
warnings = []

print("=" * 65)
print("GEOPULSE - ANALYSIS OUTPUT VALIDATION")
print("=" * 65)

print(f"\nProcessed data directory: {PROCESSED_DIR}")
# Required analysis output files and their columns
REQUIRED_COLUMNS = {
    "store_location_recommendations.csv": [
        "candidate_id",
        "recommendation_rank",
        "recommendation_score",
        "recommendation_category",
    ],
    "competitor_proximity_analysis.csv": [
        "candidate_id",
        "nearest_competitor_distance_km",
        "competitors_within_catchment",
    ],
    "cannibalization_analysis.csv": [
        "candidate_id",
        "cannibalization_risk",
        "overlapping_store_count",
    ],
    "retail_coverage_gap_analysis.csv": [
        "candidate_id",
        "coverage_status",
        "existing_stores_covering_candidate",
    ],
    "geographical_clustering_results.csv": [
        "location_id",
        "city",
        "location_type",
        "cluster_id",
    ],
    "cluster_distribution_analysis.csv": [
        "city",
        "cluster_id",
        "candidate_locations",
        "existing_stores",
        "total_locations",
    ],
    "city_level_retail_opportunity_analysis.csv": [
        "city",
        "candidate_locations",
        "average_recommendation_score",
        "covered_candidates",
        "coverage_gap_candidates",
    ],
    "what_if_simulation_results.csv": [
        "candidate_id",
        "original_score",
        "simulated_score",
        "score_difference",
    ],
}
# Check required files and columns
loaded_data = {}

print("\nCHECKING REQUIRED OUTPUT FILES")
print("-" * 65)

for filename, required_columns in REQUIRED_COLUMNS.items():
    file_path = PROCESSED_DIR / filename

    if not file_path.exists():
        errors.append(f"Missing file: {filename}")
        print(f"[FAIL] {filename} - File not found")
        continue

    try:
        df = pd.read_csv(file_path)
        loaded_data[filename] = df

        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            errors.append(
                f"{filename} is missing columns: {missing_columns}"
            )
            print(f"[FAIL] {filename} - Missing columns: {missing_columns}")
        else:
            print(
                f"[PASS] {filename} - "
                f"{len(df)} rows, all required columns present"
            )

    except Exception as error:
        errors.append(f"Could not read {filename}: {error}")
        print(f"[FAIL] {filename} - Could not read CSV")
        # Check candidate ID consistency
print("\nCHECKING CANDIDATE ID CONSISTENCY")
print("-" * 65)

candidate_files = [
    "store_location_recommendations.csv",
    "competitor_proximity_analysis.csv",
    "cannibalization_analysis.csv",
    "retail_coverage_gap_analysis.csv",
]

candidate_id_sets = {}

for filename in candidate_files:
    if filename not in loaded_data:
        continue

    df = loaded_data[filename]

    if df["candidate_id"].isnull().any():
        errors.append(f"{filename} contains missing candidate IDs")
        print(f"[FAIL] {filename} - Missing candidate IDs")
        continue

    if df["candidate_id"].duplicated().any():
        errors.append(f"{filename} contains duplicate candidate IDs")
        print(f"[FAIL] {filename} - Duplicate candidate IDs")
        continue

    candidate_id_sets[filename] = set(df["candidate_id"])

    print(f"[PASS] {filename} - {len(df)} unique candidate IDs")


if candidate_id_sets:
    reference_file = candidate_files[0]

    if reference_file in candidate_id_sets:
        reference_ids = candidate_id_sets[reference_file]

        for filename, candidate_ids in candidate_id_sets.items():
            if candidate_ids != reference_ids:
                errors.append(
                    f"Candidate IDs do not match between "
                    f"{reference_file} and {filename}"
                )
                print(f"[FAIL] Candidate IDs mismatch in {filename}")
            else:
                print(f"[PASS] Candidate IDs match in {filename}")
                # Validate store recommendations
print("\nCHECKING STORE RECOMMENDATIONS")
print("-" * 65)

filename = "store_location_recommendations.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    score_columns = [
        "recommendation_score",
        "footfall_score",
        "competitor_opportunity_score",
        "cannibalization_score",
        "rent_affordability_score",
    ]

    for column in score_columns:
        if column in df.columns:
            scores = pd.to_numeric(df[column], errors="coerce")

            if scores.isnull().any() or not scores.between(0, 100).all():
                errors.append(
                    f"{filename}: Invalid values in {column}"
                )
                print(f"[FAIL] {column} - Invalid scores")
            else:
                print(f"[PASS] {column} - All scores between 0 and 100")

    expected_categories = {
        "Excellent": lambda score: score >= 80,
        "Good": lambda score: 65 <= score < 80,
        "Moderate": lambda score: 50 <= score < 65,
        "Low": lambda score: score < 50,
    }

    for _, row in df.iterrows():
        score = row["recommendation_score"]
        category = row["recommendation_category"]

        if pd.isna(score) or pd.isna(category):
            errors.append("Recommendation contains a missing score or category")
            continue

        if category not in expected_categories:
            errors.append(f"Invalid recommendation category: {category}")
        elif not expected_categories[category](score):
            errors.append(
                f"Incorrect category for candidate {row['candidate_id']}"
            )

    if not any("recommendation" in error.lower() for error in errors):
        print("[PASS] Recommendation categories match their score thresholds")
        # Validate cannibalization results
print("\nCHECKING CANNIBALIZATION RESULTS")
print("-" * 65)

filename = "cannibalization_analysis.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    valid_risks = {"Very High", "High", "Moderate", "Low"}
    actual_risks = set(df["cannibalization_risk"].dropna())

    if df["cannibalization_risk"].isnull().any():
        errors.append("Cannibalization results contain missing risk categories")
        print("[FAIL] Missing cannibalization risk categories")
    elif not actual_risks.issubset(valid_risks):
        errors.append(f"Invalid cannibalization risk categories: {actual_risks}")
        print("[FAIL] Invalid cannibalization risk categories")
    else:
        print("[PASS] Cannibalization risk categories are valid")


# Validate retail coverage results
print("\nCHECKING RETAIL COVERAGE RESULTS")
print("-" * 65)

filename = "retail_coverage_gap_analysis.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    valid_statuses = {"Covered", "Coverage Gap"}
    actual_statuses = set(df["coverage_status"].dropna())

    if df["coverage_status"].isnull().any():
        errors.append("Coverage results contain missing statuses")
        print("[FAIL] Missing coverage statuses")
    elif not actual_statuses.issubset(valid_statuses):
        errors.append(f"Invalid coverage statuses: {actual_statuses}")
        print("[FAIL] Invalid coverage statuses")
    else:
        print("[PASS] Retail coverage statuses are valid")
        # Validate geographical clustering
print("\nCHECKING GEOGRAPHICAL CLUSTERING")
print("-" * 65)

filename = "geographical_clustering_results.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    if df["location_id"].isnull().any():
        errors.append("Clustering results contain missing location IDs")
        print("[FAIL] Missing location IDs")
    elif df["location_id"].duplicated().any():
        errors.append("Clustering results contain duplicate location IDs")
        print("[FAIL] Duplicate location IDs")
    else:
        print(f"[PASS] {df['location_id'].nunique()} unique locations")

    expected_types = {"Existing Store", "Candidate Location"}
    actual_types = set(df["location_type"].dropna())

    if not actual_types.issubset(expected_types):
        errors.append(f"Invalid clustering location types: {actual_types}")
        print("[FAIL] Invalid location types")
    else:
        print("[PASS] Clustering location types are valid")

    if df["cluster_id"].isnull().any():
        errors.append("Clustering results contain missing cluster IDs")
        print("[FAIL] Missing cluster IDs")
    else:
        clusters_per_city = df.groupby("city")["cluster_id"].nunique()

        if not clusters_per_city.eq(3).all():
            errors.append("Expected three clusters per city")
            print("[FAIL] Cluster count is not three in every city")
        else:
            print("[PASS] Three clusters found in each city")
            # Validate cluster distribution summary
print("\nCHECKING CLUSTER DISTRIBUTION")
print("-" * 65)

filename = "cluster_distribution_analysis.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    calculated_total = (
        df["candidate_locations"] + df["existing_stores"]
    )

    if not calculated_total.equals(df["total_locations"]):
        errors.append("Cluster distribution totals are inconsistent")
        print("[FAIL] Cluster location totals do not match")
    else:
        print("[PASS] Cluster location totals are consistent")

    if df.duplicated(subset=["city", "cluster_id"]).any():
        errors.append("Duplicate city and cluster combinations found")
        print("[FAIL] Duplicate city-cluster combinations")
    else:
        print(f"[PASS] {len(df)} unique city-cluster combinations")

    if len(df) != 15:
        errors.append("Expected 15 city-cluster combinations")
        print("[FAIL] Expected 15 combinations")
        # Validate city-level retail opportunity analysis
print("\nCHECKING CITY-LEVEL OPPORTUNITY ANALYSIS")
print("-" * 65)

filename = "city_level_retail_opportunity_analysis.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    if df["city"].isnull().any():
        errors.append("City-level analysis contains missing city names")
        print("[FAIL] Missing city names")
    elif df["city"].duplicated().any():
        errors.append("Duplicate cities found in city-level analysis")
        print("[FAIL] Duplicate city records")
    else:
        print(f"[PASS] {df['city'].nunique()} unique cities")

    if len(df) != 5:
        errors.append("Expected five cities in city-level analysis")
        print("[FAIL] Expected five city records")
    else:
        print("[PASS] All five cities are represented")

    if df["candidate_locations"].sum() != 25:
        errors.append("City-level candidate total does not equal 25")
        print("[FAIL] Candidate location total is inconsistent")
    else:
        print("[PASS] Total candidate locations = 25")

    score_column = "average_recommendation_score"
    scores = pd.to_numeric(df[score_column], errors="coerce")

    if scores.isnull().any() or not scores.between(0, 100).all():
        errors.append("Invalid city-level average recommendation scores")
        print("[FAIL] Invalid average recommendation scores")
    else:
        print("[PASS] City-level average scores are valid")
        # Validate What-If simulation results
print("\nCHECKING WHAT-IF SIMULATION RESULTS")
print("-" * 65)

filename = "what_if_simulation_results.csv"

if filename in loaded_data:
    df = loaded_data[filename]

    score_columns = [
        "original_score",
        "simulated_score",
        "footfall_score",
        "competitor_opportunity_score",
        "cannibalization_score",
        "rent_affordability_score",
    ]

    for column in score_columns:
        if column in df.columns:
            scores = pd.to_numeric(df[column], errors="coerce")

            if scores.isnull().any() or not scores.between(0, 100).all():
                errors.append(
                    f"What-If simulation contains invalid values in {column}"
                )
                print(f"[FAIL] {column} - Invalid scores")
            else:
                print(f"[PASS] {column} - Scores are within 0-100")

    expected_difference = df["simulated_score"] - df["original_score"]
    actual_difference = pd.to_numeric(
        df["score_difference"], errors="coerce"
    )

    if (
        actual_difference.isnull().any()
        or not (expected_difference - actual_difference).abs().le(0.01).all()
    ):
        errors.append("What-If score differences are inconsistent")
        print("[FAIL] Score differences do not match")
    else:
        print("[PASS] Score differences are consistent")
        # Final validation report
print("\n" + "=" * 65)
print("FINAL VALIDATION REPORT")
print("=" * 65)

if errors:
    print(f"\nValidation completed with {len(errors)} error(s):")

    for error in errors:
        print(f"[FAIL] {error}")

    print("\nRESULT: VALIDATION FAILED")
    raise SystemExit(1)

else:
    print("\nAll analysis output validations passed!")
    print("RESULT: VALIDATION SUCCESSFUL")

print("=" * 65)