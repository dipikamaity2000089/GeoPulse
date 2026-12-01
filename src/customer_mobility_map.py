import pandas as pd
import folium
from folium.plugins import MarkerCluster
gps_df = pd.read_csv("data/gps_data.csv")
segment_df = pd.read_csv("data/customer_mobility_segmentation.csv")
df = gps_df.merge(
    segment_df[["DeviceID", "Mobility_Segment"]],
    on="DeviceID",
    how="left"
)
colors = {
    "Frequent Visitors": "green",
    "High Mobility Users": "red",
    "Low Mobility Users": "blue",
    "Occasional Visitors": "orange"
}
center_lat = df["Lat"].mean()
center_lon = df["Long"].mean()
min_lat = df["Lat"].min()
max_lat = df["Lat"].max()
min_lon = df["Long"].min()
max_lon = df["Long"].max()
mobility_map = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)

mobility_map.fit_bounds(
    [[min_lat, min_lon], [max_lat, max_lon]],
    padding=(40, 40),
    max_zoom=15
)
folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="© OpenStreetMap contributors, HOT",
    name="OpenStreetMap HOT",
    control=True
).add_to(mobility_map)
marker_cluster = MarkerCluster(
    name="Customer Mobility Clusters",
    options={
        "showCoverageOnHover": True,
        "zoomToBoundsOnClick": True,
        "spiderfyOnMaxZoom": True,
        "maxClusterRadius": 40
    }
).add_to(mobility_map)
for _, row in df.iterrows():
    segment = row["Mobility_Segment"]
    color = colors.get(segment, "gray")
    popup_html = f"""
    <b>Device ID:</b> {row['DeviceID']}<br>
    <b>Mobility Segment:</b> {segment}<br>
    <b>Latitude:</b> {row['Lat']}<br>
    <b>Longitude:</b> {row['Long']}
    """
    icon_html = f"""
    <div style="
        width: 14px;
        height: 14px;
        background-color: {color};
        border: 2px solid white;
        border-radius: 50%;
        box-shadow: 0 0 4px black;
    "></div>
    """
    folium.Marker(
        location=[row["Lat"], row["Long"]],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=f"{segment} | {row['DeviceID']}",
        icon=folium.DivIcon(
            html=icon_html,
            icon_size=(18, 18),
            icon_anchor=(9, 9)
        )
    ).add_to(marker_cluster)
legend_html = """
<div style="
position: fixed;
bottom: 40px;
left: 40px;
width: 220px;
background-color: white;
border: 2px solid gray;
border-radius: 8px;
padding: 12px;
z-index: 9999;
font-size: 14px;
">
<b>Customer Mobility Segments</b><br><br>
<span style="color:green;">●</span> Frequent Visitors<br>
<span style="color:red;">●</span> High Mobility Users<br>
<span style="color:blue;">●</span> Low Mobility Users<br>
<span style="color:orange;">●</span> Occasional Visitors<br><br>
<b>Tip:</b> Click clusters or zoom in
to explore individual GPS points.
</div>
"""
mobility_map.get_root().html.add_child(
    folium.Element(legend_html)
)
folium.LayerControl().add_to(mobility_map)
mobility_map.save("data/customer_mobility_map.html")
print("Customer Mobility Cluster Map created successfully!")
print("Map saved: data/customer_mobility_map.html")
print("Total GPS points:", len(df))
print("Total devices:", df["DeviceID"].nunique())