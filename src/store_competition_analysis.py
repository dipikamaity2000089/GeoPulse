import pandas as pd
import folium
import math
stores = pd.read_csv("data/stores.csv")
def calculate_distance(lat1, lon1, lat2, lon2):
    earth_radius = 6371
    lat1, lon1, lat2, lon2 = map(
        math.radians,
        [lat1, lon1, lat2, lon2]
    )
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius * c
results = []
for i, store1 in stores.iterrows():
    distances = []
    for j, store2 in stores.iterrows():
        if i == j:
            continue
        distance = calculate_distance(
            store1["StoreLat"],
            store1["StoreLong"],
            store2["StoreLat"],
            store2["StoreLong"]
        )
        distances.append({
            "Competitor_Store": store2["StoreName"],
            "Distance_KM": distance
        })
    nearest = min(
        distances,
        key=lambda x: x["Distance_KM"]
    )
    if nearest["Distance_KM"] < 1:
        competition_level = "High"
    elif nearest["Distance_KM"] <= 3:
        competition_level = "Medium"
    else:
        competition_level = "Low"
    results.append({
        "StoreName": store1["StoreName"],
        "Nearest_Competitor": nearest["Competitor_Store"],
        "Nearest_Competitor_Distance_KM": round(
            nearest["Distance_KM"], 2
        ),
        "Competition_Level": competition_level
    })
result_df = pd.DataFrame(results)
result_df.to_csv(
    "data/store_competition_analysis.csv",
    index=False
)
print("\nSTORE COMPETITION ANALYSIS")
print("=" * 60)
print(result_df.to_string(index=False))
center_lat = stores["StoreLat"].mean()
center_lon = stores["StoreLong"].mean()
competition_map = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)
folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="© OpenStreetMap contributors",
    name="OpenStreetMap"
).add_to(competition_map)
colors = {
    "High": "red",
    "Medium": "orange",
    "Low": "green"
}
for _, row in result_df.iterrows():
    store = stores[
        stores["StoreName"] == row["StoreName"]
    ].iloc[0]
    competitor = stores[
        stores["StoreName"] == row["Nearest_Competitor"]
    ].iloc[0]
    color = colors[row["Competition_Level"]]
    popup_html = f"""
    <b>Store:</b> {row['StoreName']}<br>
    <b>Nearest Competitor:</b> {row['Nearest_Competitor']}<br>
    <b>Distance:</b> {row['Nearest_Competitor_Distance_KM']} KM<br>
    <b>Competition Level:</b> {row['Competition_Level']}
    """
    folium.Marker(
        location=[store["StoreLat"], store["StoreLong"]],
        popup=folium.Popup(popup_html, max_width=300),
        tooltip=row["StoreName"],
        icon=folium.Icon(color=color, icon="shopping-cart")
    ).add_to(competition_map)
    folium.PolyLine(
        locations=[
            [store["StoreLat"], store["StoreLong"]],
            [competitor["StoreLat"], competitor["StoreLong"]]
        ],
        color=color,
        weight=3,
        opacity=0.7,
        tooltip=f"Distance: {row['Nearest_Competitor_Distance_KM']} KM"
    ).add_to(competition_map)
legend_html = """
<div style="
position: fixed;
bottom: 35px;
left: 35px;
background: white;
padding: 12px;
border: 2px solid gray;
border-radius: 8px;
z-index: 9999;
font-size: 14px;
">
<b>Store Competition Level</b><br>
🔴 High: Under 1 KM<br>
🟠 Medium: 1–3 KM<br>
🟢 Low: Over 3 KM
</div>
"""
competition_map.get_root().html.add_child(
    folium.Element(legend_html)
)
competition_map.save(
    "data/store_competition_map.html"
)
print("\nCompetition analysis completed successfully!")
print("CSV saved: data/store_competition_analysis.csv")
print("Map saved: data/store_competition_map.html")