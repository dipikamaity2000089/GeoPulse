import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
gps_df = pd.read_csv("data/gps_data.csv")
stores_df = pd.read_csv("data/stores.csv")
gps_coords = np.radians(gps_df[["Lat", "Long"]].values)
store_coords = np.radians(
    stores_df[["StoreLat", "StoreLong"]].values
)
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
    nearby_customers = gps_df.loc[distances <= 1]
    unique_devices = nearby_customers["DeviceID"].nunique()
    results.append({
        "StoreName": store["StoreName"],
        "Nearby_Device_Count": unique_devices,
        "Nearby_Activity_Records": len(nearby_customers)
    })
result_df = pd.DataFrame(results)
result_df["Market_Gap_Score"] = (
    result_df["Nearby_Device_Count"].max()
    - result_df["Nearby_Device_Count"]
)
if result_df["Market_Gap_Score"].max() > 0:
    result_df["Market_Gap_Score"] = (
        result_df["Market_Gap_Score"]
        / result_df["Market_Gap_Score"].max() * 100
    ).round(2)
else:
    result_df["Market_Gap_Score"] = 0
def classify_gap(score):
    if score >= 60:
        return "High"
    elif score >= 30:
        return "Medium"
    else:
        return "Low"
result_df["Market_Gap_Level"] = (
    result_df["Market_Gap_Score"].apply(classify_gap)
)
result_df.to_csv(
    "data/store_market_gap_analysis.csv",
    index=False
)
plt.figure(figsize=(10, 6))
plt.bar(
    result_df["StoreName"],
    result_df["Market_Gap_Score"]
)
plt.title("GeoPulse: Store Market Gap Analysis")
plt.xlabel("Store Name")
plt.ylabel("Market Gap Score")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(
    "data/store_market_gap_chart.png",
    dpi=300
)
plt.show()
print("Store Market Gap Analysis completed!")
print(result_df)
print("CSV and chart saved successfully!")