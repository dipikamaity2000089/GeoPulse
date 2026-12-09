# GeoPulse | Retail Mobility Analytics

> Turning location data into smarter retail decisions.

## About

GeoPulse is a retail location intelligence project that analyzes synthetic GPS and retail datasets to understand customer footfall, mobility patterns, store proximity, and competitive landscapes.

The project combines Python-based data analytics, geospatial analysis, and an interactive React dashboard to transform location data into useful retail insights.

## Core Analytics

### Implemented Modules

- **Footfall Intelligence** — Visualizes store visits, hourly footfall trends, and customer activity patterns.
- **Mobility Analysis** — Explores visitor movement, transitions, and journey sequences.
- **Cannibalization Analysis** — Evaluates visitor overlap between nearby stores using shared visitor counts and Jaccard similarity.
- **Competitor Analysis** — Examines competitor proximity, competitor concentration, category distribution, and district-wise patterns.
- **Overview Dashboard** — Provides a centralized view of retail analytics and key indicators.

### Planned Enhancements

- Store performance analysis and recommendations.
- Location scoring using multiple business indicators.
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
- Data cleaning and validation

## Project Structure

```text
GeoPulse/
├── analytics/
├── data/
│   └── processed/
├── public/
│   └── data/
├── src/
│   ├── App.jsx
│   ├── Cannibalization.jsx
│   └── CompetitorAnalysis.jsx
└── README.md
```

## Project Goal

The goal of GeoPulse is to demonstrate how retail mobility and location intelligence can support better store analysis, competitive assessment, and data-driven retail planning.

## Future Scope

The project can be extended with advanced location scoring, interactive simulations, and richer geospatial visualizations to support retail site-selection decisions.
