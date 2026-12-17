# GeoPulse: Hyper-Local Retail Mobility Analytics

## Project Overview

GeoPulse is a geospatial retail analytics project designed to help businesses make data-informed store location decisions. It analyses customer footfall, mobility patterns, competitor proximity, geographical distribution, and potential store cannibalization.

The project uses synthetic datasets across five cities to demonstrate retail location analysis and decision-support capabilities.

## Project Objectives

- Analyze visitor footfall and movement patterns across geographic areas.
- Identify high-traffic locations and time-based mobility trends.
- Evaluate competitor proximity and potential store cannibalization.
- Recommend promising retail locations using analytical scoring.
- Compare alternative locations through a What-If Location Simulator.
- Identify geographical clusters and retail coverage patterns.

## Key Features

1. **Smart Footfall Heatmap** – Visualizes visitor density and geographical footfall distribution.
2. **Store Cannibalization Detection** – Estimates potential traffic overlap between existing and proposed stores.
3. **Time-Based Mobility Analysis** – Examines footfall patterns across different hours and days.
4. **Smart Store Recommendation** – Ranks candidate locations using weighted analytical criteria.
5. **Competitor Proximity Analysis** – Evaluates nearby competitors and their distances from candidate locations.
6. **What-If Location Simulator** – Allows component scores to be adjusted to compare alternative location scenarios.

## Additional Analysis

- **Geographical Clustering:** Uses K-Means to group existing stores and candidate locations.
- **Cluster Distribution Analysis:** Examines the distribution of existing stores and candidate locations across clusters.
- **Retail Coverage Gap Analysis:** Evaluates candidate locations against existing store catchment areas.
- **City-Level Opportunity Analysis:** Compares retail opportunities across five cities.
- **Output Validation:** Checks the consistency and validity of generated analysis datasets.
- **Automated Reports:** Generates project summary and data dictionary reports.

## Dataset Information

The prototype uses synthetic data for five cities:

- Chennai
- Mumbai
- Bengaluru
- London
- Singapore

The raw datasets include:

| Dataset | Records |
|---|---:|
| Existing stores | 50 |
| Candidate locations | 25 |
| Competitors | 60 |
| Footfall observations | 9,800 |
| Mobility flows | 4,200 |
| Mobility zones | 30 |

The synthetic dataset covers October 1–14, 2026.

## Technologies Used

- **Python** – Main programming language
- **Pandas and NumPy** – Data processing and numerical analysis
- **GeoPandas, Shapely and PyProj** – Geospatial data processing
- **Scikit-learn** – K-Means clustering
- **Folium** – Interactive geographical visualization
- **Matplotlib** – Charts and plots
- **CSV and GeoJSON** – Data storage and exchange
- **Git and GitHub** – Version control and collaboration

## Key Project Insights

- Analyzed 25 candidate retail locations across five cities.
- Identified 21 candidates with potential cannibalization overlap.
- Classified candidate locations into four cannibalization risk levels.
- Evaluated competitor proximity for all 25 candidates.
- Generated store recommendations using weighted scoring.
- Grouped 75 existing and candidate locations into 15 geographical clusters.
- Evaluated retail coverage for all 25 candidates.
- Compared average retail opportunity scores across five cities.

## Project Structure

```text
GeoPulse/
├── data/
│   ├── raw/
│   └── processed/
├── maps/
├── reports/
│   ├── geopulse_project_summary.md
│   └── geopulse_data_dictionary.md
├── scripts/
│   ├── analyze_cannibalization.py
│   ├── analyze_competitor_proximity.py
│   ├── analyze_footfall.py
│   ├── analyze_mobility.py
│   ├── generate_project_summary.py
│   ├── generate_data_dictionary.py
│   ├── validate_analysis_outputs.py
│   └── ...
├── visualizations/
└── README.md
```

## Running the Project

1. Clone the repository.
2. Navigate to the project directory.
3. Install the required Python libraries.
4. Run the analysis scripts from the project root.

Example:

```bash
python scripts/analyze_cannibalization.py
```

Individual scripts generate processed datasets, reports, maps, or visualizations depending on the analysis.

## Project Limitations

- The current prototype uses synthetic datasets rather than live customer mobility data.
- Analysis results are intended for demonstration and decision support.
- Real-world business decisions require validated datasets and additional market research.
- Live GPS or external data API integration is not currently implemented.

## Future Improvements

- Integrate real-world mobility and retail datasets.
- Develop a centralized interactive analytics dashboard.
- Improve predictive location scoring with additional business indicators.
- Incorporate live competitor and demographic information.
- Enhance the What-If Simulator with additional scenario parameters.

## Project Status

Core analytics features, geographical analysis, validation scripts, and automated documentation have been implemented using synthetic datasets. The project is currently in its documentation and finalization phase.

## Team Collaboration

GeoPulse is developed collaboratively by a four-member team as part of a four-week internship project.