import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
gps_df = pd.read_csv("data/gps_data.csv")
stores_df = pd.read_csv("data/stores.csv")
candidates = gps_df[["Lat", "Long"]].drop_duplicates().reset_index(drop=True)
def haversine(lat1, lon1, lat2, lon2):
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
for _, candidate in candidates.iterrows():
    distances = haversine(
        gps_df["Lat"].values,
        gps_df["Long"].values,
        candidate["Lat"],
        candidate["Long"]
    )
    nearby_devices = gps_df.loc[
        distances <= 0.5, "DeviceID"
    ].nunique()
    store_distances = haversine(
        stores_df["StoreLat"].values,
        stores_df["StoreLong"].values,
        candidate["Lat"],
        candidate["Long"]
    )
    nearest_store_distance = store_distances.min()
    results.append({
        "Latitude": candidate["Lat"],
        "Longitude": candidate["Long"],
        "Nearby_Device_Count": nearby_devices,
        "Nearest_Store_Distance_KM": round(
            nearest_store_distance, 3
        )
    })
result_df = pd.DataFrame(results)
def normalize(series):
    if series.max() == series.min():
        return pd.Series(0, index=series.index)
    return (series - series.min()) / (
        series.max() - series.min()
    ) * 100
result_df["Activity_Score"] = normalize(
    result_df["Nearby_Device_Count"]
)
result_df["Coverage_Gap_Score"] = normalize(
    result_df["Nearest_Store_Distance_KM"]
)
result_df["Opportunity_Score"] = (
    0.6 * result_df["Activity_Score"]
    + 0.4 * result_df["Coverage_Gap_Score"]
).round(2)
result_df = result_df.sort_values(
    "Opportunity_Score",
    ascending=False
).reset_index(drop=True)
result_df["Rank"] = result_df.index + 1
top_locations = result_df.head(10)
top_locations.to_csv(
    "data/smart_store_location_recommendations.csv",
    index=False
)
plt.figure(figsize=(11, 6))
plt.bar(
    top_locations["Rank"].astype(str),
    top_locations["Opportunity_Score"]
)
plt.title("GeoPulse: Top Store Location Recommendations")
plt.xlabel("Location Rank")
plt.ylabel("Opportunity Score")
plt.tight_layout()
plt.savefig(
    "data/smart_store_location_recommendations.png",
    dpi=300
)
plt.show()
print("Smart Store Location Recommendation completed!")
print(top_locations)
print("Recommendation CSV and chart saved successfully!")