
import { useEffect, useMemo, useState } from "react";
import { loadGlobalCSV } from "./csvLoader";

const muted = "#94A3B8";

const cardStyle = {
  background: "#111827",
  border: "1px solid #253247",
  borderRadius: "12px",
  padding: "22px",
  minWidth: 0,
  boxSizing: "border-box",
};

function GlobalOverview() {
  const [recommendations, setRecommendations] = useState([]);
  const [journeys, setJourneys] = useState([]);
  const [repeatVisits, setRepeatVisits] = useState([]);
  const [hourlyData, setHourlyData] = useState([]);
  const [selectedCity, setSelectedCity] = useState("All Cities");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      loadGlobalCSV("store_location_recommendations.csv"),
      loadGlobalCSV("device_journey_sequences.csv"),
      loadGlobalCSV("repeat_visit_analysis.csv"),
      loadGlobalCSV("hourly_mobility_analysis.csv"),
    ])
      .then(([recommendationData, journeyData, repeatData, hourly]) => {
        setRecommendations(recommendationData);
        setJourneys(journeyData);
        setRepeatVisits(repeatData);
        setHourlyData(hourly);
      })
      .catch((err) => {
        console.error("Global overview error:", err);
        setError("Unable to load global analytics datasets.");
      })
      .finally(() => setLoading(false));
  }, []);

  const cities = useMemo(
    () =>
      [...new Set(recommendations.map((item) => item.City).filter(Boolean))]
        .sort(),
    [recommendations]
  );

  const filteredRecommendations = useMemo(
    () =>
      selectedCity === "All Cities"
        ? recommendations
        : recommendations.filter((item) => item.City === selectedCity),
    [recommendations, selectedCity]
  );

  const filteredJourneys = useMemo(
    () =>
      selectedCity === "All Cities"
        ? journeys
        : journeys.filter((item) => item.City === selectedCity),
    [journeys, selectedCity]
  );

  const filteredRepeatVisits = useMemo(
    () =>
      selectedCity === "All Cities"
        ? repeatVisits
        : repeatVisits.filter((item) => item.City === selectedCity),
    [repeatVisits, selectedCity]
  );

  const filteredHourly = useMemo(
    () =>
      selectedCity === "All Cities"
        ? hourlyData
        : hourlyData.filter((item) => item.City === selectedCity),
    [hourlyData, selectedCity]
  );

  const totalStores = filteredRecommendations.length;
  const totalDevices = filteredJourneys.length;

  const totalVisits = filteredRepeatVisits.reduce(
    (sum, item) => sum + Number(item.Total_Visits || 0),
    0
  );

  const averageDailyVisits = Math.round(totalVisits / 90);

  const countryCount = new Set(
    filteredRecommendations.map((item) => item.Country).filter(Boolean)
  ).size;

  const hourlySummary = useMemo(() => {
    const grouped = {};

    filteredHourly.forEach((item) => {
      const hour = Number(item.Arrival_Hour);

      if (!Number.isFinite(hour)) return;

      grouped[hour] =
        (grouped[hour] || 0) + Number(item.Total_Visits || 0);
    });

    return Object.entries(grouped)
      .map(([hour, visits]) => ({
        hour: Number(hour),
        visits,
      }))
      .sort((a, b) => a.hour - b.hour);
  }, [filteredHourly]);

  const maxHourlyVisits = Math.max(
    ...hourlySummary.map((item) => item.visits),
    1
  );

  const topStores = useMemo(
    () =>
      [...filteredRecommendations]
        .sort(
          (a, b) =>
            Number(b.Weighted_Score || 0) -
            Number(a.Weighted_Score || 0)
        )
        .slice(0, 5),
    [filteredRecommendations]
  );

  const formatNumber = (value) =>
    Number(value).toLocaleString("en-IN");

  if (loading) {
    return (
      <div style={{ color: muted, padding: "30px" }}>
        Loading global analytics...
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
    <div style={{ width: "100%", maxWidth: "1600px", margin: "0 auto" }}>

      {/* Dashboard Heading */}

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "18px",
          marginBottom: "26px",
        }}
      >
        <div>
          <h1
            style={{
              fontSize: "26px",
              fontWeight: 750,
              margin: "0 0 9px",
              color: "#F1F5F9",
            }}
          >
            Global Retail Intelligence
          </h1>

          <p
            style={{
              color: muted,
              margin: 0,
              fontSize: "14px",
              lineHeight: 1.6,
            }}
          >
            Monitor retail performance, customer mobility and location
            opportunities across your global network.
          </p>
        </div>

        <select
          value={selectedCity}
          onChange={(event) => setSelectedCity(event.target.value)}
          style={{
            background: "#111827",
            color: "#E2E8F0",
            border: "1px solid #334155",
            borderRadius: "8px",
            padding: "12px 16px",
            minWidth: "190px",
            fontSize: "13px",
            cursor: "pointer",
          }}
        >
          <option value="All Cities">All Cities</option>

          {cities.map((city) => (
            <option key={city} value={city}>
              {city}
            </option>
          ))}
        </select>
      </div>

      {/* KPI Cards */}

      <div
        style={{
          display: "grid",
          gridTemplateColumns:
            "repeat(auto-fit, minmax(min(100%, 185px), 1fr))",
          gap: "16px",
          marginBottom: "22px",
        }}
      >
        {[
          [
            "Countries",
            countryCount,
            "Geographic coverage",
            "🌍",
          ],
          [
            "Cities",
            selectedCity === "All Cities" ? cities.length : 1,
            "Selected locations",
            "⌖",
          ],
          [
            "Tracked Devices",
            formatNumber(totalDevices),
            "Unique mobility devices",
            "◉",
          ],
          [
            "Total Store Visits",
            formatNumber(totalVisits),
            "Recorded visits",
            "⇄",
          ],
          [
            "Active Stores",
            formatNumber(totalStores),
            "Retail locations",
            "▤",
          ],
          [
            "Avg Daily Visits",
            formatNumber(averageDailyVisits),
            "Across 90 days",
            "↗",
          ],
        ].map(([label, value, note, icon]) => (
          <div
            key={label}
            style={{
              ...cardStyle,
              minHeight: "145px",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span style={{ color: muted, fontSize: "13px" }}>
                {label}
              </span>

              <span style={{ fontSize: "19px", color: "#22D3EE" }}>
                {icon}
              </span>
            </div>

            <div>
              <div
                style={{
                  fontSize: "27px",
                  fontWeight: 750,
                  margin: "12px 0 5px",
                  color: "#F8FAFC",
                }}
              >
                {value}
              </div>

              <div style={{ color: muted, fontSize: "12px" }}>
                {note}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Analytics Cards */}

      <div
        style={{
          display: "grid",
          gridTemplateColumns:
            "repeat(auto-fit, minmax(min(100%, 420px), 1fr))",
          gap: "20px",
          alignItems: "stretch",
        }}
      >

        {/* Hourly Mobility */}

        <div
          style={{
            ...cardStyle,
            minHeight: "320px",
          }}
        >
          <h3
            style={{
              margin: "0 0 8px",
              fontSize: "17px",
            }}
          >
            Hourly Mobility Trends
          </h3>

          <p
            style={{
              color: muted,
              fontSize: "13px",
              margin: "0 0 22px",
            }}
          >
            Store visits grouped by arrival hour
          </p>

          {hourlySummary.length === 0 ? (
            <p style={{ color: muted }}>
              No hourly data available.
            </p>
          ) : (
            <>
              <div
                style={{
                  display: "flex",
                  alignItems: "end",
                  gap: "7px",
                  height: "185px",
                  paddingTop: "5px",
                }}
              >
                {hourlySummary.map((item) => (
                  <div
                    key={item.hour}
                    title={`${item.hour}:00 — ${formatNumber(item.visits)} visits`}
                    style={{
                      flex: 1,
                      minWidth: 0,
                      height: `${Math.max(
                        (item.visits / maxHourlyVisits) * 100,
                        3
                      )}%`,
                      background:
                        "linear-gradient(180deg, #22D3EE, #6366F1)",
                      borderRadius: "5px 5px 0 0",
                      transition: "height 0.3s ease",
                    }}
                  />
                ))}
              </div>

              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  color: muted,
                  fontSize: "10px",
                  marginTop: "12px",
                }}
              >
                <span>00:00</span>
                <span>06:00</span>
                <span>12:00</span>
                <span>18:00</span>
                <span>23:00</span>
              </div>
            </>
          )}

          <p
            style={{
              color: muted,
              fontSize: "11px",
              margin: "15px 0 0",
            }}
          >
            Distribution of recorded store arrivals throughout the day.
          </p>
        </div>

        {/* Network Snapshot */}

        <div
          style={{
            ...cardStyle,
            minHeight: "320px",
          }}
        >
          <h3
            style={{
              margin: "0 0 20px",
              fontSize: "17px",
            }}
          >
            Network Snapshot
          </h3>

          <div
            style={{
              display: "grid",
              gap: "0",
            }}
          >
            {[
              ["Observation Period", "90 Days"],
              ["Countries", countryCount],
              ["Cities", selectedCity === "All Cities" ? cities.length : 1],
              ["Retail Stores", formatNumber(totalStores)],
              [
                "Competitors",
                selectedCity === "All Cities"
                  ? "600"
                  : "60",
              ],
              ["Tracked Devices", formatNumber(totalDevices)],
            ].map(([label, value]) => (
              <div
                key={label}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "12px",
                  padding: "13px 0",
                  borderBottom: "1px solid #253247",
                  fontSize: "13px",
                }}
              >
                <span style={{ color: muted }}>{label}</span>

                <span
                  style={{
                    color: "#E2E8F0",
                    fontWeight: 650,
                    textAlign: "right",
                  }}
                >
                  {value}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Store Recommendations */}

      <div
        style={{
          ...cardStyle,
          marginTop: "22px",
          width: "100%",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: "12px",
            marginBottom: "18px",
          }}
        >
          <div>
            <h3
              style={{
                margin: "0 0 8px",
                fontSize: "17px",
              }}
            >
              Top Global Store Opportunities
            </h3>

            <p
              style={{
                color: muted,
                fontSize: "13px",
                margin: 0,
              }}
            >
              Highest location scores within the selected geographic scope.
            </p>
          </div>

          <span
            style={{
              background: "#1E293B",
              color: "#22D3EE",
              padding: "7px 11px",
              borderRadius: "7px",
              fontSize: "11px",
            }}
          >
            Top 5 Locations
          </span>
        </div>

        <div style={{ overflowX: "auto", width: "100%" }}>
          <table
            style={{
              width: "100%",
              minWidth: "600px",
              borderCollapse: "collapse",
              fontSize: "13px",
              textAlign: "left",
            }}
          >
            <thead>
              <tr style={{ color: muted }}>
                {[
                  "City Rank",
                  "City",
                  "Store ID",
                  "Score",
                  "Recommendation",
                ].map((heading) => (
                  <th
                    key={heading}
                    style={{
                      padding: "15px 12px",
                      fontWeight: 600,
                      borderBottom: "1px solid #334155",
                    }}
                  >
                    {heading}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {topStores.map((store) => (
                <tr
                  key={`${store.City}-${store.Store_ID}`}
                  style={{
                    borderBottom: "1px solid #253247",
                  }}
                >
                  <td style={{ padding: "15px 12px" }}>
                    {store.Location_Rank}
                  </td>

                  <td style={{ padding: "15px 12px" }}>
                    {store.City}
                  </td>

                  <td style={{ padding: "15px 12px" }}>
                    {store.Store_ID}
                  </td>

                  <td
                    style={{
                      padding: "15px 12px",
                      fontWeight: 750,
                      color: "#22D3EE",
                    }}
                  >
                    {Number(store.Weighted_Score).toFixed(2)}
                  </td>

                  <td style={{ padding: "15px 12px" }}>
                    <span
                      style={{
                        color:
                          store.Recommendation_Category === "High Potential"
                            ? "#22D3EE"
                            : "#CBD5E1",
                      }}
                    >
                      {store.Recommendation_Category}
                    </span>
                  </td>
                </tr>
              ))}

              {topStores.length === 0 && (
                <tr>
                  <td
                    colSpan="5"
                    style={{
                      padding: "20px",
                      color: muted,
                      textAlign: "center",
                    }}
                  >
                    No store recommendations available.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Data Note */}

      <p
        style={{
          color: muted,
          fontSize: "11px",
          marginTop: "18px",
          textAlign: "center",
        }}
      >
        Analytics are based on synthetic datasets generated for the GeoPulse project.
      </p>
    </div>
  );
}

export default GlobalOverview;
