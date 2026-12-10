# GeoPulse | Retail Mobility Analytics

> Turning location data into smarter retail decisions.

## About

GeoPulse is a retail location intelligence project that analyzes synthetic GPS and retail datasets to understand customer footfall, mobility patterns, store performance, store proximity, and competitive landscapes.

The project combines Python-based data analytics, geospatial analysis, and an interactive React dashboard to transform location data into meaningful retail insights.

## Core Analytics

### Implemented Modules

- **Footfall Intelligence** — Visualizes store visits, hourly footfall trends, and customer activity patterns.
- **Mobility Analysis** — Explores visitor movement, transitions, and journey sequences.
- **Store Analysis** — Evaluates store performance using total visits, unique visitors, average dwell time, category, and district.
- **Cannibalization Analysis** — Evaluates visitor overlap between nearby stores using shared visitor counts and Jaccard similarity.
- **Competitor Analysis** — Examines competitor proximity, competitor concentration, category distribution, and district-wise patterns.
- **Store Recommendations** — Ranks retail locations using a weighted performance score based on visits, unique devices, and average dwell time.
- **Overview Dashboard** — Provides a centralized view of retail analytics and key indicators.

## Store Recommendation Methodology

The Store Recommendations module uses a weighted performance-based scoring approach to rank stores.

The score considers:

- Total Visits — 50%
- Unique Devices — 30%
- Average Dwell Time — 20%

Stores are grouped into recommendation categories based on their scores:

- **High Potential** — Score of 75 or above.
- **Promising** — Score of 55 to below 75.
- **Needs Review** — Score below 55.

This provides a relative comparison of store performance using the available dataset.

## Planned Enhancements

- Location scoring using additional business indicators.
- Interactive location simulation and what-if analysis.
- Enhanced 2D/3D footfall visualization.

## Tech Stack

- **Programming:** Python
- **Data Analysis:** Pandas, NumPy
- **Frontend:** React, Vite
- **Visualization:** Recharts
- **Data Format:** CSV

## Synthetic Dataset

The project uses simulated retail mobility data for analytical purposes.

| Metric | Scale |
|---|---:|
| Devices | 5,000 |
| Stores | 100 |
| Competitors | 60 |
| Simulation Period | 90 days |
| Store Visits | 73,662 |
| GPS Pings | 826,842 |

## Key Analytical Methods

- Footfall trend analysis
- Geographic distance and proximity analysis
- Customer mobility and transition analysis
- Jaccard similarity for visitor overlap
- Competitor concentration analysis
- Store performance ranking
- Weighted performance scoring
- Data cleaning and validation

## Project Structure

```text
GeoPulse/
├── analytics/
├── data/
│   └── processed/
├── public/
│   └── data/
└── src/
    ├── App.jsx
    ├── FootfallHeatmap.jsx
    ├── MobilityPatterns.jsx
    ├── StoreAnalysis.jsx
    ├── Cannibalization.jsx
    ├── CompetitorAnalysis.jsx
    └── StoreRecommendations.jsx
```

## Project Goal

The goal of GeoPulse is to demonstrate how retail mobility and location intelligence can support better store analysis, performance evaluation, competitive assessment, and data-driven retail planning.

## Future Scope

The project can be extended with advanced location scoring, interactive simulations, and richer geospatial visualizations to support retail site-selection decisions.
