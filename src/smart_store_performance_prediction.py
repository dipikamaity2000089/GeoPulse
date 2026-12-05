import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
gps_df = pd.read_csv("data/gps_data.csv")
stores_df = pd.read_csv("data/stores.csv")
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
for _, store in stores_df.iterrows():
    distances = haversine(
        gps_df["Lat"].values,
        gps_df["Long"].values,
        store["StoreLat"],
        store["StoreLong"]
    )
    nearby = gps_df.loc[distances <= 0.5]
    unique_devices = nearby["DeviceID"].nunique()
    activity_records = len(nearby)
    results.append({
        "StoreName": store["StoreName"],
        "Unique_Devices": unique_devices,
        "Activity_Records": activity_records
    })
df = pd.DataFrame(results)
def normalize(series):
    if series.max() == series.min():
        return pd.Series(0, index=series.index)
    return (
        (series - series.min())
        / (series.max() - series.min())
    ) * 100
df["Device_Score"] = normalize(df["Unique_Devices"])
df["Activity_Score"] = normalize(df["Activity_Records"])
df["Performance_Score"] = (
    0.6 * df["Device_Score"]
    + 0.4 * df["Activity_Score"]
).round(2)
def classify_performance(score):
    if score >= 70:
        return "High"
    elif score >= 35:
        return "Medium"
    else:
        return "Low"
df["Performance_Level"] = (
    df["Performance_Score"].apply(classify_performance)
)
df = df.sort_values(
    "Performance_Score",
    ascending=False
).reset_index(drop=True)
df["Rank"] = df.index + 1
df.to_csv(
    "data/smart_store_performance_prediction.csv",
    index=False
)
plt.figure(figsize=(11, 6))
plt.bar(
    df["StoreName"],
    df["Performance_Score"]
)
plt.title("GeoPulse: Smart Store Performance Prediction")
plt.xlabel("Store Name")
plt.ylabel("Performance Score")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(
    "data/smart_store_performance_chart.png",
    dpi=300
)
plt.show()
print("Store Performance Analysis Completed!")
print(df)
print("CSV and chart saved successfully!")