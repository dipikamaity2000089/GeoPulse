
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "global_staging"
PROCESSED_DIR = BASE_DIR / "data" / "global_processed"

VISITS_FILE = RAW_DIR / "store_visits.csv"
STORES_FILE = RAW_DIR / "store_metadata.csv"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

visits = pd.read_csv(VISITS_FILE)
stores = pd.read_csv(STORES_FILE)

print("=" * 65)
print("GEOPULSE GLOBAL TIME-BASED MOBILITY ANALYSIS")
print("=" * 65)


def find_column(df, candidates):
    for name in candidates:
        if name in df.columns:
            return name

    raise ValueError(
        f"Could not find any of {candidates}. "
        f"Available columns: {list(df.columns)}"
    )


# 1. VALIDATE INPUT DATA

required_columns = [
    "Device_ID",
    "Store_ID",
    "Arrival_Time",
    "Departure_Time",
    "Visit_ID",
    "City"
]

missing_columns = [
    col for col in required_columns
    if col not in visits.columns
]

if missing_columns:
    raise ValueError(
        f"Missing visit columns: {missing_columns}"
    )

store_id_col = find_column(
    stores, ["Store_ID", "store_id"]
)

if "City" not in stores.columns:
    raise ValueError("City column is required in store metadata.")

if visits["City"].isna().any() or stores["City"].isna().any():
    raise ValueError("Missing City values found.")

if stores[store_id_col].duplicated().any():
    raise ValueError("Duplicate Store_ID values found.")

if visits[
    ["Device_ID", "Store_ID", "Visit_ID"]
].isna().any().any():
    raise ValueError("Missing required visit identifiers.")

if visits["Visit_ID"].duplicated().any():
    raise ValueError("Duplicate Visit_ID values found.")

store_city_map = (
    stores.set_index(store_id_col)["City"].to_dict()
)

unknown_stores = (
    set(visits["Store_ID"]) - set(store_city_map)
)

if unknown_stores:
    raise ValueError(
        f"Unknown stores found: {list(unknown_stores)[:10]}"
    )

city_mismatch = (
    visits["City"]
    != visits["Store_ID"].map(store_city_map)
)

if city_mismatch.any():
    raise ValueError("Visit and store city mismatches found.")

# Attach consistent geography from store metadata.

geography_columns = [
    column
    for column in ["Country", "State_Region", "City", "Area"]
    if column in stores.columns
]

store_geography = stores.set_index(
    store_id_col
)[geography_columns].to_dict("index")

for column in geography_columns:

    mapped_values = visits["Store_ID"].map(
        lambda store_id: store_geography[store_id].get(column)
    )

    if column in visits.columns:

        mismatch = (
            visits[column].notna()
            & mapped_values.notna()
            & (visits[column] != mapped_values)
        )

        if mismatch.any():
            raise ValueError(
                f"{column} mismatch between visits and stores."
            )

    visits[column] = mapped_values

# Validate and convert timestamps.

visits["Arrival_Time"] = pd.to_datetime(
    visits["Arrival_Time"],
    errors="coerce"
)

visits["Departure_Time"] = pd.to_datetime(
    visits["Departure_Time"],
    errors="coerce"
)

if visits[
    ["Arrival_Time", "Departure_Time"]
].isna().any().any():
    raise ValueError("Invalid or missing visit timestamps found.")

invalid_duration = (
    visits["Departure_Time"] < visits["Arrival_Time"]
)

if invalid_duration.any():
    raise ValueError(
        f"{invalid_duration.sum()} visits have departure "
        "times earlier than arrival times."
    )

# Calculate dwell duration from timestamps.

visits["Dwell_Time_Minutes"] = (
    visits["Departure_Time"] - visits["Arrival_Time"]
).dt.total_seconds() / 60

visits = visits.sort_values(
    ["City", "Device_ID", "Arrival_Time", "Visit_ID"]
).reset_index(drop=True)

print(f"Total visits: {len(visits):,}")
print(f"Unique devices: {visits['Device_ID'].nunique():,}")
print(f"Unique stores: {visits['Store_ID'].nunique():,}")
print(f"Cities: {visits['City'].nunique():,}")


# 2. PREPARE TIME-BASED COLUMNS

visits["Arrival_Hour"] = visits["Arrival_Time"].dt.hour
visits["Day_Name"] = visits["Arrival_Time"].dt.day_name()
visits["Date"] = visits["Arrival_Time"].dt.date

# Separate device journeys by city.

device_group = visits.groupby(
    ["City", "Device_ID"],
    sort=False
)

visits["Next_Store"] = device_group["Store_ID"].shift(-1)

visits["Next_Visit_Time"] = device_group[
    "Arrival_Time"
].shift(-1)

# Actual gap: next arrival minus current departure.

visits["Transition_Gap_Hours"] = (
    visits["Next_Visit_Time"] - visits["Departure_Time"]
).dt.total_seconds() / 3600

# Track chronological arrival-to-arrival time separately.

visits["Arrival_To_Next_Arrival_Hours"] = (
    visits["Next_Visit_Time"] - visits["Arrival_Time"]
).dt.total_seconds() / 3600

# Detect overlapping visits without silently deleting them.

overlapping_visits = (
    visits["Transition_Gap_Hours"] < 0
).sum()

print(f"Overlapping consecutive visits: {overlapping_visits:,}")


# 3. STORE-TO-STORE TRANSITION ANALYSIS

transitions = visits[
    visits["Next_Store"].notna()
    & (visits["Store_ID"] != visits["Next_Store"])
    & (visits["Transition_Gap_Hours"] >= 0)
    & (visits["Transition_Gap_Hours"] <= 6)
].copy()

transitions["Next_Area"] = (
    transitions["Next_Store"].map(
        lambda store_id: store_geography.get(
            store_id, {}
        ).get("Area")
    )
)

transition_group_columns = [
    column
    for column in [
        "Country",
        "State_Region",
        "City",
        "Area",
        "Next_Area",
        "Store_ID",
        "Next_Store"
    ]
    if column in transitions.columns
]

transition_analysis = transitions.groupby(
    transition_group_columns,
    dropna=False
).agg(
    Transition_Count=("Visit_ID", "count"),
    Unique_Devices=("Device_ID", "nunique"),
    Average_Gap_Hours=("Transition_Gap_Hours", "mean")
).reset_index()

transition_analysis = transition_analysis.rename(
    columns={
        "Area": "Store_A_Area",
        "Next_Area": "Store_B_Area",
        "Store_ID": "Store_A",
        "Next_Store": "Store_B"
    }
)

transition_analysis["Average_Gap_Hours"] = (
    transition_analysis["Average_Gap_Hours"].round(2)
)

transition_analysis = transition_analysis.sort_values(
    ["City", "Transition_Count"],
    ascending=[True, False]
)

transition_analysis.to_csv(
    PROCESSED_DIR / "store_transition_analysis.csv",
    index=False
)


# 4. FIRST-STORE ANALYSIS

first_visits = visits.drop_duplicates(
    subset=["City", "Device_ID"],
    keep="first"
).copy()

first_group_columns = [
    column
    for column in [
        "Country",
        "State_Region",
        "City",
        "Area",
        "Store_ID"
    ]
    if column in first_visits.columns
]

first_store_analysis = first_visits.groupby(
    first_group_columns,
    dropna=False
).agg(
    First_Visit_Count=("Device_ID", "nunique")
).reset_index()

first_store_analysis = first_store_analysis.sort_values(
    ["City", "First_Visit_Count"],
    ascending=[True, False]
)

first_store_analysis.to_csv(
    PROCESSED_DIR / "first_store_analysis.csv",
    index=False
)


# 5. HOURLY MOBILITY ANALYSIS

hourly_group_columns = [
    column
    for column in [
        "Country",
        "State_Region",
        "City",
        "Area",
        "Arrival_Hour"
    ]
    if column in visits.columns
]

hourly_mobility = visits.groupby(
    hourly_group_columns,
    dropna=False
).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Devices=("Device_ID", "nunique"),
    Average_Dwell_Minutes=("Dwell_Time_Minutes", "mean")
).reset_index()

hourly_mobility["Average_Dwell_Minutes"] = (
    hourly_mobility["Average_Dwell_Minutes"].round(2)
)

hourly_mobility = hourly_mobility.sort_values(
    ["City", "Arrival_Hour"]
)

hourly_mobility.to_csv(
    PROCESSED_DIR / "hourly_mobility_analysis.csv",
    index=False
)


# 6. DEVICE JOURNEY SEQUENCES

journey_group_columns = ["City", "Device_ID"]

journey_aggregations = {
    "Total_Visits": ("Visit_ID", "count"),
    "Unique_Stores_Visited": ("Store_ID", "nunique"),
    "First_Visit": ("Arrival_Time", "min"),
    "Last_Visit": ("Arrival_Time", "max"),
    "Store_Journey": (
        "Store_ID",
        lambda x: " -> ".join(x.astype(str))
    )
}

if "Country" in visits.columns:
    journey_aggregations["Country"] = ("Country", "first")

if "State_Region" in visits.columns:
    journey_aggregations["State_Region"] = (
        "State_Region", "first"
    )

if "Area" in visits.columns:
    journey_aggregations["Areas_Visited"] = (
        "Area",
        lambda x: " -> ".join(
            x.dropna().astype(str).drop_duplicates()
        )
    )

journeys = visits.groupby(
    journey_group_columns,
    sort=False
).agg(
    **journey_aggregations
).reset_index()

journeys = journeys.sort_values(
    ["City", "Total_Visits"],
    ascending=[True, False]
)

journeys.to_csv(
    PROCESSED_DIR / "device_journey_sequences.csv",
    index=False
)


# 7. REPEAT VISIT ANALYSIS

repeat_group_columns = [
    column
    for column in [
        "Country",
        "State_Region",
        "City",
        "Area",
        "Store_ID"
    ]
    if column in visits.columns
]

repeat_visits = visits.groupby(
    repeat_group_columns,
    dropna=False
).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Visitors=("Device_ID", "nunique"),
    Repeat_Visitors=(
        "Device_ID",
        lambda x: (x.value_counts() > 1).sum()
    )
).reset_index()

repeat_visits["Repeat_Visitor_Percent"] = (
    repeat_visits["Repeat_Visitors"]
    / repeat_visits["Unique_Visitors"]
    * 100
).round(2)

repeat_visits = repeat_visits.sort_values(
    ["City", "Repeat_Visitor_Percent"],
    ascending=[True, False]
)

repeat_visits.to_csv(
    PROCESSED_DIR / "repeat_visit_analysis.csv",
    index=False
)


# 8. DISPLAY ANALYSIS SUMMARY

print("\nTOP STORE-TO-STORE TRANSITIONS")

print(
    transition_analysis.sort_values(
        "Transition_Count",
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nTOP FIRST-VISITED STORES")

print(
    first_store_analysis.sort_values(
        "First_Visit_Count",
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nHOURLY VISITOR MOVEMENT")

print(
    hourly_mobility.head(20).to_string(index=False)
)

print("\nTOP REPEAT-VISIT STORES")

print(
    repeat_visits.sort_values(
        "Repeat_Visitor_Percent",
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nTOP VISITOR JOURNEYS")

print(
    journeys.sort_values(
        "Total_Visits",
        ascending=False
    ).head(5).to_string(index=False)
)


# 9. CITY-WISE SUMMARY

print("\nCITY-WISE MOBILITY SUMMARY")

for city in sorted(visits["City"].unique()):

    city_visits = visits[
        visits["City"] == city
    ]

    city_transitions = transition_analysis[
        transition_analysis["City"] == city
    ]

    city_journeys = journeys[
        journeys["City"] == city
    ]

    print(
        f"{city}: "
        f"{len(city_visits):,} visits | "
        f"{city_visits['Device_ID'].nunique():,} devices | "
        f"{len(city_transitions):,} transitions | "
        f"{len(city_journeys):,} journeys"
    )


# 10. OUTPUT FILES

print("\nOUTPUT FILES CREATED")
print("1. store_transition_analysis.csv")
print("2. first_store_analysis.csv")
print("3. hourly_mobility_analysis.csv")
print("4. device_journey_sequences.csv")
print("5. repeat_visit_analysis.csv")

print(f"\nOutput directory: {PROCESSED_DIR}")
print("\nGLOBAL TIME-BASED MOBILITY ANALYSIS COMPLETED")
print("=" * 65)
