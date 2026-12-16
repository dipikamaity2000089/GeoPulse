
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
    "Visit_ID"
]

missing_columns = [
    col for col in required_columns if col not in visits.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

store_id_col = find_column(stores, ["Store_ID", "store_id"])

if "City" not in visits.columns or "City" not in stores.columns:
    raise ValueError("City column is required in both datasets.")

if visits["City"].isna().any() or stores["City"].isna().any():
    raise ValueError("Missing City values found.")

if stores[store_id_col].duplicated().any():
    raise ValueError("Duplicate Store_ID values found.")

if visits[
    ["Device_ID", "Store_ID", "Visit_ID"]
].isna().any().any():
    raise ValueError("Missing Device_ID, Store_ID, or Visit_ID values.")

store_city_map = stores.set_index(store_id_col)["City"].to_dict()

unknown_stores = set(visits["Store_ID"]) - set(store_city_map)

if unknown_stores:
    raise ValueError(
        f"Visits contain unknown stores: {list(unknown_stores)[:10]}"
    )

city_mismatch = (
    visits["City"] != visits["Store_ID"].map(store_city_map)
)

if city_mismatch.any():
    raise ValueError("Visit city does not match its store city.")

geography_columns = [
    column
    for column in ["Country", "State_Region", "City", "Area"]
    if column in visits.columns
]

visits["Arrival_Time"] = pd.to_datetime(
    visits["Arrival_Time"], errors="coerce"
)

visits["Departure_Time"] = pd.to_datetime(
    visits["Departure_Time"], errors="coerce"
)

visits = visits.dropna(
    subset=["Device_ID", "Store_ID", "Arrival_Time", "Visit_ID"]
).copy()

if "Dwell_Time_Minutes" in visits.columns:
    visits["Dwell_Time_Minutes"] = pd.to_numeric(
        visits["Dwell_Time_Minutes"], errors="coerce"
    )
else:
    visits["Dwell_Time_Minutes"] = (
        visits["Departure_Time"] - visits["Arrival_Time"]
    ).dt.total_seconds() / 60

visits = visits.sort_values(
    ["City", "Device_ID", "Arrival_Time", "Visit_ID"]
).reset_index(drop=True)


# 2. DISPLAY DATASET SUMMARY

print("=" * 65)
print("GEOPULSE GLOBAL TIME-BASED MOBILITY ANALYSIS")
print("=" * 65)

print(f"Total visits analyzed: {len(visits):,}")
print(f"Unique devices: {visits['Device_ID'].nunique():,}")
print(f"Unique stores visited: {visits['Store_ID'].nunique():,}")
print(f"Cities analyzed: {visits['City'].nunique():,}")


# 3. PREPARE TIME-BASED COLUMNS

visits["Arrival_Hour"] = visits["Arrival_Time"].dt.hour
visits["Day_Name"] = visits["Arrival_Time"].dt.day_name()
visits["Date"] = visits["Arrival_Time"].dt.date

# Every device journey is separated by city.

device_group = visits.groupby(
    ["City", "Device_ID"],
    sort=False
)

visits["Next_Store"] = device_group["Store_ID"].shift(-1)

visits["Next_Visit_Time"] = device_group[
    "Arrival_Time"
].shift(-1)

visits["Hours_Between_Visits"] = (
    visits["Next_Visit_Time"] - visits["Arrival_Time"]
).dt.total_seconds() / 3600

visits["Transition_Gap_Hours"] = visits["Hours_Between_Visits"]


# 4. STORE-TO-STORE TRANSITION ANALYSIS

transitions = visits[
    visits["Next_Store"].notna()
    & (visits["Store_ID"] != visits["Next_Store"])
    & (visits["Transition_Gap_Hours"] >= 0)
    & (visits["Transition_Gap_Hours"] <= 6)
].copy()

transition_group_columns = [
    "City",
    "Store_ID",
    "Next_Store"
]

transition_analysis = transitions.groupby(
    transition_group_columns
).agg(
    Transition_Count=("Visit_ID", "count"),
    Unique_Devices=("Device_ID", "nunique"),
    Average_Gap_Hours=("Hours_Between_Visits", "mean")
).reset_index()

transition_analysis = transition_analysis.rename(
    columns={
        "Store_ID": "Store_A",
        "Next_Store": "Store_B"
    }
)

for column in ["Country", "State_Region"]:
    if column in transitions.columns:
        geography = (
            transitions.groupby("City")[column]
            .first()
            .reset_index()
        )

        transition_analysis = transition_analysis.merge(
            geography,
            on="City",
            how="left"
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


# 5. FIRST-STORE ANALYSIS

first_visits = visits.drop_duplicates(
    subset=["City", "Device_ID"],
    keep="first"
).copy()

first_group_columns = ["City", "Store_ID"]

first_store_analysis = first_visits.groupby(
    first_group_columns
).agg(
    First_Visit_Count=("Device_ID", "nunique")
).reset_index()

for column in ["Country", "State_Region"]:
    if column in first_visits.columns:
        geography = (
            first_visits.groupby("City")[column]
            .first()
            .reset_index()
        )

        first_store_analysis = first_store_analysis.merge(
            geography,
            on="City",
            how="left"
        )

first_store_analysis = first_store_analysis.sort_values(
    ["City", "First_Visit_Count"],
    ascending=[True, False]
)

first_store_analysis.to_csv(
    PROCESSED_DIR / "first_store_analysis.csv",
    index=False
)


# 6. HOURLY MOBILITY ANALYSIS

hourly_group_columns = ["City", "Arrival_Hour"]

hourly_mobility = visits.groupby(
    hourly_group_columns
).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Devices=("Device_ID", "nunique"),
    Average_Dwell_Minutes=("Dwell_Time_Minutes", "mean")
).reset_index()

for column in ["Country", "State_Region"]:
    if column in visits.columns:
        geography = (
            visits.groupby("City")[column]
            .first()
            .reset_index()
        )

        hourly_mobility = hourly_mobility.merge(
            geography,
            on="City",
            how="left"
        )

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


# 7. DEVICE JOURNEY SEQUENCES

journey_group_columns = ["City", "Device_ID"]

journeys = visits.groupby(
    journey_group_columns
).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Stores_Visited=("Store_ID", "nunique"),
    First_Visit=("Arrival_Time", "min"),
    Last_Visit=("Arrival_Time", "max"),
    Store_Journey=(
        "Store_ID",
        lambda x: " -> ".join(x.astype(str))
    )
).reset_index()

for column in ["Country", "State_Region"]:
    if column in visits.columns:
        geography = (
            visits.groupby("City")[column]
            .first()
            .reset_index()
        )

        journeys = journeys.merge(
            geography,
            on="City",
            how="left"
        )

journeys = journeys.sort_values(
    ["City", "Total_Visits"],
    ascending=[True, False]
)

journeys.to_csv(
    PROCESSED_DIR / "device_journey_sequences.csv",
    index=False
)


# 8. REPEAT VISIT ANALYSIS

repeat_group_columns = ["City", "Store_ID"]

repeat_visits = visits.groupby(
    repeat_group_columns
).agg(
    Total_Visits=("Visit_ID", "count"),
    Unique_Visitors=("Device_ID", "nunique"),
    Repeat_Visitors=(
        "Device_ID",
        lambda x: (x.value_counts() > 1).sum()
    )
).reset_index()

for column in ["Country", "State_Region"]:
    if column in visits.columns:
        geography = (
            visits.groupby("City")[column]
            .first()
            .reset_index()
        )

        repeat_visits = repeat_visits.merge(
            geography,
            on="City",
            how="left"
        )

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


# 9. DISPLAY ANALYSIS SUMMARY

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


# 10. CITY-WISE SUMMARY

print("\nCITY-WISE MOBILITY SUMMARY")

for city in sorted(visits["City"].unique()):

    city_visits = visits[visits["City"] == city]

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


# 11. OUTPUT FILES

print("\nOUTPUT FILES CREATED")
print("1. store_transition_analysis.csv")
print("2. first_store_analysis.csv")
print("3. hourly_mobility_analysis.csv")
print("4. device_journey_sequences.csv")
print("5. repeat_visit_analysis.csv")

print(f"\nOutput directory: {PROCESSED_DIR}")
print("\nGLOBAL TIME-BASED MOBILITY ANALYSIS COMPLETED")
print("=" * 65)
