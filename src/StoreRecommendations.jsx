
import { useEffect, useMemo, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Store, Users, TrendingUp, Award, Search } from "lucide-react";
import { loadCSV } from "./csvLoader";

const panel = {
  background: "#111827",
  border: "1px solid #253247",
  borderRadius: "14px",
  padding: "20px",
};

const muted = "#94A3B8";

function MetricCard({ icon, title, value, subtitle, color }) {
  return (
    <div style={panel}>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <span style={{ color: muted, fontSize: "13px" }}>{title}</span>
        <span style={{ color, padding: "8px", borderRadius: "9px" }}>
          {icon}
        </span>
      </div>
      <h2 style={{ color: "#F1F5F9", fontSize: "26px", margin: "14px 0 6px" }}>
        {value}
      </h2>
      <span style={{ color: muted, fontSize: "12px" }}>{subtitle}</span>
    </div>
  );
}

export default function StoreRecommendations() {
  const [stores, setStores] = useState([]);
  const [category, setCategory] = useState("All Categories");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadCSV("store_footfall_analysis.csv")
      .then(setStores)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const recommendations = useMemo(() => {
    if (!stores.length) return [];

    const maxVisits = Math.max(...stores.map(s => Number(s.Total_Visits) || 0));
    const maxDevices = Math.max(...stores.map(s => Number(s.Unique_Devices) || 0));
    const maxDwell = Math.max(...stores.map(s => Number(s.Average_Dwell_Minutes) || 0));

    return stores.map(store => {
      const visits = Number(store.Total_Visits) || 0;
      const devices = Number(store.Unique_Devices) || 0;
      const dwell = Number(store.Average_Dwell_Minutes) || 0;

      const score = (
        (visits / (maxVisits || 1)) * 50 +
        (devices / (maxDevices || 1)) * 30 +
        (dwell / (maxDwell || 1)) * 20
      );

      const recommendation =
        score >= 75 ? "High Potential" :
        score >= 55 ? "Promising" : "Needs Review";

      return { ...store, Recommendation_Score: Number(score.toFixed(2)), Recommendation: recommendation };
    }).sort((a, b) => b.Recommendation_Score - a.Recommendation_Score);
  }, [stores]);

  const categories = [...new Set(
    recommendations.map(s => s.Store_Category).filter(Boolean)
  )].sort();

  const filtered = recommendations.filter(store => {
    const matchCategory =
      category === "All Categories" || store.Store_Category === category;

    const matchSearch =
      `${store.Store_ID} ${store.Store_Name} ${store.District}`
        .toLowerCase()
        .includes(search.toLowerCase());

    return matchCategory && matchSearch;
  });

  const highPotential = filtered.filter(
    s => s.Recommendation === "High Potential"
  ).length;

  const averageScore = filtered.length
    ? (filtered.reduce((sum, s) => sum + s.Recommendation_Score, 0) / filtered.length).toFixed(1)
    : "0.0";

  if (loading) {
    return <div style={{ color: "#E2E8F0", padding: "30px" }}>Loading recommendations...</div>;
  }

  if (error) {
    return <div style={{ color: "#F87171", padding: "30px" }}>Error: {error}</div>;
  }

  return (
    <div style={{ display: "grid", gap: "22px", color: "#E2E8F0" }}>
      <div>
        <h1 style={{ margin: "0 0 8px", fontSize: "26px" }}>
          Store Recommendations
        </h1>
        <p style={{ margin: 0, color: muted }}>
          Identify high-performing retail locations using a weighted performance score.
        </p>
      </div>

      <div style={{ display: "flex", gap: "12px", flexWrap: "wrap" }}>
        <select
          value={category}
          onChange={e => setCategory(e.target.value)}
          style={selectStyle}
        >
          <option>All Categories</option>
          {categories.map(c => <option key={c}>{c}</option>)}
        </select>

        <div style={{ ...selectStyle, display: "flex", alignItems: "center", gap: "8px" }}>
          <Search size={16} color={muted} />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search store or district..."
            style={{
              background: "transparent",
              border: "none",
              outline: "none",
              color: "#E2E8F0",
              width: "210px",
            }}
          />
        </div>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
        gap: "14px",
      }}>
        <MetricCard
          icon={<Store size={18} />}
          title="Stores Analyzed"
          value={filtered.length}
          subtitle="Matching filters"
          color="#38BDF8"
        />
        <MetricCard
          icon={<Award size={18} />}
          title="High Potential Stores"
          value={highPotential}
          subtitle="Score of 75 or above"
          color="#13B8A6"
        />
        <MetricCard
          icon={<Users size={18} />}
          title="Total Visits"
          value={filtered.reduce((sum, s) => sum + Number(s.Total_Visits || 0), 0).toLocaleString("en-IN")}
          subtitle="Recorded visits"
          color="#F59E0B"
        />
        <MetricCard
          icon={<TrendingUp size={18} />}
          title="Average Score"
          value={averageScore}
          subtitle="Out of 100"
          color="#A78BFA"
        />
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 18px" }}>Top 10 Recommended Stores</h3>
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={filtered.slice(0, 10)} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
            <CartesianGrid stroke="#263448" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="Store_ID" stroke={muted} tick={{ fill: muted, fontSize: 11 }} />
            <YAxis domain={[0, 100]} stroke={muted} tick={{ fill: muted, fontSize: 11 }} />
            <Tooltip
              contentStyle={{
                background: "#111827",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#F1F5F9",
              }}
            />
            <Bar dataKey="Recommendation_Score" name="Recommendation Score" fill="#13B8A6" radius={[5, 5, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>Store Recommendation Ranking</h3>
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", minWidth: "750px" }}>
            <thead>
              <tr>
                {["Rank", "Store ID", "Category", "District", "Visits", "Score", "Recommendation"].map(h => (
                  <th key={h} style={thStyle}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.map((store, index) => (
                <tr key={store.Store_ID}>
                  <td style={tdStyle}>{index + 1}</td>
                  <td style={{ ...tdStyle, color: "#38BDF8", fontWeight: 600 }}>{store.Store_ID}</td>
                  <td style={tdStyle}>{store.Store_Category}</td>
                  <td style={tdStyle}>{store.District}</td>
                  <td style={tdStyle}>{Number(store.Total_Visits).toLocaleString("en-IN")}</td>
                  <td style={tdStyle}>{store.Recommendation_Score}</td>
                  <td style={{
                    ...tdStyle,
                    color: store.Recommendation === "High Potential" ? "#13B8A6" :
                      store.Recommendation === "Promising" ? "#F59E0B" : "#94A3B8",
                    fontWeight: 600,
                  }}>
                    {store.Recommendation}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!filtered.length && (
          <p style={{ color: muted }}>No matching stores found.</p>
        )}
      </div>

      <div style={{ ...panel, borderColor: "#334155" }}>
        <h3 style={{ marginTop: 0 }}>Scoring Methodology</h3>
        <p style={{ color: muted, fontSize: "13px", lineHeight: 1.7 }}>
          Recommendation Score = 50% Footfall + 30% Unique Devices + 20% Average Dwell Time.
          Each metric is normalized against the highest value in the dataset.
          Scores are intended for comparative analysis, not as predictions of future store success.
        </p>
      </div>
    </div>
  );
}

const selectStyle = {
  background: "#1E293B",
  border: "1px solid #334155",
  color: "#E2E8F0",
  padding: "10px 12px",
  borderRadius: "8px",
  outline: "none",
};

const thStyle = {
  textAlign: "left",
  color: "#94A3B8",
  fontSize: "12px",
  fontWeight: 600,
  padding: "12px 10px",
  borderBottom: "1px solid #334155",
  whiteSpace: "nowrap",
};

const tdStyle = {
  padding: "12px 10px",
  borderBottom: "1px solid #253247",
  fontSize: "13px",
  whiteSpace: "nowrap",
};
