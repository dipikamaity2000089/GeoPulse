import pandas as pd
import folium
import math
gps_df = pd.read_csv("data/gps_data.csv")
stores_df = pd.read_csv("data/stores.csv")
gps_df = gps_df.dropna(subset=["Lat", "Long"])
stores_df = stores_df.dropna(subset=["StoreLat", "StoreLong"])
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
center_lat = stores_df["StoreLat"].mean()
center_lon = stores_df["StoreLong"].mean()
catchment_map = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)
folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="© OpenStreetMap contributors",
    name="OpenStreetMap",
).add_to(catchment_map)
radius_500m = folium.FeatureGroup(name="500m Catchment")
radius_1km = folium.FeatureGroup(name="1km Catchment")
radius_2km = folium.FeatureGroup(name="2km Catchment")
for _, store in stores_df.iterrows():
    store_lat = store["StoreLat"]
    store_lon = store["StoreLong"]
    distances = gps_df.apply(
        lambda row: calculate_distance(
            store_lat,
            store_lon,
            row["Lat"],
            row["Long"]
        ),
        axis=1
    )
    nearby_gps = gps_df[distances <= 0.5]
    nearby_1km = gps_df[distances <= 1.0]
    nearby_2km = gps_df[distances <= 2.0]
    customers_500m = nearby_gps["DeviceID"].nunique()
    customers_1km = nearby_1km["DeviceID"].nunique()
    customers_2km = nearby_2km["DeviceID"].nunique()
    popup_text = f"""
    <b>Store:</b> {store['StoreName']}<br>
    <b>Store ID:</b> {store['StoreID']}<br><br>
    <b>Unique Devices within 500m:</b> {customers_500m}<br>
    <b>Unique Devices within 1km:</b> {customers_1km}<br>
    <b>Unique Devices within 2km:</b> {customers_2km}
    """
    folium.Marker(
        location=[store_lat, store_lon],
        popup=folium.Popup(popup_text, max_width=300),
        tooltip=store["StoreName"],
        icon=folium.Icon(color="darkblue", icon="shopping-cart")
    ).add_to(catchment_map)
    folium.Circle(
        location=[store_lat, store_lon],
        radius=500,
        color="green",
        fill=True,
        fill_opacity=0.12,
        tooltip=f"500m | Unique devices: {customers_500m}"
    ).add_to(radius_500m)
    folium.Circle(
        location=[store_lat, store_lon],
        radius=1000,
        color="orange",
        fill=True,
        fill_opacity=0.10,
        tooltip=f"1km | Unique devices: {customers_1km}"
    ).add_to(radius_1km)
    folium.Circle(
        location=[store_lat, store_lon],
        radius=2000,
        color="red",
        fill=True,
        fill_opacity=0.07,
        tooltip=f"2km | Unique devices: {customers_2km}"
    ).add_to(radius_2km)
radius_500m.add_to(catchment_map)
radius_1km.add_to(catchment_map)
radius_2km.add_to(catchment_map)
folium.LayerControl(collapsed=False).add_to(catchment_map)
catchment_map.save("data/store_catchment_area_map.html")
print("Store Catchment Area Analysis completed!")
print("Map saved: data/store_catchment_area_map.html")
print("Stores analyzed:", len(stores_df))