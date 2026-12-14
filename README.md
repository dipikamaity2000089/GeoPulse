# GeoPulse | Retail Mobility Analytics

> Turning location data into smarter retail decisions.

## About

GeoPulse is a retail location intelligence project that uses synthetic GPS and retail datasets to understand customer footfall, mobility patterns, store performance, store proximity, and competitive landscapes.

The project combines Python-based data analytics, geospatial analysis, and an interactive React dashboard to transform location data into meaningful insights that can support data-driven retail decisions.

## Core Analytics

### Implemented Modules

- **Overview Dashboard** — Provides a centralized view of retail analytics and key performance indicators.
- **Footfall Intelligence** — Visualizes store visits, hourly footfall trends, and customer activity patterns.
- **Store Analysis** — Evaluates store performance using total visits, unique visitors, average dwell time, category, and district. Includes performance classifications and automated insights.
- **Mobility Analysis** — Explores visitor movement, transitions, and journey sequences.
- **Cannibalization Analysis** — Evaluates visitor overlap between nearby stores using shared visitor counts and Jaccard similarity.
- **Competitor Analysis** — Examines competitor proximity, competitor concentration, category distribution, and district-wise patterns.
- **Store Recommendations** — Ranks retail locations using a weighted performance score based on visits, unique devices, and average dwell time.
- **Interactive Location Simulator** — Simulates movement between retail locations on an interactive map, with controls to start, pause, and reset the simulation.

## Store Recommendation Methodology

The Store Recommendations module uses a weighted performance-based scoring approach to rank stores.

The score considers:

| Performance Metric | Weight |
|---|---:|
| Total Visits | 50% |
| Unique Devices | 30% |
| Average Dwell Time | 20% |

Stores are grouped into recommendation categories based on their scores:

- **High Potential** — Score of 75 or above.
- **Promising** — Score of 55 to below 75.
- **Needs Review** — Score below 55.

The scores provide a relative comparison of stores within the available dataset. They are intended to support analysis rather than predict actual business outcomes.

## Store Performance Insights

The Store Analysis module provides additional insights into store performance.

- Classifies stores as High Performing, Average Performing, or Low Performing.
- Compares store visits against the average performance of the filtered dataset.
- Displays performance distribution and key indicators.
- Identifies stores that may need improvement.
- Highlights potential improvement opportunities using available performance metrics.

## Interactive Location Simulator

The Location Simulator provides a map-based simulation of movement between selected retail locations.

Key features include:

- Interactive map visualization.
- Starting location selection.
- Simulated movement between retail locations.
- Start, pause, and reset controls.
- Visit progress and distance travelled indicators.

The simulator uses predefined synthetic locations. It does not track real-time GPS movements.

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

*These figures describe the current dataset and may change as the dataset is expanded.*

## Key Analytical Methods

- Footfall trend analysis
- Geographic distance and proximity analysis
- Customer mobility and transition analysis
- Jaccard similarity for visitor overlap
- Competitor concentration analysis
- Store performance classification
- Weighted performance scoring
- Data cleaning and validation

## Tech Stack

| Area | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Data Analysis | Pandas, NumPy |
| Frontend | React, Vite |
| Visualization | Recharts |
| Geospatial Mapping | Leaflet, React Leaflet |
| Icons | Lucide React |
| Data Format | CSV |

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
    ├── StoreRecommendations.jsx
    └── LocationSimulator.jsx
```

## Getting Started

### Prerequisites

- Node.js
- npm
- Python (for analytics scripts)

### Run the Dashboard

1. Clone the repository:

```bash
git clone https://github.com/dipikamaity2000089/GeoPulse.git
```

2. Navigate to the project folder:

```bash
cd GeoPulse
```

3. Install dependencies:

```bash
npm install
```

4. Start the development server:

```bash
npm run dev
```

5. Open the local URL displayed in the terminal.

## Planned Enhancements

- Expand the synthetic dataset to cover multiple major cities across India.
- Introduce more realistic city-specific retail and mobility patterns.
- Enhance location scoring with additional business indicators.
- Develop advanced 2D/3D footfall visualizations.
- Extend location simulation and what-if analysis capabilities.

## Project Goal

The goal of GeoPulse is to demonstrate how retail mobility and location intelligence can support better store analysis, performance evaluation, competitive assessment, and data-driven retail planning.

By combining analytical methods with interactive geospatial visualizations, GeoPulse aims to make retail location insights easier to explore and understand.