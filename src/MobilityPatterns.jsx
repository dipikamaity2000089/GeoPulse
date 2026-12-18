
import { useEffect, useMemo, useState } from "react";

import {
  Activity,
  Users,
  Route,
  Repeat,
  Clock,
  RefreshCw,
  MapPin
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";

import { loadGlobalCSV } from "./csvLoader";

const panel = {
  background: "#111827",
  border: "1px solid #253247",
  borderRadius: "14px",
  padding: "20px",
  minWidth: 0
};

const muted = "#94A3B8";

const selectStyle = {
  background: "#1E293B",
  border: "1px solid #334155",
  color: "#E2E8F0",
  padding: "10px 12px",
  borderRadius: "8px",
  minWidth: "155px"
};

const num = (value) => {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
};

const format = (value) =>
  num(value).toLocaleString("en-IN", {
    maximumFractionDigits: 1
  });

const tableHeaderStyle = () => ({
  textAlign: "left",
  padding: "12px",
  color: muted,
  fontSize: "12px",
  borderBottom: "1px solid #334155"
});

const tableCellStyle = () => ({
  padding: "12px",
  borderBottom: "1px solid #253247"
});

// Extract individual areas from the available area columns.
function getAreas(row) {
  const values = [
    row?.Area,
    row?.Areas_Visited,
    row?.Store_A_Area,
    row?.Store_B_Area
  ];

  return values
    .filter(Boolean)
    .flatMap((value) =>
      String(value).split(/\s*->\s*|[,;|]/)
    )
    .map((value) => value.trim())
    .filter(Boolean);
}

// Apply country, city and area filters.
function matchesFilters(row, country, city, area) {
  if (
    country !== "All Countries" &&
    row?.Country !== country
  ) {
    return false;
  }

  if (
    city !== "All Cities" &&
    row?.City !== city
  ) {
    return false;
  }

  if (
    area !== "All Areas" &&
    !getAreas(row).includes(area)
  ) {
    return false;
  }

  return true;
}

// KPI card component.
function MetricCard({ icon, title, value, subtitle, color }) {
  return (
    <div style={panel}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center"
      }}>
        <span style={{ color: muted, fontSize: "13px" }}>
          {title}
        </span>

        <span style={{
          color,
          background: `${color}18`,
          padding: "9px",
          borderRadius: "10px"
        }}>
          {icon}
        </span>
      </div>

      <h2 style={{
        fontSize: "26px",
        margin: "14px 0 6px",
        color: "#F1F5F9"
      }}>
        {value}
      </h2>

      <span style={{ fontSize: "12px", color: muted }}>
        {subtitle}
      </span>
    </div>
  );
}

// Section heading component.
function SectionTitle({ title, subtitle }) {
  return (
    <div style={{ marginBottom: "18px" }}>
      <h3 style={{ margin: "0 0 7px", color: "#F1F5F9" }}>
        {title}
      </h3>

      <p style={{ margin: 0, color: muted, fontSize: "12px" }}>
        {subtitle}
      </p>
    </div>
  );
}

// Display long text in three lines with the complete text on hover.
function TruncatedText({ value, color = "#E2E8F0" }) {
  return (
    <div
      title={value || "—"}
      style={{
        maxWidth: "100%",
        minWidth: 0,
        whiteSpace: "normal",
        overflowWrap: "anywhere",
        color,
        lineHeight: "1.6"
      }}
    >
      <div style={{
        display: "-webkit-box",
        WebkitLineClamp: 3,
        WebkitBoxOrient: "vertical",
        overflow: "hidden"
      }}>
        {value || "—"}
      </div>
    </div>
  );
}

export default function MobilityPatterns() {
  const [journeys, setJourneys] = useState([]);
  const [transitions, setTransitions] = useState([]);
  const [hourly, setHourly] = useState([]);
  const [repeats, setRepeats] = useState([]);

  const [country, setCountry] = useState("All Countries");
  const [city, setCity] = useState("All Cities");
  const [area, setArea] = useState("All Areas");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Load the four global mobility datasets.
  useEffect(() => {
    let active = true;

    Promise.all([
      loadGlobalCSV("device_journey_sequences.csv"),
      loadGlobalCSV("store_transition_analysis.csv"),
      loadGlobalCSV("hourly_mobility_analysis.csv"),
      loadGlobalCSV("repeat_visit_analysis.csv")
    ])
      .then(([journeyData, transitionData, hourlyData, repeatData]) => {
        if (!active) return;

        setJourneys(journeyData);
        setTransitions(transitionData);
        setHourly(hourlyData);
        setRepeats(repeatData);
      })
      .catch((err) => {
        if (active) {
          setError(
            err.message || "Unable to load mobility data."
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  // Combine datasets for filter options.
  const allRows = useMemo(
    () => [...journeys, ...transitions, ...hourly, ...repeats],
    [journeys, transitions, hourly, repeats]
  );

  const countries = useMemo(
    () => [...new Set(
      allRows.map((row) => row.Country).filter(Boolean)
    )].sort(),
    [allRows]
  );

  const cities = useMemo(
    () => [...new Set(
      allRows
        .filter((row) =>
          country === "All Countries" ||
          row.Country === country
        )
        .map((row) => row.City)
        .filter(Boolean)
    )].sort(),
    [allRows, country]
  );

  const areas = useMemo(
    () => [...new Set(
      allRows
        .filter((row) =>
          (country === "All Countries" ||
            row.Country === country) &&
          (city === "All Cities" ||
            row.City === city)
        )
        .flatMap(getAreas)
    )].sort(),
    [allRows, country, city]
  );

  // Filter each dataset independently.
  const filteredJourneys = useMemo(
    () => journeys.filter((row) =>
      matchesFilters(row, country, city, area)
    ),
    [journeys, country, city, area]
  );

  const filteredTransitions = useMemo(
    () => transitions.filter((row) =>
      matchesFilters(row, country, city, area)
    ),
    [transitions, country, city, area]
  );

  const filteredHourly = useMemo(
    () => hourly.filter((row) =>
      matchesFilters(row, country, city, area)
    ),
    [hourly, country, city, area]
  );

  const filteredRepeats = useMemo(
    () => repeats.filter((row) =>
      matchesFilters(row, country, city, area)
    ),
    [repeats, country, city, area]
  );

  // Journey KPIs.
  const uniqueDevices = new Set(
    filteredJourneys
      .map((row) => row.Device_ID)
      .filter(Boolean)
  ).size;

  const totalJourneyVisits = filteredJourneys.reduce(
    (sum, row) => sum + num(row.Total_Visits),
    0
  );

  const averageStores = filteredJourneys.length
    ? filteredJourneys.reduce(
        (sum, row) => sum + num(row.Unique_Stores_Visited),
        0
      ) / filteredJourneys.length
    : 0;

  // Store transition KPI.
  const totalTransitions = filteredTransitions.reduce(
    (sum, row) => sum + num(row.Transition_Count),
    0
  );

  // Repeat visitor KPIs.
  const totalRepeatVisitors = filteredRepeats.reduce(
    (sum, row) => sum + num(row.Repeat_Visitors),
    0
  );

  const totalVisitors = filteredRepeats.reduce(
    (sum, row) => sum + num(row.Unique_Visitors),
    0
  );

  const repeatPercentage = totalVisitors
    ? (totalRepeatVisitors / totalVisitors) * 100
    : 0;

  // Group hourly visits.
  const hourlyData = useMemo(() => {
    const grouped = {};

    filteredHourly.forEach((row) => {
      const hour = row.Arrival_Hour;

      if (hour === undefined || hour === null || hour === "") {
        return;
      }

      grouped[hour] =
        (grouped[hour] || 0) + num(row.Total_Visits);
    });

    return Object.entries(grouped)
      .map(([hour, visits]) => ({
        hour: `${String(hour).padStart(2, "0")}:00`,
        visits,
        sort: num(hour)
      }))
      .sort((a, b) => a.sort - b.sort);
  }, [filteredHourly]);

  const peakHour = [...hourlyData].sort(
    (a, b) => b.visits - a.visits
  )[0];

  // Rank store transitions.
  const transitionData = useMemo(
    () => filteredTransitions
      .map((row) => ({
        from: row.Store_A || "Unknown",
        to: row.Store_B || "Unknown",
        fromArea: row.Store_A_Area || "",
        toArea: row.Store_B_Area || "",
        count: num(row.Transition_Count),
        devices: num(row.Unique_Devices),
        gap: num(row.Average_Gap_Hours)
      }))
      .sort((a, b) => b.count - a.count)
      .slice(0, 10),
    [filteredTransitions]
  );

  // Rank repeat visitor stores.
  const repeatData = useMemo(
    () => filteredRepeats
      .map((row) => ({
        store: row.Store_ID || "Unknown",
        visits: num(row.Total_Visits),
        visitors: num(row.Unique_Visitors),
        repeatVisitors: num(row.Repeat_Visitors),
        percentage: num(row.Repeat_Visitor_Percent)
      }))
      .sort((a, b) => b.percentage - a.percentage)
      .slice(0, 10),
    [filteredRepeats]
  );

  // Rank device journeys.
  const topJourneys = useMemo(
    () => [...filteredJourneys]
      .sort(
        (a, b) =>
          num(b.Total_Visits) - num(a.Total_Visits)
      )
      .slice(0, 10),
    [filteredJourneys]
  );

  // Reset all filters.
  function resetFilters() {
    setCountry("All Countries");
    setCity("All Cities");
    setArea("All Areas");
  }

  if (loading) {
    return (
      <div style={{ color: "#E2E8F0", padding: "30px" }}>
        Loading global mobility analytics...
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
    <div style={{
      display: "grid",
      gap: "22px",
      color: "#E2E8F0"
    }}>

      {/* Page Header */}
      <div>
        <h1 style={{ fontSize: "26px", margin: "0 0 8px" }}>
          Global Mobility Patterns
        </h1>

        <p style={{ color: muted, margin: 0 }}>
          Understand visitor journeys, movement between stores,
          hourly mobility and repeat visitation across locations.
        </p>
      </div>

      {/* Filters */}
      <div style={{
        ...panel,
        display: "flex",
        gap: "12px",
        flexWrap: "wrap",
        alignItems: "end"
      }}>
        <label style={{
          color: muted,
          fontSize: "12px",
          display: "grid",
          gap: "6px"
        }}>
          Country

          <select
            style={selectStyle}
            value={country}
            onChange={(e) => {
              setCountry(e.target.value);
              setCity("All Cities");
              setArea("All Areas");
            }}
          >
            <option>All Countries</option>

            {countries.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </label>

        <label style={{
          color: muted,
          fontSize: "12px",
          display: "grid",
          gap: "6px"
        }}>
          City

          <select
            style={selectStyle}
            value={city}
            onChange={(e) => {
              setCity(e.target.value);
              setArea("All Areas");
            }}
          >
            <option>All Cities</option>

            {cities.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </label>

        <label style={{
          color: muted,
          fontSize: "12px",
          display: "grid",
          gap: "6px"
        }}>
          Area

          <select
            style={selectStyle}
            value={area}
            onChange={(e) => setArea(e.target.value)}
          >
            <option>All Areas</option>

            {areas.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </label>

        <button
          onClick={resetFilters}
          style={{
            ...selectStyle,
            background: "#334155",
            cursor: "pointer"
          }}
        >
          <RefreshCw
            size={13}
            style={{ verticalAlign: "middle" }}
          />
          {" "}Reset Filters
        </button>
      </div>

      {/* KPI Cards */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(185px, 1fr))",
        gap: "14px"
      }}>
        <MetricCard
          icon={<Users size={18} />}
          title="Unique Devices"
          value={format(uniqueDevices)}
          subtitle="Distinct devices in journey data"
          color="#38BDF8"
        />

        <MetricCard
          icon={<Activity size={18} />}
          title="Journey Visits"
          value={format(totalJourneyVisits)}
          subtitle="Sum of visits in journey records"
          color="#13B8A6"
        />

        <MetricCard
          icon={<Route size={18} />}
          title="Store Transitions"
          value={format(totalTransitions)}
          subtitle="Total recorded store transitions"
          color="#818CF8"
        />

        <MetricCard
          icon={<Repeat size={18} />}
          title="Repeat Visitors"
          value={format(totalRepeatVisitors)}
          subtitle="Sum across filtered store records"
          color="#F59E0B"
        />

        <MetricCard
          icon={<Clock size={18} />}
          title="Peak Movement Hour"
          value={peakHour?.hour || "—"}
          subtitle={
            peakHour
              ? `${format(peakHour.visits)} visits`
              : "No hourly data available"
          }
          color="#F472B6"
        />

        <MetricCard
          icon={<MapPin size={18} />}
          title="Avg. Stores Visited"
          value={averageStores.toFixed(1)}
          subtitle="Average unique stores per device"
          color="#A78BFA"
        />
      </div>

      {/* Hourly Mobility Trends */}
      <div style={panel}>
        <SectionTitle
          title="Hourly Mobility Trends"
          subtitle="Total recorded visits by arrival hour"
        />

        {hourlyData.length ? (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={hourlyData}>
              <CartesianGrid
                stroke="#263448"
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis
                dataKey="hour"
                stroke={muted}
                tick={{ fill: muted, fontSize: 11 }}
              />

              <YAxis
                stroke={muted}
                tick={{ fill: muted, fontSize: 11 }}
              />

              <Tooltip
                contentStyle={{
                  background: "#111827",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  color: "#F1F5F9"
                }}
              />

              <Bar
                dataKey="visits"
                name="Total Visits"
                fill="#13B8A6"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p style={{ color: muted }}>
            No hourly data available.
          </p>
        )}
      </div>

      {/* Store-to-Store Transitions */}
      <div style={panel}>
        <SectionTitle
          title="Store-to-Store Transitions"
          subtitle="Most frequent movement pairs between stores"
        />

        {transitionData.length ? (
          <div style={{ overflowX: "auto" }}>
            <table style={{
              width: "100%",
              minWidth: "650px",
              borderCollapse: "collapse"
            }}>
              <thead>
                <tr>
                  {[
                    "Rank",
                    "Store A",
                    "Store B",
                    "Transitions",
                    "Unique Devices",
                    "Avg. Gap (Hours)"
                  ].map((heading) => (
                    <th key={heading} style={tableHeaderStyle()}>
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {transitionData.map((item, index) => (
                  <tr key={`${item.from}-${item.to}-${index}`}>
                    <td style={tableCellStyle()}>
                      {index + 1}
                    </td>

                    <td style={tableCellStyle()}>
                      {item.from}

                      {item.fromArea && (
                        <div style={{
                          color: muted,
                          fontSize: "11px"
                        }}>
                          {item.fromArea}
                        </div>
                      )}
                    </td>

                    <td style={{
                      ...tableCellStyle(),
                      color: "#38BDF8"
                    }}>
                      {item.to}

                      {item.toArea && (
                        <div style={{
                          color: muted,
                          fontSize: "11px"
                        }}>
                          {item.toArea}
                        </div>
                      )}
                    </td>

                    <td style={tableCellStyle()}>
                      {format(item.count)}
                    </td>

                    <td style={tableCellStyle()}>
                      {format(item.devices)}
                    </td>

                    <td style={tableCellStyle()}>
                      {item.gap.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p style={{ color: muted }}>
            No transition data for these filters.
          </p>
        )}
      </div>

      {/* Repeat Visitor Analysis */}
      <div style={panel}>
        <SectionTitle
          title="Repeat Visitor Analysis"
          subtitle="Stores ranked by repeat visitor percentage"
        />

        {repeatData.length ? (
          <>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart
                data={repeatData}
                layout="vertical"
                margin={{ left: 20, right: 25 }}
              >
                <CartesianGrid
                  stroke="#263448"
                  strokeDasharray="3 3"
                  horizontal={false}
                />

                <XAxis
                  type="number"
                  domain={[0, 100]}
                  stroke={muted}
                  tick={{ fill: muted, fontSize: 11 }}
                  unit="%"
                />

                <YAxis
                  type="category"
                  dataKey="store"
                  stroke={muted}
                  width={90}
                  tick={{ fill: muted, fontSize: 10 }}
                />

                <Tooltip
                  formatter={(value) => [
                    `${num(value).toFixed(2)}%`,
                    "Repeat Visitor %"
                  ]}
                  contentStyle={{
                    background: "#111827",
                    border: "1px solid #334155",
                    borderRadius: "8px",
                    color: "#F1F5F9"
                  }}
                />

                <Bar
                  dataKey="percentage"
                  name="Repeat Visitor %"
                  fill="#F59E0B"
                  radius={[0, 5, 5, 0]}
                />
              </BarChart>
            </ResponsiveContainer>

            <div style={{
              overflowX: "auto",
              marginTop: "18px"
            }}>
              <table style={{
                width: "100%",
                minWidth: "550px",
                borderCollapse: "collapse"
              }}>
                <thead>
                  <tr>
                    {[
                      "Store ID",
                      "Total Visits",
                      "Unique Visitors",
                      "Repeat Visitors",
                      "Repeat Visitor %"
                    ].map((heading) => (
                      <th key={heading} style={tableHeaderStyle()}>
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {repeatData.map((item, index) => (
                    <tr key={`${item.store}-${index}`}>
                      <td style={tableCellStyle()}>
                        {item.store}
                      </td>

                      <td style={tableCellStyle()}>
                        {format(item.visits)}
                      </td>

                      <td style={tableCellStyle()}>
                        {format(item.visitors)}
                      </td>

                      <td style={tableCellStyle()}>
                        {format(item.repeatVisitors)}
                      </td>

                      <td style={{
                        ...tableCellStyle(),
                        color: "#F59E0B"
                      }}>
                        {item.percentage.toFixed(2)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        ) : (
          <p style={{ color: muted }}>
            No repeat visitor data available.
          </p>
        )}
      </div>

      {/* Device Journey Analysis */}
      <div style={panel}>
        <SectionTitle
          title="Device Journey Analysis"
          subtitle="Devices with the highest number of recorded visits"
        />

        {topJourneys.length ? (
          <div style={{ overflowX: "auto" }}>
            <table style={{
              width: "100%",
              minWidth: "850px",
              borderCollapse: "collapse",
              tableLayout: "fixed"
            }}>
              <colgroup>
                <col style={{ width: "12%" }} />
                <col style={{ width: "9%" }} />
                <col style={{ width: "10%" }} />
                <col style={{ width: "34%" }} />
                <col style={{ width: "35%" }} />
              </colgroup>

              <thead>
                <tr>
                  {[
                    "Device ID",
                    "Total Visits",
                    "Unique Stores",
                    "Areas Visited",
                    "Store Journey"
                  ].map((heading) => (
                    <th key={heading} style={tableHeaderStyle()}>
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {topJourneys.map((row, index) => (
                  <tr key={`${row.Device_ID}-${index}`}>
                    <td style={{
                      ...tableCellStyle(),
                      verticalAlign: "top"
                    }}>
                      {row.Device_ID}
                    </td>

                    <td style={{
                      ...tableCellStyle(),
                      verticalAlign: "top"
                    }}>
                      {format(row.Total_Visits)}
                    </td>

                    <td style={{
                      ...tableCellStyle(),
                      verticalAlign: "top"
                    }}>
                      {format(row.Unique_Stores_Visited)}
                    </td>

                    <td style={{
                      ...tableCellStyle(),
                      verticalAlign: "top"
                    }}>
                      <TruncatedText
                        value={row.Areas_Visited}
                      />
                    </td>

                    <td style={{
                      ...tableCellStyle(),
                      verticalAlign: "top"
                    }}>
                      <TruncatedText
                        value={row.Store_Journey}
                        color="#38BDF8"
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p style={{ color: muted }}>
            No journey records available for the selected filters.
          </p>
        )}
      </div>

      {/* Mobility Summary */}
      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>
          Mobility Summary
        </h3>

        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "18px"
        }}>
          <div>
            <MapPin size={18} color="#13B8A6" />

            <h3 style={{ margin: "8px 0 4px" }}>
              {country}
            </h3>

            <p style={{
              color: muted,
              fontSize: "12px",
              margin: 0
            }}>
              Selected country
            </p>
          </div>

          <div>
            <MapPin size={18} color="#38BDF8" />

            <h3 style={{ margin: "8px 0 4px" }}>
              {city}
            </h3>

            <p style={{
              color: muted,
              fontSize: "12px",
              margin: 0
            }}>
              Selected city
            </p>
          </div>

          <div>
            <Activity size={18} color="#818CF8" />

            <h3 style={{ margin: "8px 0 4px" }}>
              {repeatPercentage.toFixed(2)}%
            </h3>

            <p style={{
              color: muted,
              fontSize: "12px",
              margin: 0
            }}>
              Repeat visitor percentage
            </p>
          </div>
        </div>
      </div>

      <p style={{
        color: muted,
        fontSize: "11px",
        lineHeight: 1.6,
        margin: 0
      }}>
        Note: Repeat visitor totals are summed across store records.
        The same visitor may appear at multiple stores, so these
        totals should not be interpreted as globally distinct people.
        Area filtering uses the available area fields in each dataset.
      </p>

    </div>
  );
}
