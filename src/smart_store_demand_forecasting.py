import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
gps_df = pd.read_csv("data/gps_data.csv")
gps_df["Timestamp"] = pd.to_datetime(gps_df["Timestamp"])
gps_df["Date"] = gps_df["Timestamp"].dt.date
gps_df["Hour"] = gps_df["Timestamp"].dt.hour
stores_df = pd.read_csv("data/stores.csv")
results = []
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
for _, store in stores_df.iterrows():
    distances = haversine(
        gps_df["Lat"].values,
        gps_df["Long"].values,
        store["StoreLat"],
        store["StoreLong"]
    )
    nearby = gps_df.loc[distances <= 0.5].copy()
    if nearby.empty:
        continue
    hourly = (
        nearby.groupby(["Date", "Hour"])["DeviceID"]
        .nunique()
        .reset_index(name="Customer_Activity")
    )
    hourly["StoreName"] = store["StoreName"]
    hourly["Predicted_Demand"] = (
        hourly["Customer_Activity"].shift(1)
    )
    hourly["Predicted_Demand"] = (
        hourly["Predicted_Demand"].fillna(
            hourly["Customer_Activity"]
        )
    )
    results.append(hourly)
if not results:
    raise ValueError(
        "No GPS activity found within 500 meters of any store."
    )
forecast_df = pd.concat(results, ignore_index=True)
forecast_df.to_csv(
    "data/smart_store_demand_forecast.csv",
    index=False
)
summary = (
    forecast_df.groupby("StoreName")
    [["Customer_Activity", "Predicted_Demand"]]
    .mean()
    .reset_index()
)
x = np.arange(len(summary))
width = 0.35
plt.figure(figsize=(12, 6))
plt.bar(
    x - width / 2,
    summary["Customer_Activity"],
    width,
    label="Actual Activity"
)
plt.bar(
    x + width / 2,
    summary["Predicted_Demand"],
    width,
    label="Predicted Activity"
)
plt.xticks(x, summary["StoreName"], rotation=45, ha="right")
plt.title("GeoPulse: Store Demand Forecasting")
plt.xlabel("Store Name")
plt.ylabel("Average Unique Devices per Hour")
plt.legend()
plt.tight_layout()
plt.savefig(
    "data/smart_store_demand_forecast_chart.png",
    dpi=300
)
plt.show()
print("Smart Store Demand Forecasting completed!")
print(summary)
print("CSV and chart saved successfully!")