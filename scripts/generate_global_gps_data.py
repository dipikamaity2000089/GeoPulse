
from pathlib import Path
from datetime import datetime, timedelta
import random
import re
import pandas as pd

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "global_staging"

START_DATE = datetime(2026, 8, 1)
TOTAL_DAYS = 90

DEVICES_PER_CITY = 500
STORES_PER_CITY = 100
COMPETITORS_PER_CITY = 60

CATEGORIES = [
    "Supermarket",
    "Fashion",
    "Electronics",
    "Grocery",
    "Shopping Mall",
    "Home & Living",
    "Convenience Store",
    "Discount Retail",
    "Pharmacy",
    "Sports & Lifestyle"
]

COMPETITOR_TYPES = [
    "Supermarket",
    "Fashion",
    "Electronics",
    "Grocery",
    "Shopping Mall",
    "Home & Living",
    "Convenience Store",
    "Discount Retail"
]

AREAS = [
    "Central",
    "North",
    "South",
    "East",
    "West",
    "Urban Core",
    "Suburban North",
    "Suburban South",
    "Commercial District",
    "Residential Zone",
    "Transit Zone"
]

DEVICE_TYPES = ["Android", "iOS"]

CITIES = [
    {
        "country": "India",
        "region": "Karnataka",
        "city": "Bengaluru",
        "lat_min": 12.90,
        "lat_max": 13.10,
        "lon_min": 77.50,
        "lon_max": 77.70
    },
    {
        "country": "India",
        "region": "Maharashtra",
        "city": "Mumbai",
        "lat_min": 18.90,
        "lat_max": 19.20,
        "lon_min": 72.80,
        "lon_max": 73.00
    },
    {
        "country": "United Kingdom",
        "region": "England",
        "city": "London",
        "lat_min": 51.45,
        "lat_max": 51.58,
        "lon_min": -0.25,
        "lon_max": 0.05
    },
    {
        "country": "United Kingdom",
        "region": "England",
        "city": "Manchester",
        "lat_min": 53.40,
        "lat_max": 53.52,
        "lon_min": -2.30,
        "lon_max": -2.15
    },
    {
        "country": "United States",
        "region": "New York",
        "city": "New York",
        "lat_min": 40.65,
        "lat_max": 40.85,
        "lon_min": -74.05,
        "lon_max": -73.85
    },
    {
        "country": "United States",
        "region": "Illinois",
        "city": "Chicago",
        "lat_min": 41.80,
        "lat_max": 41.95,
        "lon_min": -87.75,
        "lon_max": -87.55
    },
    {
        "country": "United Arab Emirates",
        "region": "Dubai",
        "city": "Dubai",
        "lat_min": 25.05,
        "lat_max": 25.25,
        "lon_min": 55.10,
        "lon_max": 55.35
    },
    {
        "country": "Singapore",
        "region": "Singapore",
        "city": "Singapore",
        "lat_min": 1.25,
        "lat_max": 1.40,
        "lon_min": 103.75,
        "lon_max": 103.90
    },
    {
        "country": "Australia",
        "region": "New South Wales",
        "city": "Sydney",
        "lat_min": -33.95,
        "lat_max": -33.80,
        "lon_min": 151.10,
        "lon_max": 151.25
    }
]


def next_id_number(series):
    numbers = []

    for value in series.dropna().astype(str):
        match = re.search(r"(\d+)$", value)

        if match:
            numbers.append(int(match.group(1)))

    return max(numbers, default=0) + 1


def add_existing_geography(dataframe, default_country, default_region, default_city):
    result = dataframe.copy()

    for column in ["Country", "State_Region", "City", "Area"]:
        if column not in result.columns:
            result[column] = None

    result["Country"] = result["Country"].fillna(default_country)
    result["State_Region"] = result["State_Region"].fillna(default_region)
    result["City"] = result["City"].fillna(default_city)
    result["Area"] = result["Area"].fillna(result["District"])

    return result


def add_store_geography(dataframe, store_lookup):
    result = dataframe.copy()

    for column in ["Country", "State_Region", "City", "Area"]:
        result[column] = result["Store_ID"].map(store_lookup[column])

    return result


def generate_store_records(city_info, next_store, store_profiles):
    records = []
    store_ids = []
    store_weights = []

    for i in range(STORES_PER_CITY):
        store_id = f"ST{next_store:03d}"
        next_store += 1

        category = random.choice(CATEGORIES)
        area = random.choice(AREAS)

        latitude = round(
            random.uniform(city_info["lat_min"], city_info["lat_max"]), 6
        )

        longitude = round(
            random.uniform(city_info["lon_min"], city_info["lon_max"]), 6
        )

        area_sqft = random.randint(1500, 50000)
        capacity = int(area_sqft / random.uniform(25, 60))
        popularity = random.uniform(0.5, 2.5)

        opening_hour = random.choice([8, 9, 10])
        closing_hour = random.choice([20, 21, 22, 23])

        city_name = city_info["city"].replace(" ", "")
        category_name = category.replace(" ", "")

        store_name = f"{city_name}_{category_name}_{i + 1:03d}"

        profile = {
            "Store_Name": store_name,
            "Store_Category": category,
            "District": area,
            "Latitude": latitude,
            "Longitude": longitude,
            "Popularity": popularity,
            "Country": city_info["country"],
            "State_Region": city_info["region"],
            "City": city_info["city"],
            "Area": area
        }

        store_profiles[store_id] = profile
        store_ids.append(store_id)
        store_weights.append(popularity)

        records.append({
            "Store_ID": store_id,
            "Store_Name": store_name,
            "Store_Category": category,
            "District": area,
            "Latitude": latitude,
            "Longitude": longitude,
            "Store_Area_SqFt": area_sqft,
            "Estimated_Capacity": capacity,
            "Opening_Hour": f"{opening_hour:02d}:00",
            "Closing_Hour": f"{closing_hour:02d}:00",
            "Parking_Available": random.choice([True, False]),
            "Nearby_Transit_Access": random.choice([True, False]),
            "Popularity_Score": round(popularity, 2),
            "Store_Status": "Active",
            "Country": city_info["country"],
            "State_Region": city_info["region"],
            "City": city_info["city"],
            "Area": area
        })

    return records, store_ids, store_weights, next_store


def generate_competitor_records(city_info, next_competitor):
    records = []

    for i in range(COMPETITORS_PER_CITY):
        area = random.choice(AREAS)

        records.append({
            "Competitor_ID": f"COMP{next_competitor:03d}",
            "Competitor_Name": (
                f"{city_info['city'].replace(' ', '')}_Competitor_{i + 1:03d}"
            ),
            "Competitor_Category": random.choice(COMPETITOR_TYPES),
            "District": area,
            "Latitude": round(
                random.uniform(city_info["lat_min"], city_info["lat_max"]), 6
            ),
            "Longitude": round(
                random.uniform(city_info["lon_min"], city_info["lon_max"]), 6
            ),
            "Estimated_Size_SqFt": random.randint(1000, 40000),
            "Price_Segment": random.choice(
                ["Budget", "Mid-Range", "Premium"]
            ),
            "Parking_Available": random.choice([True, False]),
            "Country": city_info["country"],
            "State_Region": city_info["region"],
            "City": city_info["city"],
            "Area": area
        })

        next_competitor += 1

    return records, next_competitor


def generate_visit_and_ping_records(
    city_info,
    store_ids,
    store_weights,
    store_profiles,
    next_device,
    next_visit,
    next_ping
):
    visit_records = []
    ping_records = []
    generated_devices = []

    for device_number in range(DEVICES_PER_CITY):
        device_id = f"DEV{next_device:06d}"
        next_device += 1
        generated_devices.append(device_id)

        preferred_store = random.choices(
            store_ids,
            weights=store_weights,
            k=1
        )[0]

        device_type = random.choice(DEVICE_TYPES)

        for day in range(TOTAL_DAYS):
            current_date = START_DATE + timedelta(days=day)
            is_weekend = current_date.weekday() >= 5

            visit_probability = 0.17 if is_weekend else 0.12

            if random.random() > visit_probability:
                continue

            visits_per_day = random.choices(
                [1, 2, 3],
                weights=[80, 18, 2],
                k=1
            )[0]

            for visit_number in range(visits_per_day):
                if random.random() < 0.35:
                    store_id = preferred_store
                else:
                    store_id = random.choices(
                        store_ids,
                        weights=store_weights,
                        k=1
                    )[0]

                store = store_profiles[store_id]

                arrival_hour = random.choices(
                    [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
                    weights=[3, 5, 8, 10, 8, 7, 8, 10, 12, 13, 10, 6],
                    k=1
                )[0]

                arrival_time = current_date + timedelta(
                    hours=arrival_hour,
                    minutes=random.randint(0, 59)
                )

                dwell_minutes = random.randint(10, 180)

                departure_time = arrival_time + timedelta(
                    minutes=dwell_minutes
                )

                visit_id = f"VIS{next_visit:09d}"
                next_visit += 1

                ping_interval = random.choice([5, 10, 15])
                ping_count = max(2, dwell_minutes // ping_interval)

                time_slot = (
                    "Morning" if arrival_hour < 12
                    else "Afternoon" if arrival_hour < 17
                    else "Evening"
                )

                day_type = "Weekend" if is_weekend else "Weekday"

                visit_records.append({
                    "Visit_ID": visit_id,
                    "Device_ID": device_id,
                    "Store_ID": store_id,
                    "Store_Category": store["Store_Category"],
                    "District": store["District"],
                    "Arrival_Time": arrival_time,
                    "Departure_Time": departure_time,
                    "Dwell_Time_Minutes": dwell_minutes,
                    "Visit_Date": current_date.date(),
                    "Day_Of_Week": current_date.strftime("%A"),
                    "Day_Type": day_type,
                    "Arrival_Hour": arrival_hour,
                    "Time_Slot": time_slot,
                    "Visit_Sequence": 0,
                    "Repeat_Visit": False,
                    "Visit_Duration_Category": (
                        "Short" if dwell_minutes <= 30
                        else "Medium" if dwell_minutes <= 60
                        else "Long" if dwell_minutes <= 120
                        else "Extended"
                    ),
                    "Ping_Interval_Minutes": ping_interval,
                    "Previous_Store_ID": None,
                    "Previous_Visit_Time": None,
                    "Hours_Since_Previous_Visit": None,
                    "Country": city_info["country"],
                    "State_Region": city_info["region"],
                    "City": city_info["city"],
                    "Area": store["Area"]
                })

                for ping_number in range(ping_count):
                    ping_time = arrival_time + timedelta(
                        minutes=ping_number * ping_interval
                    )

                    if ping_time > departure_time:
                        break

                    latitude = store["Latitude"] + random.uniform(
                        -0.0012, 0.0012
                    )

                    longitude = store["Longitude"] + random.uniform(
                        -0.0012, 0.0012
                    )

                    ping_records.append({
                        "Ping_ID": f"PING{next_ping:010d}",
                        "Device_ID": device_id,
                        "Visit_ID": visit_id,
                        "Store_ID": store_id,
                        "Timestamp": ping_time,
                        "Latitude": round(latitude, 6),
                        "Longitude": round(longitude, 6),
                        "Location_Accuracy_Meters": random.randint(5, 50),
                        "Signal_Strength": random.randint(1, 5),
                        "Device_Type": device_type,
                        "Ping_Interval_Minutes": ping_interval,
                        "Day_Type": day_type,
                        "Time_Slot": time_slot,
                        "Country": city_info["country"],
                        "State_Region": city_info["region"],
                        "City": city_info["city"],
                        "Area": store["Area"]
                    })

                    next_ping += 1

    return (
        visit_records,
        ping_records,
        generated_devices,
        next_device,
        next_visit,
        next_ping
    )


def validate_datasets(
    stores,
    competitors,
    visits,
    pings,
    original_counts
):
    print("\nVALIDATING GLOBAL DATASETS")

    if stores["Store_ID"].duplicated().any():
        raise ValueError("Duplicate Store_ID values detected.")

    if competitors["Competitor_ID"].duplicated().any():
        raise ValueError("Duplicate Competitor_ID values detected.")

    if visits["Visit_ID"].duplicated().any():
        raise ValueError("Duplicate Visit_ID values detected.")

    if pings["Ping_ID"].duplicated().any():
        raise ValueError("Duplicate Ping_ID values detected.")

    store_ids = set(stores["Store_ID"])
    visit_ids = set(visits["Visit_ID"])

    if not set(visits["Store_ID"]).issubset(store_ids):
        raise ValueError("Visits contain unknown Store_ID values.")

    if not set(pings["Store_ID"]).issubset(store_ids):
        raise ValueError("GPS pings contain unknown Store_ID values.")

    if not set(pings["Visit_ID"]).issubset(visit_ids):
        raise ValueError("GPS pings contain unknown Visit_ID values.")

    if not stores["City"].notna().all():
        raise ValueError("Missing city values in stores.")

    if not competitors["City"].notna().all():
        raise ValueError("Missing city values in competitors.")

    if not visits["City"].notna().all():
        raise ValueError("Missing city values in visits.")

    if not pings["City"].notna().all():
        raise ValueError("Missing city values in GPS pings.")

    visit_store_lookup = visits.set_index("Visit_ID")["Store_ID"]
    visit_device_lookup = visits.set_index("Visit_ID")["Device_ID"]

    ping_store_check = pings["Visit_ID"].map(visit_store_lookup)
    ping_device_check = pings["Visit_ID"].map(visit_device_lookup)

    if not (ping_store_check == pings["Store_ID"]).all():
        raise ValueError("GPS ping and visit Store_ID values do not match.")

    if not (ping_device_check == pings["Device_ID"]).all():
        raise ValueError("GPS ping and visit Device_ID values do not match.")

    if len(stores) < original_counts["stores"]:
        raise ValueError("Original store records are missing.")

    if len(competitors) < original_counts["competitors"]:
        raise ValueError("Original competitor records are missing.")

    if len(visits) < original_counts["visits"]:
        raise ValueError("Original visit records are missing.")

    if len(pings) < original_counts["pings"]:
        raise ValueError("Original GPS ping records are missing.")

    print("Duplicate ID check: PASSED")
    print("Store relationship check: PASSED")
    print("Visit and GPS relationship check: PASSED")
    print("Geography check: PASSED")
    print("Original record count check: PASSED")


def main():
    print("=" * 65)
    print("GEOPULSE GLOBAL DATA GENERATOR")
    print("=" * 65)

    required_files = [
        "store_metadata.csv",
        "competitor_locations.csv",
        "store_visits.csv",
        "gps_pings.csv"
    ]

    for filename in required_files:
        file_path = RAW_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Required dataset not found: {file_path}"
            )

    print("\nReading original Chennai datasets...")

    stores = pd.read_csv(RAW_DIR / "store_metadata.csv")
    competitors = pd.read_csv(RAW_DIR / "competitor_locations.csv")
    visits = pd.read_csv(RAW_DIR / "store_visits.csv")
    pings = pd.read_csv(RAW_DIR / "gps_pings.csv")

    original_counts = {
        "stores": len(stores),
        "competitors": len(competitors),
        "visits": len(visits),
        "pings": len(pings)
    }

    print(f"Original stores: {len(stores):,}")
    print(f"Original competitors: {len(competitors):,}")
    print(f"Original visits: {len(visits):,}")
    print(f"Original GPS pings: {len(pings):,}")

    next_store = next_id_number(stores["Store_ID"])
    next_competitor = next_id_number(competitors["Competitor_ID"])
    next_device = next_id_number(visits["Device_ID"])
    next_visit = next_id_number(visits["Visit_ID"])
    next_ping = next_id_number(pings["Ping_ID"])

    new_store_records = []
    new_competitor_records = []
    new_visit_records = []
    new_ping_records = []

    store_profiles = {}
    generated_device_count = 0

    for city_info in CITIES:
        print(
            f"\nGenerating: {city_info['city']}, "
            f"{city_info['country']}"
        )

        city_stores, city_store_ids, city_weights, next_store = (
            generate_store_records(
                city_info,
                next_store,
                store_profiles
            )
        )

        new_store_records.extend(city_stores)

        city_competitors, next_competitor = generate_competitor_records(
            city_info,
            next_competitor
        )

        new_competitor_records.extend(city_competitors)

        (
            city_visits,
            city_pings,
            city_devices,
            next_device,
            next_visit,
            next_ping
        ) = generate_visit_and_ping_records(
            city_info,
            city_store_ids,
            city_weights,
            store_profiles,
            next_device,
            next_visit,
            next_ping
        )

        new_visit_records.extend(city_visits)
        new_ping_records.extend(city_pings)
        generated_device_count += len(city_devices)

        print(f"Stores generated: {len(city_stores):,}")
        print(f"Competitors generated: {len(city_competitors):,}")
        print(f"Devices generated: {len(city_devices):,}")
        print(f"Visits generated: {len(city_visits):,}")
        print(f"GPS pings generated: {len(city_pings):,}")

    print("\nCombining original and new datasets...")

    new_stores = pd.DataFrame(new_store_records)
    new_competitors = pd.DataFrame(new_competitor_records)
    new_visits = pd.DataFrame(new_visit_records)
    new_pings = pd.DataFrame(new_ping_records)

    stores = add_existing_geography(
        stores,
        "India",
        "Tamil Nadu",
        "Chennai"
    )

    competitors = add_existing_geography(
        competitors,
        "India",
        "Tamil Nadu",
        "Chennai"
    )

    all_stores = pd.concat(
        [stores, new_stores],
        ignore_index=True
    )

    all_competitors = pd.concat(
        [competitors, new_competitors],
        ignore_index=True
    )

    store_lookup = all_stores.set_index("Store_ID")[
        ["Country", "State_Region", "City", "Area"]
    ]

    visits["Arrival_Time"] = pd.to_datetime(visits["Arrival_Time"])
    visits["Departure_Time"] = pd.to_datetime(visits["Departure_Time"])

    new_visits["Arrival_Time"] = pd.to_datetime(
        new_visits["Arrival_Time"]
    )

    new_visits["Departure_Time"] = pd.to_datetime(
        new_visits["Departure_Time"]
    )

    new_visits = new_visits.sort_values(
        ["Device_ID", "Arrival_Time"]
    ).reset_index(drop=True)

    new_visits["Visit_Sequence"] = (
        new_visits.groupby("Device_ID").cumcount() + 1
    )

    new_visits["Repeat_Visit"] = (
        new_visits.groupby(
            ["Device_ID", "Store_ID"]
        ).cumcount() > 0
    )

    new_visits["Previous_Store_ID"] = (
        new_visits.groupby("Device_ID")["Store_ID"].shift(1)
    )

    new_visits["Previous_Visit_Time"] = (
        new_visits.groupby("Device_ID")["Arrival_Time"].shift(1)
    )

    new_visits["Hours_Since_Previous_Visit"] = (
        (
            new_visits["Arrival_Time"]
            - new_visits["Previous_Visit_Time"]
        ).dt.total_seconds() / 3600
    ).round(2)

    new_visits = add_store_geography(new_visits, store_lookup)
    new_pings = add_store_geography(new_pings, store_lookup)

    all_visits = add_store_geography(visits, store_lookup)
    all_pings = add_store_geography(pings, store_lookup)

    all_visits = pd.concat(
        [all_visits, new_visits],
        ignore_index=True
    )

    all_pings = pd.concat(
        [all_pings, new_pings],
        ignore_index=True
    )

    datasets = {
        "store_metadata.csv": all_stores,
        "competitor_locations.csv": all_competitors,
        "store_visits.csv": all_visits,
        "gps_pings.csv": all_pings
    }

    validate_datasets(
        all_stores,
        all_competitors,
        all_visits,
        all_pings,
        original_counts
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\nSaving validated datasets to global_staging...")

    for filename, dataframe in datasets.items():
        output_path = OUTPUT_DIR / filename

        dataframe.to_csv(
            output_path,
            index=False
        )

        print(f"Saved: {output_path}")

    print("\n" + "=" * 65)
    print("GLOBAL DATA GENERATION SUMMARY")
    print("=" * 65)

    print(f"Total cities: {len(CITIES) + 1}")
    print(f"Total stores: {len(all_stores):,}")
    print(f"Total competitors: {len(all_competitors):,}")
    print(f"New devices generated: {generated_device_count:,}")
    print(f"Total devices in visits: {all_visits['Device_ID'].nunique():,}")
    print(f"Total visits: {len(all_visits):,}")
    print(f"Total GPS pings: {len(all_pings):,}")

    print("\nCITY-WISE STORE COUNTS")

    print(
        all_stores.groupby(
            ["Country", "City"]
        ).size().to_string()
    )

    print("\nCITY-WISE COMPETITOR COUNTS")

    print(
        all_competitors.groupby(
            ["Country", "City"]
        ).size().to_string()
    )

    print("\nORIGINAL CHENNAI RECORD COUNTS")

    print(f"Stores: {original_counts['stores']:,}")
    print(f"Competitors: {original_counts['competitors']:,}")
    print(f"Visits: {original_counts['visits']:,}")
    print(f"GPS pings: {original_counts['pings']:,}")

    print("\nGLOBAL DATA GENERATION COMPLETED")
    print("Original data/raw files were not overwritten.")
    print(f"Output folder: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
