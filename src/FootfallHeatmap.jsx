
import { useEffect, useMemo, useState } from "react";
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup,
  useMap,
} from "react-leaflet";
import { loadGlobalCSV } from "./csvLoader";

const panelStyle = {
  background: "#111827",
  border: "1px solid #253247",
  borderRadius: "12px",
  padding: "18px",
};

const textMuted = "#94A3B8";

const numberValue = (value) => {
  const number = Number(value);
  return Number.isFinite(number) ? number : 0;
};

function percentile(values, fraction) {
  if (!values.length) return 0;

  const index = Math.floor((values.length - 1) * fraction);
  return values[index];
}

function getColor(visits, thresholds) {
  if (visits >= thresholds.q75) return "#F43F5E";
  if (visits >= thresholds.q50) return "#F59E0B";
  if (visits >= thresholds.q25) return "#22D3EE";
  return "#64748B";
}

function MapBounds({ stores }) {
  const map = useMap();

  useEffect(() => {
    if (!stores.length) return;

    const bounds = stores
      .filter(
        (store) =>
          Number.isFinite(Number(store.Latitude)) &&
          Number.isFinite(Number(store.Longitude))
      )
      .map((store) => [
        Number(store.Latitude),
        Number(store.Longitude),
      ]);

    if (bounds.length === 1) {
      map.setView(bounds[0], 13);
    } else if (bounds.length > 1) {
      map.fitBounds(bounds, {
        padding: [35, 35],
        maxZoom: 13,
      });
    }
  }, [stores, map]);

  return null;
}

function FilterSelect({ label, value, options, onChange }) {
  return (
    <div style={{ display: "grid", gap: "6px" }}>
      <label style={{ color: textMuted, fontSize: "12px" }}>
        {label}
      </label>

      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        style={{
          background: "#1E293B",
          border: "1px solid #334155",
          color: "#E2E8F0",
          padding: "10px 12px",
          borderRadius: "8px",
          outline: "none",
          minWidth: "160px",
        }}
      >
        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </div>
  );
}

function MetricCard({ label, value, subtitle }) {
  return (
    <div style={panelStyle}>
      <div style={{ color: textMuted, fontSize: "13px" }}>
        {label}
      </div>

      <div
        style={{
          fontSize: "25px",
          fontWeight: 700,
          marginTop: "10px",
          color: "#F8FAFC",
        }}
      >
        {value}
      </div>

      {subtitle && (
        <div
          style={{
            color: textMuted,
            fontSize: "12px",
            marginTop: "5px",
          }}
        >
          {subtitle}
        </div>
      )}
    </div>
  );
}

export default function FootfallHeatmap() {
  const [stores, setStores] = useState([]);
  const [country, setCountry] = useState("All Countries");
  const [city, setCity] = useState("All Cities");
  const [area, setArea] = useState("All Areas");
  const [category, setCategory] = useState("All Categories");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadGlobalCSV("global_store_footfall.csv")
      .then((data) => {
        const validStores = data.filter((store) => {
          const latitude = Number(store.Latitude);
          const longitude = Number(store.Longitude);

          return (
            store.Store_ID &&
            Number.isFinite(latitude) &&
            Number.isFinite(longitude) &&
            latitude >= -90 &&
            latitude <= 90 &&
            longitude >= -180 &&
            longitude <= 180
          );
        });

        setStores(validStores);
      })
      .catch((err) => {
        console.error("Footfall loading error:", err);
        setError("Unable to load global footfall data.");
      })
      .finally(() => setLoading(false));
  }, []);

  const countries = useMemo(() => {
    const values = [
      ...new Set(stores.map((store) => store.Country).filter(Boolean)),
    ].sort();

    return ["All Countries", ...values];
  }, [stores]);

  const cities = useMemo(() => {
    const available = stores.filter(
      (store) =>
        country === "All Countries" || store.Country === country
    );

    const values = [
      ...new Set(available.map((store) => store.City).filter(Boolean)),
    ].sort();

    return ["All Cities", ...values];
  }, [stores, country]);

  const areas = useMemo(() => {
    const available = stores.filter(
      (store) =>
        (country === "All Countries" || store.Country === country) &&
        (city === "All Cities" || store.City === city)
    );

    const values = [
      ...new Set(available.map((store) => store.Area).filter(Boolean)),
    ].sort();

    return ["All Areas", ...values];
  }, [stores, country, city]);

  const categories = useMemo(() => {
    const available = stores.filter(
      (store) =>
        (country === "All Countries" || store.Country === country) &&
        (city === "All Cities" || store.City === city) &&
        (area === "All Areas" || store.Area === area)
    );

    const values = [
      ...new Set(
        available.map((store) => store.Store_Category).filter(Boolean)
      ),
    ].sort();

    return ["All Categories", ...values];
  }, [stores, country, city, area]);

  useEffect(() => {
    if (!cities.includes(city)) {
      setCity("All Cities");
    }
  }, [cities, city]);

  useEffect(() => {
    if (!areas.includes(area)) {
      setArea("All Areas");
    }
  }, [areas, area]);

  useEffect(() => {
    if (!categories.includes(category)) {
      setCategory("All Categories");
    }
  }, [categories, category]);

  const filteredStores = useMemo(
    () =>
      stores.filter(
        (store) =>
          (country === "All Countries" || store.Country === country) &&
          (city === "All Cities" || store.City === city) &&
          (area === "All Areas" || store.Area === area) &&
          (category === "All Categories" ||
            store.Store_Category === category)
      ),
    [stores, country, city, area, category]
  );

  const totalVisits = filteredStores.reduce(
    (sum, store) => sum + numberValue(store.Total_Visits),
    0
  );

  const totalVisitors = filteredStores.reduce(
    (sum, store) => sum + numberValue(store.Unique_Visitors),
    0
  );

  const totalDwellMinutes = filteredStores.reduce(
    (sum, store) => sum + numberValue(store.Total_Dwell_Minutes),
    0
  );

  const totalDwellRecords = filteredStores.reduce(
    (sum, store) => sum + numberValue(store.Dwell_Records),
    0
  );

  const averageVisits = filteredStores.length
    ? Math.round(totalVisits / filteredStores.length)
    : 0;

  const averageDwell = totalDwellRecords
    ? totalDwellMinutes / totalDwellRecords
    : 0;

  const visitValues = filteredStores
    .map((store) => numberValue(store.Total_Visits))
    .sort((a, b) => a - b);

  const thresholds = {
    q25: percentile(visitValues, 0.25),
    q50: percentile(visitValues, 0.50),
    q75: percentile(visitValues, 0.75),
  };

  const maxVisits = Math.max(...visitValues, 1);

  const busiestStore = filteredStores.reduce(
    (top, store) =>
      numberValue(store.Total_Visits) >
      numberValue(top?.Total_Visits)
        ? store
        : top,
    null
  );

  const topStores = useMemo(
    () =>
      [...filteredStores]
        .sort(
          (a, b) =>
            numberValue(b.Total_Visits) - numberValue(a.Total_Visits)
        )
        .slice(0, 10),
    [filteredStores]
  );

  const cityComparison = useMemo(() => {
    const grouped = {};

    filteredStores.forEach((store) => {
      const name = store.City || "Unknown";

      grouped[name] =
        (grouped[name] || 0) + numberValue(store.Total_Visits);
    });

    return Object.entries(grouped).sort((a, b) => b[1] - a[1]);
  }, [filteredStores]);

  if (loading) {
    return (
      <div style={{ color: "#E2E8F0", padding: "30px" }}>
        Loading global footfall data...
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ color: "#F87171", padding: "30px" }}>
        {error}
      </div>
    );
  }

  return (
    <div
      style={{
        color: "#E2E8F0",
        display: "grid",
        gap: "20px",
      }}
    >
      <div>
        <h1 style={{ fontSize: "25px", margin: "0 0 8px" }}>
          Global Footfall Heatmap
        </h1>

        <p style={{ color: textMuted, margin: 0 }}>
          Geographic store performance and visitor intensity
          across the global retail network.
        </p>
      </div>

      <div
        style={{
          ...panelStyle,
          display: "flex",
          flexWrap: "wrap",
          gap: "14px",
          alignItems: "end",
        }}
      >
        <FilterSelect
          label="Country"
          value={country}
          options={countries}
          onChange={(value) => {
            setCountry(value);
            setCity("All Cities");
            setArea("All Areas");
            setCategory("All Categories");
          }}
        />

        <FilterSelect
          label="City"
          value={city}
          options={cities}
          onChange={(value) => {
            setCity(value);
            setArea("All Areas");
            setCategory("All Categories");
          }}
        />

        <FilterSelect
          label="Area"
          value={area}
          options={areas}
          onChange={(value) => {
            setArea(value);
            setCategory("All Categories");
          }}
        />

        <FilterSelect
          label="Store Category"
          value={category}
          options={categories}
          onChange={setCategory}
        />

        <button
          onClick={() => {
            setCountry("All Countries");
            setCity("All Cities");
            setArea("All Areas");
            setCategory("All Categories");
          }}
          style={{
            background: "#334155",
            border: "1px solid #475569",
            borderRadius: "8px",
            padding: "10px 16px",
            color: "#F8FAFC",
            cursor: "pointer",
          }}
        >
          Reset Filters
        </button>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(175px, 1fr))",
          gap: "14px",
        }}
      >
        <MetricCard
          label="Stores on Map"
          value={filteredStores.length.toLocaleString("en-IN")}
        />

        <MetricCard
          label="Total Visits"
          value={totalVisits.toLocaleString("en-IN")}
        />

        <MetricCard
          label="Unique Visitors"
          value={totalVisitors.toLocaleString("en-IN")}
          subtitle="Summed across stores; visitors may visit multiple stores"
        />

        <MetricCard
          label="Average Visits / Store"
          value={averageVisits.toLocaleString("en-IN")}
        />

        <MetricCard
          label="Average Dwell Time"
          value={`${averageDwell.toFixed(1)} min`}
        />

        <MetricCard
          label="Busiest Store"
          value={busiestStore?.Store_ID || "—"}
          subtitle={
            busiestStore
              ? `${numberValue(busiestStore.Total_Visits).toLocaleString("en-IN")} visits`
              : "No stores available"
          }
        />
      </div>

      <div style={{ ...panelStyle, padding: "8px" }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            flexWrap: "wrap",
            gap: "10px",
            padding: "10px",
          }}
        >
          <div>
            <h3 style={{ margin: 0 }}>Store Footfall Map</h3>

            <p
              style={{
                color: textMuted,
                fontSize: "12px",
                margin: "5px 0 0",
              }}
            >
              Marker size represents visit volume. Colour represents
              relative footfall intensity in the selected view.
            </p>
          </div>

          <span style={{ color: textMuted, fontSize: "12px" }}>
            {filteredStores.length.toLocaleString("en-IN")} locations displayed
          </span>
        </div>

        {filteredStores.length === 0 ? (
          <div
            style={{
              margin: "10px",
              padding: "35px 20px",
              textAlign: "center",
              color: textMuted,
              background: "#1E293B",
              borderRadius: "8px",
            }}
          >
            <div style={{ fontSize: "18px", fontWeight: 600, color: "#E2E8F0" }}>
              No stores found
            </div>
            <p style={{ fontSize: "13px", marginBottom: 0 }}>
              Try changing or resetting your filters to view store locations.
            </p>
          </div>
        ) : (
          <div
            style={{
              height: "520px",
              width: "100%",
              borderRadius: "9px",
              overflow: "hidden",
            }}
          >
            <MapContainer
              center={[20, 0]}
              zoom={2}
              worldCopyJump
              style={{ height: "100%", width: "100%" }}
            >
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              />

              <MapBounds stores={filteredStores} />

              {filteredStores.map((store) => {
                const visits = numberValue(store.Total_Visits);
                const color = getColor(visits, thresholds);
                const radius = 4 + (visits / maxVisits) * 8;

                return (
                  <CircleMarker
                    key={store.Store_ID}
                    center={[
                      Number(store.Latitude),
                      Number(store.Longitude),
                    ]}
                    radius={radius}
                    pathOptions={{
                      color,
                      fillColor: color,
                      fillOpacity: 0.65,
                      weight: 1,
                    }}
                  >
                    <Popup>
                      <div style={{ minWidth: "175px" }}>
                        <strong>
                          {store.Store_Name || store.Store_ID}
                        </strong>
                        <br />
                        Store ID: {store.Store_ID}
                        <br />
                        City: {store.City}
                        <br />
                        Country: {store.Country}
                        <br />
                        Area: {store.Area}
                        <br />
                        Visits: {visits.toLocaleString("en-IN")}
                        <br />
                        Unique Visitors: {numberValue(
                          store.Unique_Visitors
                        ).toLocaleString("en-IN")}
                        <br />
                        Category: {store.Store_Category}
                        <br />
                        Average Dwell: {numberValue(
                          store.Average_Dwell_Minutes
                        ).toFixed(1)} min
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}
            </MapContainer>
          </div>
        )}

        {filteredStores.length > 0 && (
          <div
            style={{
              display: "flex",
              gap: "18px",
              flexWrap: "wrap",
              padding: "14px 10px 8px",
              alignItems: "center",
            }}
          >
            <span style={{ fontSize: "12px", color: textMuted }}>
              Footfall Intensity
            </span>

            {[
              ["#64748B", "Low"],
              ["#22D3EE", "Moderate"],
              ["#F59E0B", "High"],
              ["#F43F5E", "Very High"],
            ].map(([color, label]) => (
              <div
                key={label}
                style={{
                  display: "flex",
                  gap: "6px",
                  alignItems: "center",
                  fontSize: "12px",
                }}
              >
                <span
                  style={{
                    width: "10px",
                    height: "10px",
                    borderRadius: "50%",
                    background: color,
                    display: "inline-block",
                  }}
                />
                {label}
              </div>
            ))}
          </div>
        )}
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns:
            "repeat(auto-fit, minmax(min(100%, 350px), 1fr))",
          gap: "16px",
        }}
      >
        <div style={panelStyle}>
          <h3 style={{ marginTop: 0 }}>
            Top Stores by Footfall
          </h3>

          {topStores.length === 0 ? (
            <p style={{ color: textMuted, fontSize: "13px" }}>
              No store data available for the selected filters.
            </p>
          ) : (
            topStores.map((store, index) => (
              <div
                key={store.Store_ID}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "12px",
                  padding: "11px 0",
                  borderBottom:
                    index !== topStores.length - 1
                      ? "1px solid #253247"
                      : "none",
                }}
              >
                <span style={{ color: textMuted, width: "22px" }}>
                  {index + 1}
                </span>

                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: "14px", fontWeight: 600 }}>
                    {store.Store_Name || store.Store_ID}
                  </div>

                  <div
                    style={{
                      color: textMuted,
                      fontSize: "12px",
                      marginTop: "3px",
                    }}
                  >
                    {store.City} · {store.Store_Category}
                  </div>
                </div>

                <div style={{ fontWeight: 600, whiteSpace: "nowrap" }}>
                  {numberValue(store.Total_Visits).toLocaleString("en-IN")}
                </div>
              </div>
            ))
          )}
        </div>

        <div style={panelStyle}>
          <h3 style={{ marginTop: 0 }}>
            City-wise Footfall
          </h3>

          {cityComparison.length === 0 ? (
            <p style={{ color: textMuted, fontSize: "13px" }}>
              No city data available for the selected filters.
            </p>
          ) : (
            cityComparison.map(([name, visits]) => {
              const percentage = totalVisits
                ? (visits / totalVisits) * 100
                : 0;

              return (
                <div key={name} style={{ marginBottom: "16px" }}>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      gap: "10px",
                      fontSize: "13px",
                      marginBottom: "7px",
                    }}
                  >
                    <span>{name}</span>

                    <span style={{ color: textMuted }}>
                      {visits.toLocaleString("en-IN")} · {percentage.toFixed(1)}%
                    </span>
                  </div>

                  <div
                    style={{
                      height: "8px",
                      background: "#253247",
                      borderRadius: "10px",
                      overflow: "hidden",
                    }}
                  >
                    <div
                      style={{
                        width: `${percentage}%`,
                        height: "100%",
                        background: "#22D3EE",
                        borderRadius: "10px",
                      }}
                    />
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>

      <div
        style={{
          color: textMuted,
          fontSize: "11px",
          textAlign: "center",
          padding: "5px",
        }}
      >
        Footfall metrics are based on generated historical retail visit data.
        Unique visitor counts are summed across stores and may include the
        same device at multiple locations.
      </div>
    </div>
  );
}
