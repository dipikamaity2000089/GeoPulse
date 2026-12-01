import pandas as pd
import folium
from folium.plugins import HeatMap
df = pd.read_csv("data/gps_data.csv")
df = df.dropna(subset=["Lat", "Long"])
center_lat = df["Lat"].mean()
center_lon = df["Long"].mean()
mobility_heatmap = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)
folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="© OpenStreetMap contributors",
    name="OpenStreetMap",
    control=True
).add_to(mobility_heatmap)
heat_data = df[["Lat", "Long"]].values.tolist()
HeatMap(
    heat_data,
    radius=25,
    blur=20,
    min_opacity=0.4,
    gradient={
        0.2: "blue",
        0.4: "cyan",
        0.6: "lime",
        0.8: "yellow",
        1.0: "red"
    }
).add_to(mobility_heatmap)
mobility_heatmap.fit_bounds(
    [
        [df["Lat"].min(), df["Long"].min()],
        [df["Lat"].max(), df["Long"].max()]
    ],
    padding=(30, 30)
)
title_html = """
<div style="
position: fixed;
top: 10px;
left: 50%;
transform: translateX(-50%);
z-index: 9999;
background: white;
padding: 10px 20px;
border-radius: 8px;
box-shadow: 0 2px 5px gray;
font-size: 18px;
font-weight: bold;
">
GeoPulse: Customer Mobility Heatmap
</div>
"""
mobility_heatmap.get_root().html.add_child(
    folium.Element(title_html)
)
mobility_heatmap.save(
    "data/customer_mobility_heatmap.html"
)
print("Customer Mobility Heatmap created successfully!")
print("Total GPS points:", len(df))
print("Map saved: data/customer_mobility_heatmap.html")