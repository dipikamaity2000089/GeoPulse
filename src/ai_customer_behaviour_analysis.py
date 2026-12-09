import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
df = pd.read_csv("data/gps_data.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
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
for device, group in df.groupby("DeviceID"):
    group = group.sort_values("Timestamp")
    distances = haversine(
        group["Lat"].values[:-1],
        group["Long"].values[:-1],
        group["Lat"].values[1:],
        group["Long"].values[1:]
    )
    total_distance = distances.sum()
    total_records = len(group)
    unique_locations = group[
        ["Lat", "Long"]
    ].drop_duplicates().shape[0]
    results.append({
        "DeviceID": device,
        "Total_Distance_KM": round(total_distance, 2),
        "Activity_Records": total_records,
        "Location_Diversity": unique_locations
    })
result_df = pd.DataFrame(results)
def classify_behaviour(row):
    if row["Total_Distance_KM"] >= 10:
        return "High Mobility"

    elif row["Activity_Records"] >= 5:
        return "Frequent Activity"

    elif row["Location_Diversity"] >= 3:
        return "Exploratory Mobility"
    else:
        return "Low Mobility"
result_df["Behaviour_Category"] = result_df.apply(
    classify_behaviour, axis=1
)
result_df.to_csv(
    "data/ai_customer_behaviour_analysis.csv",
    index=False
)
counts = result_df["Behaviour_Category"].value_counts()
plt.figure(figsize=(9, 6))
plt.bar(counts.index, counts.values)
plt.title("GeoPulse: Customer Behaviour Analysis")
plt.xlabel("Behaviour Category")
plt.ylabel("Number of Devices")
plt.xticks(rotation=25, ha="right")

plt.tight_layout()
plt.savefig(
    "data/ai_customer_behaviour_analysis_chart.png",
    dpi=300
)
plt.show()
print("Customer Behaviour Analysis Completed!")
print(result_df.head(10))
print("\nBehaviour Distribution:")
print(counts)
print("CSV and chart saved successfully!")