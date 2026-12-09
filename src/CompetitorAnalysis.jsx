
import React, { useEffect, useMemo, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend
} from "recharts";

import {
  Store,
  MapPin,
  Target,
  Layers,
  Search,
  Navigation,
  Building2,
  ParkingCircle
} from "lucide-react";

import { loadCSV } from "./csvLoader";

const COLORS = [
  "#13B8A6",
  "#38BDF8",
  "#818CF8",
  "#F59E0B",
  "#F472B6",
  "#A78BFA",
  "#34D399",
  "#FB923C"
];

const panel = {
  background: "#111827",
  border: "1px solid #253247",
  borderRadius: "14px",
  padding: "20px"
};

const muted = "#94A3B8";

const tooltipStyle = {
  backgroundColor: "#1E293B",
  border: "1px solid #334155",
  borderRadius: "8px",
  color: "#F8FAFC"
};

function number(value) {
  const result = Number(value);
  return Number.isFinite(result) ? result : 0;
}

function MetricCard({ title, value, subtitle, icon: Icon, color }) {
  return (
    <div
      style={{
        ...panel,
        minHeight: "140px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between"
      }}
    >
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center"
      }}>
        <span style={{ color: muted, fontSize: "14px" }}>
          {title}
        </span>

        <div style={{
          background: `${color}18`,
          color,
          padding: "11px",
          borderRadius: "12px"
        }}>
          <Icon size={21} />
        </div>
      </div>

      <div>
        <h2 style={{
          fontSize: "30px",
          margin: "12px 0 5px",
          color: "#F8FAFC"
        }}>
          {value}
        </h2>

        <span style={{ color: muted, fontSize: "12px" }}>
          {subtitle}
        </span>
      </div>
    </div>
  );
}

function CompetitorAnalysis() {
  const [proximity, setProximity] = useState([]);
  const [competitors, setCompetitors] = useState([]);
  const [stores, setStores] = useState([]);

  const [search, setSearch] = useState("");
  const [districtFilter, setDistrictFilter] = useState("All Districts");
  const [categoryFilter, setCategoryFilter] = useState("All Categories");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      loadCSV("competitor_proximity_analysis.csv"),
      loadCSV("competitor_locations.csv"),
      loadCSV("store_metadata.csv")
    ])
      .then(([proximityData, competitorData, storeData]) => {
        setProximity(proximityData);
        setCompetitors(competitorData);
        setStores(storeData);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Competitor data loading failed:", err);
        setError("Unable to load competitor datasets. Please check the CSV files in public/data.");
        setLoading(false);
      });
  }, []);

  const storeMap = useMemo(() => {
    return Object.fromEntries(
      stores.map(store => [store.Store_ID, store])
    );
  }, [stores]);

  const competitorMap = useMemo(() => {
    return Object.fromEntries(
      competitors.map(item => [item.Competitor_ID, item])
    );
  }, [competitors]);

  const enrichedData = useMemo(() => {
    return proximity.map(item => {
      const store = storeMap[item.Store_ID] || {};
      const competitor = competitorMap[item.Nearest_Competitor_ID] || {};

      return {
        ...item,
        Store_Name: store.Store_Name || item.Store_ID,
        Store_Category: store.Store_Category || "Unknown",
        District: store.District || "Unknown",
        Competitor_Name: competitor.Competitor_Name || item.Nearest_Competitor_ID,
        Competitor_Category: competitor.Competitor_Category || "Unknown",
        Distance: number(item.Nearest_Competitor_Distance_KM),
        Within1: number(item.Competitors_Within_1_KM),
        Within3: number(item.Competitors_Within_3_KM),
        Within5: number(item.Competitors_Within_5_KM)
      };
    });
  }, [proximity, storeMap, competitorMap]);

  const filteredData = useMemo(() => {
    return enrichedData.filter(item => {
      const matchesSearch =
        `${item.Store_ID} ${item.Store_Name} ${item.Nearest_Competitor_ID} ${item.Competitor_Name}`
          .toLowerCase()
          .includes(search.toLowerCase());

      const matchesDistrict =
        districtFilter === "All Districts" ||
        item.District === districtFilter;

      const matchesCategory =
        categoryFilter === "All Categories" ||
        item.Store_Category === categoryFilter;

      return matchesSearch && matchesDistrict && matchesCategory;
    });
  }, [enrichedData, search, districtFilter, categoryFilter]);

  const metrics = useMemo(() => {
    const total = filteredData.length;

    const averageDistance = total
      ? filteredData.reduce((sum, item) => sum + item.Distance, 0) / total
      : 0;

    const withinOne = filteredData.filter(item => item.Within1 > 0).length;

    const highestThree = filteredData.length
      ? Math.max(...filteredData.map(item => item.Within3))
      : 0;

    return {
      total,
      averageDistance,
      withinOne,
      highestThree
    };
  }, [filteredData]);

  const topStores = useMemo(() => {
    return [...filteredData]
      .sort((a, b) => b.Within3 - a.Within3)
      .slice(0, 10)
      .map(item => ({
        ...item,
        chartName: item.Store_ID
      }));
  }, [filteredData]);

  const categoryData = useMemo(() => {
    const counts = {};

    competitors.forEach(item => {
      const category = item.Competitor_Category || "Unknown";
      counts[category] = (counts[category] || 0) + 1;
    });

    return Object.entries(counts)
      .map(([name, value]) => ({ name, value }))
      .sort((a, b) => b.value - a.value);
  }, [competitors]);

  const districtData = useMemo(() => {
    const counts = {};

    competitors.forEach(item => {
      const district = item.District || "Unknown";
      counts[district] = (counts[district] || 0) + 1;
    });

    return Object.entries(counts)
      .map(([district, count]) => ({
        district,
        count
      }))
      .sort((a, b) => b.count - a.count);
  }, [competitors]);

  const priceData = useMemo(() => {
    const counts = {};

    competitors.forEach(item => {
      const segment = item.Price_Segment || "Unknown";
      counts[segment] = (counts[segment] || 0) + 1;
    });

    return Object.entries(counts).map(([name, value]) => ({
      name,
      value
    }));
  }, [competitors]);

  const districts = useMemo(() => {
    return [
      "All Districts",
      ...new Set(stores.map(item => item.District).filter(Boolean))
    ];
  }, [stores]);

  const categories = useMemo(() => {
    return [
      "All Categories",
      ...new Set(stores.map(item => item.Store_Category).filter(Boolean))
    ];
  }, [stores]);

  const tableHeader = {
    padding: "13px 12px",
    textAlign: "left",
    color: "#94A3B8",
    fontSize: "12px",
    borderBottom: "1px solid #253247",
    whiteSpace: "nowrap"
  };

  const tableCell = {
    padding: "13px 12px",
    color: "#E2E8F0",
    fontSize: "13px",
    borderBottom: "1px solid #253247",
    whiteSpace: "nowrap"
  };

  if (loading) {
    return (
      <div style={{ padding: "40px", color: "#CBD5E1" }}>
        Loading Competitor Analysis...
      </div>
    );
  }

  if (error) {
    return (
      <div style={{
        margin: "25px",
        padding: "25px",
        background: "#111827",
        border: "1px solid #7F1D1D",
        borderRadius: "12px",
        color: "#FCA5A5"
      }}>
        {error}
      </div>
    );
  }

  return (
    <div style={{
      padding: "30px",
      color: "#F8FAFC",
      minHeight: "100vh"
    }}>

      <div style={{ marginBottom: "25px" }}>
        <h1 style={{ fontSize: "30px", margin: "0 0 8px" }}>
          Competitor Analysis
        </h1>

        <p style={{ color: muted, margin: 0 }}>
          Evaluate competitive pressure and competitor proximity across retail locations
        </p>
      </div>

      {/* FILTERS */}

      <div style={{
        display: "flex",
        gap: "12px",
        flexWrap: "wrap",
        marginBottom: "25px"
      }}>

        <div style={{ position: "relative", flex: "1", minWidth: "220px" }}>
          <Search
            size={18}
            color={muted}
            style={{
              position: "absolute",
              left: "13px",
              top: "14px"
            }}
          />

          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search store or competitor..."
            style={{
              width: "100%",
              boxSizing: "border-box",
              padding: "13px 13px 13px 40px",
              background: "#1E293B",
              border: "1px solid #334155",
              borderRadius: "9px",
              color: "#F8FAFC",
              fontSize: "14px"
            }}
          />
        </div>

        <select
          value={districtFilter}
          onChange={e => setDistrictFilter(e.target.value)}
          style={{
            padding: "12px",
            background: "#1E293B",
            border: "1px solid #334155",
            borderRadius: "9px",
            color: "#F8FAFC"
          }}
        >
          {districts.map(item => (
            <option key={item} value={item}>{item}</option>
          ))}
        </select>

        <select
          value={categoryFilter}
          onChange={e => setCategoryFilter(e.target.value)}
          style={{
            padding: "12px",
            background: "#1E293B",
            border: "1px solid #334155",
            borderRadius: "9px",
            color: "#F8FAFC"
          }}
        >
          {categories.map(item => (
            <option key={item} value={item}>{item}</option>
          ))}
        </select>
      </div>

      {/* KPI CARDS */}

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
        gap: "16px",
        marginBottom: "25px"
      }}>

        <MetricCard
          title="Stores Analyzed"
          value={metrics.total.toLocaleString("en-IN")}
          subtitle="Matching current filters"
          icon={Store}
          color="#38BDF8"
        />

        <MetricCard
          title="Average Nearest Distance"
          value={`${metrics.averageDistance.toFixed(3)} km`}
          subtitle="Average distance to nearest competitor"
          icon={Navigation}
          color="#13B8A6"
        />

        <MetricCard
          title="Stores Within 1 km"
          value={metrics.withinOne.toLocaleString("en-IN")}
          subtitle="Stores with at least one nearby competitor"
          icon={Target}
          color="#A78BFA"
        />

        <MetricCard
          title="Highest Competitor Count"
          value={metrics.highestThree}
          subtitle="Maximum competitors within 3 km"
          icon={Layers}
          color="#F59E0B"
        />
      </div>

      {/* CHART ROW 1 */}

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
        gap: "20px",
        marginBottom: "20px"
      }}>

        <div style={panel}>
          <h3 style={{ marginTop: 0 }}>
            Top Stores by Competitor Concentration
          </h3>

          <p style={{ color: muted, fontSize: "12px" }}>
            Number of competitors within 3 km
          </p>

          <div style={{ height: "330px" }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={topStores}
                margin={{ top: 10, right: 15, left: -15, bottom: 5 }}
              >
                <CartesianGrid stroke="#253247" strokeDasharray="3 3" />

                <XAxis
                  dataKey="chartName"
                  tick={{ fill: muted, fontSize: 11 }}
                />

                <YAxis
                  allowDecimals={false}
                  tick={{ fill: muted, fontSize: 11 }}
                />

                <Tooltip contentStyle={tooltipStyle} />

                <Bar
                  dataKey="Within3"
                  name="Competitors within 3 km"
                  fill="#13B8A6"
                  radius={[5, 5, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div style={panel}>
          <h3 style={{ marginTop: 0 }}>
            Competitor Category Distribution
          </h3>

          <p style={{ color: muted, fontSize: "12px" }}>
            Distribution across all competitor locations
          </p>

          <div style={{ height: "330px" }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={categoryData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="45%"
                  outerRadius={105}
                  innerRadius={58}
                  paddingAngle={2}
                >
                  {categoryData.map((item, index) => (
                    <Cell
                      key={item.name}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>

                <Tooltip contentStyle={tooltipStyle} />

                <Legend
                  wrapperStyle={{
                    color: "#CBD5E1",
                    fontSize: "11px"
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* CHART ROW 2 */}

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
        gap: "20px",
        marginBottom: "25px"
      }}>

        <div style={panel}>
          <h3 style={{ marginTop: 0 }}>
            Competitor Distribution by District
          </h3>

          <p style={{ color: muted, fontSize: "12px" }}>
            Number of competitor locations in each district
          </p>

          <div style={{ height: "320px" }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={districtData}
                layout="vertical"
                margin={{ top: 5, right: 20, left: 15, bottom: 5 }}
              >
                <CartesianGrid stroke="#253247" strokeDasharray="3 3" />

                <XAxis
                  type="number"
                  allowDecimals={false}
                  tick={{ fill: muted, fontSize: 11 }}
                />

                <YAxis
                  type="category"
                  dataKey="district"
                  width={115}
                  tick={{ fill: muted, fontSize: 10 }}
                />

                <Tooltip contentStyle={tooltipStyle} />

                <Bar
                  dataKey="count"
                  name="Competitors"
                  fill="#818CF8"
                  radius={[0, 5, 5, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div style={panel}>
          <h3 style={{ marginTop: 0 }}>
            Competitor Price Segment
          </h3>

          <p style={{ color: muted, fontSize: "12px" }}>
            Competitor distribution by price positioning
          </p>

          <div style={{ height: "320px" }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={priceData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="45%"
                  outerRadius={105}
                  innerRadius={55}
                  paddingAngle={3}
                >
                  {priceData.map((item, index) => (
                    <Cell
                      key={item.name}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>

                <Tooltip contentStyle={tooltipStyle} />

                <Legend
                  wrapperStyle={{
                    color: "#CBD5E1",
                    fontSize: "12px"
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* STORE COMPETITOR TABLE */}

      <div style={{ ...panel, marginBottom: "22px" }}>
        <div style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "10px"
        }}>
          <div>
            <h3 style={{ margin: "0 0 6px" }}>
              Store-Level Competitor Proximity
            </h3>

            <p style={{ color: muted, fontSize: "12px", margin: 0 }}>
              Nearest competitor and surrounding competitor counts
            </p>
          </div>

          <span style={{
            background: "#1E293B",
            padding: "8px 12px",
            borderRadius: "8px",
            color: "#38BDF8",
            fontSize: "12px"
          }}>
            {filteredData.length} records
          </span>
        </div>

        <div style={{ overflowX: "auto", marginTop: "18px" }}>
          <table style={{
            width: "100%",
            borderCollapse: "collapse",
            minWidth: "950px"
          }}>
            <thead>
              <tr>
                {[
                  "Store",
                  "Store Category",
                  "District",
                  "Nearest Competitor",
                  "Competitor Category",
                  "Distance (km)",
                  "Within 1 km",
                  "Within 3 km",
                  "Within 5 km"
                ].map(item => (
                  <th key={item} style={tableHeader}>
                    {item}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {filteredData.map(item => (
                <tr key={item.Store_ID}>
                  <td style={tableCell}>
                    <strong>{item.Store_Name}</strong>
                    <div style={{ color: muted, fontSize: "11px" }}>
                      {item.Store_ID}
                    </div>
                  </td>

                  <td style={tableCell}>{item.Store_Category}</td>

                  <td style={tableCell}>{item.District}</td>

                  <td style={tableCell}>
                    {item.Competitor_Name}
                    <div style={{ color: muted, fontSize: "11px" }}>
                      {item.Nearest_Competitor_ID}
                    </div>
                  </td>

                  <td style={tableCell}>{item.Competitor_Category}</td>

                  <td style={{
                    ...tableCell,
                    color: item.Distance <= 1 ? "#F59E0B" : "#13B8A6"
                  }}>
                    {item.Distance.toFixed(3)}
                  </td>

                  <td style={tableCell}>{item.Within1}</td>
                  <td style={tableCell}>{item.Within3}</td>
                  <td style={tableCell}>{item.Within5}</td>
                </tr>
              ))}

              {filteredData.length === 0 && (
                <tr>
                  <td
                    colSpan="9"
                    style={{
                      ...tableCell,
                      textAlign: "center",
                      padding: "30px"
                    }}
                  >
                    No matching records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* COMPETITOR DIRECTORY */}

      <div style={panel}>
        <h3 style={{ marginTop: 0 }}>
          Competitor Directory
        </h3>

        <p style={{ color: muted, fontSize: "12px" }}>
          Competitor profile, location and business characteristics
        </p>

        <div style={{ overflowX: "auto", marginTop: "15px" }}>
          <table style={{
            width: "100%",
            borderCollapse: "collapse",
            minWidth: "750px"
          }}>
            <thead>
              <tr>
                {[
                  "Competitor",
                  "Category",
                  "District",
                  "Price Segment",
                  "Size (Sq.Ft)",
                  "Parking"
                ].map(item => (
                  <th key={item} style={tableHeader}>
                    {item}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {competitors.map(item => (
                <tr key={item.Competitor_ID}>
                  <td style={tableCell}>
                    <strong>{item.Competitor_Name}</strong>
                    <div style={{ color: muted, fontSize: "11px" }}>
                      {item.Competitor_ID}
                    </div>
                  </td>

                  <td style={tableCell}>{item.Competitor_Category}</td>
                  <td style={tableCell}>{item.District}</td>
                  <td style={tableCell}>{item.Price_Segment}</td>
                  <td style={tableCell}>
                    {number(item.Estimated_Size_SqFt).toLocaleString("en-IN")}
                  </td>
                  <td style={tableCell}>
                    {String(item.Parking_Available).toLowerCase() === "true"
                      ? "Available"
                      : "Not Available"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <p style={{
        color: muted,
        fontSize: "11px",
        textAlign: "center",
        marginTop: "25px"
      }}>
        GeoPulse Analytics | Competitor Intelligence Module
      </p>
    </div>
  );
}

export default CompetitorAnalysis;
