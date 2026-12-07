import pandas as pd
import numpy as np
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input files
CANDIDATE_FILE = BASE_DIR / "data" / "processed" / "candidate_locations.csv"
COMPETITOR_FILE = BASE_DIR / "data" / "processed" / "competitor_proximity_analysis.csv"
CANNIBALIZATION_FILE = BASE_DIR / "data" / "processed" / "cannibalization_analysis.csv"
FOOTFALL_FILE = BASE_DIR / "data" / "processed" / "hourly_footfall_summary.csv"
RECOMMENDATION_FILE = BASE_DIR / "data" / "processed" / "store_location_recommendations.csv"

# Output directory
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Simulation output
OUTPUT_FILE = OUTPUT_DIR / "what_if_simulation_results.csv"

# Recommendation weights
WEIGHTS = {
    "footfall": 0.35,
    "competitor": 0.25,
    "cannibalization": 0.25,
    "rent": 0.15
}

def load_simulator_data():
    print("Loading datasets for What-If Location Simulator...")

    candidates = pd.read_csv(CANDIDATE_FILE)
    competitors = pd.read_csv(COMPETITOR_FILE)
    cannibalization = pd.read_csv(CANNIBALIZATION_FILE)
    footfall = pd.read_csv(FOOTFALL_FILE)
    recommendations = pd.read_csv(RECOMMENDATION_FILE)

    # Validate candidate records
    if len(candidates) != 25:
        raise ValueError("Unexpected candidate dataset size.")

    if candidates["candidate_id"].duplicated().any():
        raise ValueError("Duplicate candidate IDs found.")

    # Validate matching candidate IDs
    candidate_ids = set(candidates["candidate_id"])

    for name, dataset in [
        ("Competitor", competitors),
        ("Cannibalization", cannibalization),
        ("Recommendation", recommendations)
    ]:
        if set(dataset["candidate_id"]) != candidate_ids:
            raise ValueError(
                f"{name} candidate IDs do not match."
            )

    # Validate required columns
    required_columns = {
        "candidates": [
            "candidate_id", "candidate_name", "city",
            "estimated_rent_index"
        ],
        "competitors": [
            "candidate_id", "nearest_competitor_distance_km",
            "competitors_within_catchment",
            "same_category_competitors"
        ],
        "cannibalization": [
            "candidate_id", "overlap_percentage"
        ],
        "footfall": ["city", "date", "hour", "total_visitors"],
        "recommendations": [
            "candidate_id", "recommendation_score",
            "recommendation_category"
        ]
    }

    datasets = {
        "candidates": candidates,
        "competitors": competitors,
        "cannibalization": cannibalization,
        "footfall": footfall,
        "recommendations": recommendations
    }

    for name, columns in required_columns.items():
        missing = set(columns) - set(datasets[name].columns)

        if missing:
            raise ValueError(
                f"Missing columns in {name}: {missing}"
            )

    print(f"Candidate locations loaded: {len(candidates)}")
    print(f"Competitor records loaded: {len(competitors)}")
    print(f"Cannibalization records loaded: {len(cannibalization)}")
    print(f"Footfall records loaded: {len(footfall)}")
    print(f"Original recommendations loaded: {len(recommendations)}")

    return (
        candidates,
        competitors,
        cannibalization,
        footfall,
        recommendations
    )

def prepare_simulation_data(recommendations):
    print("\nPreparing candidate locations for simulation...")

    required_score_columns = [
        "recommendation_rank",
        "footfall_score",
        "competitor_opportunity_score",
        "cannibalization_score",
        "rent_affordability_score",
        "recommendation_score"
    ]

    missing = set(required_score_columns) - set(recommendations.columns)

    if missing:
        raise ValueError(
            f"Missing recommendation score columns: {missing}"
        )

    # Convert scores to numeric values
    for column in required_score_columns:
        recommendations[column] = pd.to_numeric(
            recommendations[column],
            errors="coerce"
        )

        if recommendations[column].isna().any():
            raise ValueError(
                f"Invalid values found in {column}."
            )

        if not recommendations[column].between(0, 100).all():
            raise ValueError(
                f"Scores in {column} must be between 0 and 100."
            )

    # Keep candidates in their original recommendation order
    simulation_data = recommendations.sort_values(
        "recommendation_rank"
    ).reset_index(drop=True)

    print(f"Candidates ready for simulation: {len(simulation_data)}")

    return simulation_data

def classify_recommendation(score):
    if score >= 80:
        return "Excellent"
    elif score >= 65:
        return "Good"
    elif score >= 50:
        return "Moderate"
    else:
        return "Low"


def get_adjusted_score(factor_name, original_score):
    while True:
        user_input = input(
            f"{factor_name} (Original: {original_score:.2f}, "
            "Enter new score 0-100 or press Enter to keep): "
        ).strip()

        if user_input == "":
            return original_score

        try:
            adjusted_score = float(user_input)

            if not np.isfinite(adjusted_score):
                print("Please enter a valid finite number.")
                continue

            if 0 <= adjusted_score <= 100:
                return adjusted_score

            print("Score must be between 0 and 100.")

        except ValueError:
            print("Please enter a valid number.")

def run_simulation(simulation_data):
    print("\nAVAILABLE CANDIDATE LOCATIONS")
    print("-" * 60)

    print(
        simulation_data[
            ["candidate_id", "candidate_name", "city",
             "recommendation_score", "recommendation_category"]
        ].to_string(index=False)
    )

    # Select candidate
    while True:
        candidate_id = input(
            "\nEnter Candidate ID to simulate (e.g. CA007): "
        ).strip().upper()

        selected = simulation_data[
            simulation_data["candidate_id"] == candidate_id
        ]

        if not selected.empty:
            candidate = selected.iloc[0]
            break

        print("Invalid Candidate ID. Please try again.")

    print("\nSELECTED LOCATION")
    print("-" * 60)
    print(f"Candidate: {candidate['candidate_name']}")
    print(f"City: {candidate['city']}")
    print(
        f"Original Score: "
        f"{candidate['recommendation_score']:.2f}"
    )
    print(
        f"Original Category: "
        f"{candidate['recommendation_category']}"
    )

    print("\nADJUST SIMULATION SCORES")
    print("-" * 60)

    # Adjust individual component scores
    footfall_score = get_adjusted_score(
        "Footfall Demand Score",
        candidate["footfall_score"]
    )

    competitor_score = get_adjusted_score(
        "Competitor Opportunity Score",
        candidate["competitor_opportunity_score"]
    )

    cannibalization_score = get_adjusted_score(
        "Cannibalization Suitability Score",
        candidate["cannibalization_score"]
    )

    rent_score = get_adjusted_score(
        "Rent Affordability Score",
        candidate["rent_affordability_score"]
    )

    # Calculate simulated weighted score
    simulated_score = (
        footfall_score * WEIGHTS["footfall"]
        + competitor_score * WEIGHTS["competitor"]
        + cannibalization_score * WEIGHTS["cannibalization"]
        + rent_score * WEIGHTS["rent"]
    )

    simulated_category = classify_recommendation(
        simulated_score
    )

    # Prepare simulation result
    result = {
        "candidate_id": candidate["candidate_id"],
        "candidate_name": candidate["candidate_name"],
        "city": candidate["city"],
        "original_score": candidate["recommendation_score"],
        "simulated_score": round(simulated_score, 2),
        "score_difference": round(
            simulated_score - candidate["recommendation_score"], 2
        ),
        "original_category": candidate["recommendation_category"],
        "simulated_category": simulated_category,
        "footfall_score": round(footfall_score, 2),
        "competitor_opportunity_score": round(competitor_score, 2),
        "cannibalization_score": round(cannibalization_score, 2),
        "rent_affordability_score": round(rent_score, 2)
    }

    return result

def display_and_save_result(result):
    print("\n" + "=" * 65)
    print("GEOPULSE - WHAT-IF SIMULATION RESULTS")
    print("=" * 65)

    print(f"Candidate: {result['candidate_name']}")
    print(f"City: {result['city']}")

    print("\nRESULT COMPARISON")
    print("-" * 65)

    print(f"Original Score:   {result['original_score']:.2f}")
    print(f"Simulated Score:  {result['simulated_score']:.2f}")
    print(f"Score Difference: {result['score_difference']:+.2f}")

    print(f"\nOriginal Category:  {result['original_category']}")
    print(f"Simulated Category: {result['simulated_category']}")

    # Save simulation result
    result_df = pd.DataFrame([result])

    if OUTPUT_FILE.exists():
        result_df.to_csv(
            OUTPUT_FILE,
            mode="a",
            header=False,
            index=False
        )
    else:
        result_df.to_csv(OUTPUT_FILE, index=False)

    print(f"\nSimulation saved to: {OUTPUT_FILE}")

    # Visualize original and simulated scores
    import matplotlib.pyplot as plt

    plt.figure(figsize=(8, 5))

    plt.bar(
        ["Original Score", "Simulated Score"],
        [result["original_score"], result["simulated_score"]]
    )

    plt.ylim(0, 100)
    plt.ylabel("Recommendation Score")
    plt.title(f"What-If Simulation - {result['candidate_id']}")
    plt.tight_layout()
    plt.show()

def main():
    print("=" * 65)
    print("GEOPULSE - WHAT-IF LOCATION SIMULATOR")
    print("=" * 65)

    # Load datasets
    (
        candidates,
        competitors,
        cannibalization,
        footfall,
        recommendations
    ) = load_simulator_data()

    # Prepare simulation data
    simulation_data = prepare_simulation_data(
        recommendations
    )

    # Run simulation
    result = run_simulation(simulation_data)

    # Display and save results
    display_and_save_result(result)


if __name__ == "__main__":
    main()
