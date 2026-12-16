# GeoPulse - Data Dictionary

Generated on: 2026-12-15 11:57:30

## Overview

- Total datasets documented: 19
- Total columns documented: 175
- Total records across datasets: 16158

This document describes the processed datasets used in the GeoPulse project.

## candidate_locations.csv

**Description:** Proposed locations evaluated for potential new stores.

- Records: 25
- Columns: 9

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| candidate_id | object | 0 | 25 |
| candidate_name | object | 0 | 25 |
| city | object | 0 | 5 |
| proposed_store_category | object | 0 | 5 |
| latitude | float64 | 0 | 25 |
| longitude | float64 | 0 | 25 |
| estimated_rent_index | float64 | 0 | 23 |
| target_catchment_radius_km | float64 | 0 | 24 |
| data_type | object | 0 | 1 |

## cannibalization_analysis.csv

**Description:** Analysis of overlap between candidate locations and existing stores.

- Records: 25
- Columns: 11

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| candidate_id | object | 0 | 25 |
| candidate_name | object | 0 | 25 |
| city | object | 0 | 5 |
| store_category | object | 0 | 5 |
| candidate_catchment_radius_km | float64 | 0 | 24 |
| existing_same_category_stores | int64 | 0 | 2 |
| overlapping_store_count | int64 | 0 | 3 |
| overlap_area_km2 | float64 | 0 | 22 |
| overlap_percentage | float64 | 0 | 20 |
| cannibalization_risk | object | 0 | 4 |
| overlapping_stores | object | 0 | 22 |

## city_level_retail_opportunity_analysis.csv

**Description:** Aggregated retail opportunity metrics for each city.

- Records: 5
- Columns: 22

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| city | object | 0 | 5 |
| candidate_locations | int64 | 0 | 1 |
| average_recommendation_score | float64 | 0 | 5 |
| highest_recommendation_score | float64 | 0 | 5 |
| average_footfall_score | float64 | 0 | 5 |
| average_competitor_opportunity_score | float64 | 0 | 5 |
| average_rent_affordability_score | float64 | 0 | 4 |
| average_nearest_competitor_distance_km | float64 | 0 | 5 |
| average_competitors_within_catchment | float64 | 0 | 5 |
| average_existing_stores_covering_candidate | float64 | 0 | 4 |
| recommendation_Excellent | int64 | 0 | 3 |
| recommendation_Good | int64 | 0 | 4 |
| recommendation_Moderate | int64 | 0 | 3 |
| recommendation_Low | int64 | 0 | 3 |
| risk_Very High | int64 | 0 | 3 |
| risk_High | int64 | 0 | 4 |
| risk_Moderate | int64 | 0 | 3 |
| risk_Low | int64 | 0 | 3 |
| covered_candidates | int64 | 0 | 1 |
| coverage_gap_candidates | int64 | 0 | 1 |
| existing_stores | int64 | 0 | 1 |
| candidate_locations_from_clustering | int64 | 0 | 1 |

## cluster_distribution_analysis.csv

**Description:** Distribution of stores and candidates across geographical clusters.

- Records: 15
- Columns: 9

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| city | object | 0 | 5 |
| cluster_id | int64 | 0 | 3 |
| candidate_locations | int64 | 0 | 4 |
| existing_stores | int64 | 0 | 6 |
| total_locations | int64 | 0 | 6 |
| existing_store_percentage | float64 | 0 | 10 |
| candidate_percentage | float64 | 0 | 10 |
| candidate_to_store_ratio | float64 | 0 | 10 |
| cluster_composition | object | 0 | 2 |

## competitor_locations.csv

**Description:** Competitor store locations and category information.

- Records: 60
- Columns: 7

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| competitor_id | object | 0 | 60 |
| competitor_name | object | 0 | 60 |
| city | object | 0 | 5 |
| competitor_category | object | 0 | 7 |
| latitude | float64 | 0 | 60 |
| longitude | float64 | 0 | 60 |
| data_type | object | 0 | 1 |

## competitor_proximity_analysis.csv

**Description:** Competitor distance and catchment analysis for candidate locations.

- Records: 25
- Columns: 11

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| candidate_id | object | 0 | 25 |
| candidate_name | object | 0 | 25 |
| city | object | 0 | 5 |
| proposed_store_category | object | 0 | 5 |
| catchment_radius_km | float64 | 0 | 24 |
| nearest_competitor | object | 0 | 20 |
| nearest_competitor_category | object | 0 | 7 |
| nearest_competitor_distance_km | float64 | 0 | 25 |
| competitors_within_catchment | int64 | 0 | 7 |
| same_category_competitors | int64 | 0 | 3 |
| total_competitors_in_city | int64 | 0 | 1 |

## day_of_week_footfall_analysis.csv

**Description:** Processed GeoPulse dataset.

- Records: 35
- Columns: 5

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| city | object | 0 | 5 |
| day_name | object | 0 | 7 |
| average_daily_visitors | float64 | 0 | 35 |
| average_hourly_visitors | float64 | 0 | 35 |
| observed_days | int64 | 0 | 1 |

## footfall_observations.csv

**Description:** Observed visitor counts associated with stores and timestamps.

- Records: 9800
- Columns: 7

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| store_id | object | 0 | 50 |
| city | object | 0 | 5 |
| timestamp | object | 0 | 196 |
| visitor_count | int64 | 0 | 100 |
| latitude | float64 | 0 | 50 |
| longitude | float64 | 0 | 50 |
| data_type | object | 0 | 1 |

## geographical_clustering_results.csv

**Description:** Geographical cluster assignments for existing and candidate locations.

- Records: 75
- Columns: 7

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| location_id | object | 0 | 75 |
| location_name | object | 0 | 75 |
| city | object | 0 | 5 |
| latitude | float64 | 0 | 75 |
| longitude | float64 | 0 | 75 |
| location_type | object | 0 | 2 |
| cluster_id | int64 | 0 | 3 |

## hourly_footfall_analysis.csv

**Description:** Processed GeoPulse dataset.

- Records: 70
- Columns: 7

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| city | object | 0 | 5 |
| hour | int64 | 0 | 14 |
| average_total_visitors | float64 | 0 | 69 |
| average_visitors_per_store | float64 | 0 | 68 |
| minimum_hourly_visitors | int64 | 0 | 60 |
| maximum_hourly_visitors | int64 | 0 | 66 |
| observation_days | int64 | 0 | 1 |

## hourly_footfall_summary.csv

**Description:** Aggregated footfall information by hour.

- Records: 980
- Columns: 6

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| city | object | 0 | 5 |
| date | object | 0 | 14 |
| hour | int64 | 0 | 14 |
| total_visitors | int64 | 0 | 375 |
| average_visitors | float64 | 0 | 375 |
| store_count | int64 | 0 | 1 |

## mobility_flows.csv

**Description:** Processed GeoPulse dataset.

- Records: 4200
- Columns: 11

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| date | object | 0 | 14 |
| city | object | 0 | 5 |
| origin_zone_id | object | 0 | 30 |
| origin_latitude | float64 | 0 | 30 |
| origin_longitude | float64 | 0 | 30 |
| destination_store_id | object | 0 | 50 |
| destination_latitude | float64 | 0 | 50 |
| destination_longitude | float64 | 0 | 50 |
| estimated_trips | int64 | 0 | 27 |
| distance_km | float64 | 0 | 296 |
| data_type | object | 0 | 1 |

## mobility_zones.csv

**Description:** Processed GeoPulse dataset.

- Records: 30
- Columns: 6

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| zone_id | object | 0 | 30 |
| zone_name | object | 0 | 30 |
| city | object | 0 | 5 |
| centroid_latitude | float64 | 0 | 30 |
| centroid_longitude | float64 | 0 | 30 |
| data_type | object | 0 | 1 |

## retail_coverage_gap_analysis.csv

**Description:** Analysis of existing retail coverage around candidate locations.

- Records: 25
- Columns: 9

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| candidate_id | object | 0 | 25 |
| candidate_name | object | 0 | 25 |
| city | object | 0 | 5 |
| proposed_store_category | object | 0 | 5 |
| nearest_store_id | object | 0 | 20 |
| nearest_store_distance_km | float64 | 0 | 24 |
| target_catchment_radius_km | float64 | 0 | 24 |
| existing_stores_covering_candidate | int64 | 0 | 7 |
| coverage_status | object | 0 | 1 |

## store_footfall_by_hour.csv

**Description:** Store-level footfall summaries for different hours.

- Records: 700
- Columns: 10

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| store_id | object | 0 | 50 |
| hour | int64 | 0 | 14 |
| total_visitors | int64 | 0 | 460 |
| average_visitors | float64 | 0 | 460 |
| observation_days | int64 | 0 | 1 |
| city | object | 0 | 5 |
| country | object | 0 | 3 |
| store_category | object | 0 | 7 |
| latitude | float64 | 0 | 50 |
| longitude | float64 | 0 | 50 |

## store_location_recommendations.csv

**Description:** Weighted recommendation scores and categories for candidate locations.

- Records: 25
- Columns: 12

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| recommendation_rank | int64 | 0 | 25 |
| candidate_id | object | 0 | 25 |
| candidate_name | object | 0 | 25 |
| city | object | 0 | 5 |
| proposed_store_category | object | 0 | 5 |
| total_city_visitors | int64 | 0 | 5 |
| footfall_score | float64 | 0 | 5 |
| competitor_opportunity_score | float64 | 0 | 25 |
| cannibalization_score | float64 | 0 | 20 |
| rent_affordability_score | float64 | 0 | 23 |
| recommendation_score | float64 | 0 | 25 |
| recommendation_category | object | 0 | 4 |

## store_locations.csv

**Description:** Existing retail store locations and their attributes.

- Records: 50
- Columns: 9

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| store_id | object | 0 | 50 |
| store_name | object | 0 | 50 |
| city | object | 0 | 5 |
| country | object | 0 | 3 |
| store_category | object | 0 | 7 |
| latitude | float64 | 0 | 50 |
| longitude | float64 | 0 | 50 |
| catchment_radius_km | float64 | 0 | 48 |
| data_type | object | 0 | 1 |

## weekday_weekend_footfall_analysis.csv

**Description:** Processed GeoPulse dataset.

- Records: 10
- Columns: 5

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| city | object | 0 | 5 |
| day_type | object | 0 | 2 |
| average_daily_visitors | float64 | 0 | 10 |
| average_hourly_visitors | float64 | 0 | 10 |
| observed_days | int64 | 0 | 2 |

## what_if_simulation_results.csv

**Description:** Results of simulated changes to candidate recommendation scores.

- Records: 3
- Columns: 12

| Column | Data Type | Missing Values | Unique Values |
|---|---|---:|---:|
| candidate_id | object | 0 | 1 |
| candidate_name | object | 0 | 1 |
| city | object | 0 | 1 |
| original_score | float64 | 0 | 1 |
| simulated_score | float64 | 0 | 2 |
| score_difference | float64 | 0 | 2 |
| original_category | object | 0 | 1 |
| simulated_category | object | 0 | 1 |
| footfall_score | float64 | 0 | 1 |
| competitor_opportunity_score | float64 | 0 | 1 |
| cannibalization_score | float64 | 0 | 1 |
| rent_affordability_score | float64 | 0 | 2 |

---

*Automatically generated from GeoPulse processed CSV datasets.*