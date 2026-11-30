import pandas as pd
import numpy as np
df = pd.read_csv("data/gps_data.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values(["DeviceID", "Timestamp"])
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  
    lat1, lon1, lat2, lon2 = map(
        np.radians, [lat1, lon1, lat2, lon2]
    )
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )
    return 2 * R * np.arcsin(np.sqrt(a))
results = []
for device, group in df.groupby("DeviceID"):
    group = group.sort_values("Timestamp")
    observations = len(group)
    unique_locations = group[
        ["Lat", "Long"]
    ].drop_duplicates().shape[0]
    distances = []
    for i in range(1, len(group)):
        distance = calculate_distance(
            group.iloc[i - 1]["Lat"],
            group.iloc[i - 1]["Long"],
            group.iloc[i]["Lat"],
            group.iloc[i]["Long"]
        )
        distances.append(distance)
    total_distance = sum(distances)
    results.append({
        "DeviceID": device,
        "Observations": observations,
        "Unique_Locations": unique_locations,
        "Total_Distance_KM": total_distance
    })
mobility_df = pd.DataFrame(results)
observation_threshold = mobility_df["Observations"].median()
distance_threshold = mobility_df["Total_Distance_KM"].median()
location_threshold = mobility_df["Unique_Locations"].median()
def classify_device(row):
    if row["Observations"] >= observation_threshold * 1.5:
        return "Frequent Visitors"
    elif (
        row["Total_Distance_KM"] >= distance_threshold
        and row["Unique_Locations"] >= location_threshold
    ):
        return "High Mobility Users"
    elif row["Observations"] <= observation_threshold * 0.5:
        return "Occasional Visitors"
    else:
        return "Low Mobility Users"
mobility_df["Mobility_Segment"] = mobility_df.apply(
    classify_device, axis=1
)
mobility_df.to_csv(
    "data/customer_mobility_segmentation.csv",
    index=False
)
print("\nCustomer Mobility Segmentation")
print("=" * 50)
print(mobility_df.head(10))
print("\nSegment Summary")
print("=" * 50)
print(
    mobility_df["Mobility_Segment"]
    .value_counts()
)
print("\nAverage Metrics by Segment")
print("=" * 50)
print(
    mobility_df.groupby("Mobility_Segment")[
        ["Observations", "Unique_Locations", "Total_Distance_KM"]
    ].mean().round(2)
)
print("\nCustomer Mobility Segmentation Completed!")
print("Output saved: data/customer_mobility_segmentation.csv")