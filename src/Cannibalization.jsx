
import { useEffect, useMemo, useState } from "react";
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
} from "recharts";
import { Network, Users, MapPin, TrendingUp, Search } from "lucide-react";
import { loadCSV } from "./csvLoader";

const COLORS = ["#13B8A6", "#38BDF8", "#818CF8", "#F59E0B", "#F472B6"];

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
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span style={{ color: muted, fontSize: "13px" }}>{title}</span>
        <span style={{ color, background: `${color}18`, padding: "9px", borderRadius: "10px" }}>
          {icon}
        </span>
      </div>
      <h2 style={{ fontSize: "26px", margin: "14px 0 6px", color: "#F1F5F9" }}>{value}</h2>
      <span style={{ fontSize: "12px", color: muted }}>{subtitle}</span>
    </div>
  );
}

export default function Cannibalization() {
  const [pairs, setPairs] = useState([]);
  const [classification, setClassification] = useState("All Classifications");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadCSV("store_cannibalization_analysis.csv")
      .then((data) => setPairs(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const classifications = useMemo(
    () => [...new Set(pairs.map((p) => p.Overlap_Classification).filter(Boolean))].sort(),
    [pairs]
  );

  const filtered = useMemo(
    () =>
      pairs.filter((p) => {
        const matchClassification =
          classification === "All Classifications" ||
          p.Overlap_Classification === classification;

        const matchSearch =
          `${p.Store_A} ${p.Store_B} ${p.Store_A_Name} ${p.Store_B_Name} ${p.Store_A_Category} ${p.Store_B_Category}`
            .toLowerCase()
            .includes(search.toLowerCase());

        return matchClassification && matchSearch;
      }),
    [pairs, classification, search]
  );

  const avgOverlap = filtered.length
    ? filtered.reduce((sum, p) => sum + Number(p.Jaccard_Overlap_Percent || 0), 0) / filtered.length
    : 0;

  const highestShared = [...filtered].sort(
    (a, b) => Number(b.Shared_Visitors) - Number(a.Shared_Visitors)
  )[0];

  const closestPair = [...filtered].sort(
    (a, b) => Number(a.Distance_KM) - Number(b.Distance_KM)
  )[0];

  const topPairs = useMemo(
    () =>
      [...filtered]
        .sort((a, b) => Number(b.Jaccard_Overlap_Percent) - Number(a.Jaccard_Overlap_Percent))
        .slice(0, 10)
        .map((p) => ({
          pair: `${p.Store_A}-${p.Store_B}`,
          overlap: Number(p.Jaccard_Overlap_Percent),
          visitors: Number(p.Shared_Visitors),
        })),
    [filtered]
  );

  const classificationData = useMemo(() => {
    const counts = {};

    filtered.forEach((p) => {
      const name = p.Overlap_Classification || "Unknown";
      counts[name] = (counts[name] || 0) + 1;
    });

    return Object.entries(counts).map(([name, value]) => ({ name, value }));
  }, [filtered]);

  const ranking = useMemo(
    () =>
      [...filtered].sort(
        (a, b) => Number(b.Jaccard_Overlap_Percent) - Number(a.Jaccard_Overlap_Percent)
      ),
    [filtered]
  );

  if (loading) {
    return <div style={{ color: "#E2E8F0", padding: "30px" }}>Loading cannibalization analysis...</div>;
  }

  if (error) {
    return <div style={{ color: "#F87171", padding: "30px" }}>Error: {error}</div>;
  }

  return (
    <div style={{ display: "grid", gap: "22px", color: "#E2E8F0" }}>
      <div>
        <h1 style={{ margin: "0 0 8px", fontSize: "26px" }}>Cannibalization Analysis</h1>
        <p style={{ margin: 0, color: muted }}>
          Analyze customer overlap and proximity between retail locations
        </p>
      </div>

      <div style={{ display: "flex", gap: "12px", flexWrap: "wrap" }}>
        <select
          value={classification}
          onChange={(e) => setClassification(e.target.value)}
          style={selectStyle}
        >
          <option>All Classifications</option>
          {classifications.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>

        <div style={{ display: "flex", alignItems: "center", gap: "8px", ...selectStyle }}>
          <Search size={16} color={muted} />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search store pair..."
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

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))", gap: "14px" }}>
        <MetricCard
          icon={<Network size={18} />}
          title="Store Pairs Analyzed"
          value={filtered.length.toLocaleString("en-IN")}
          subtitle="Matching current filters"
          color="#38BDF8"
        />

        <MetricCard
          icon={<TrendingUp size={18} />}
          title="Average Jaccard Overlap"
          value={`${avgOverlap.toFixed(2)}%`}
          subtitle="Average customer overlap"
          color="#13B8A6"
        />

        <MetricCard
          icon={<Users size={18} />}
          title="Highest Shared Visitors"
          value={highestShared ? Number(highestShared.Shared_Visitors).toLocaleString("en-IN") : "—"}
          subtitle={highestShared ? `${highestShared.Store_A} & ${highestShared.Store_B}` : "No matching pairs"}
          color="#A78BFA"
        />

        <MetricCard
          icon={<MapPin size={18} />}
          title="Closest Store Pair"
          value={closestPair ? `${Number(closestPair.Distance_KM).toFixed(3)} km` : "—"}
          subtitle={closestPair ? `${closestPair.Store_A} & ${closestPair.Store_B}` : "No matching pairs"}
          color="#F59E0B"
        />
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "18px" }}>
        <div style={panel}>
          <h3 style={{ margin: "0 0 18px" }}>Top Store Pairs by Customer Overlap</h3>
          <ResponsiveContainer width="100%" height={330}>
            <BarChart data={topPairs} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
              <CartesianGrid stroke="#263448" strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="pair" stroke={muted} tick={{ fill: muted, fontSize: 10 }} angle={-20} textAnchor="end" height={65} />
              <YAxis stroke={muted} tick={{ fill: muted, fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  background: "#111827",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  color: "#F1F5F9",
                }}
                formatter={(value) => [`${value}%`, "Jaccard Overlap"]}
              />
              <Bar dataKey="overlap" fill="#13B8A6" radius={[5, 5, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={panel}>
          <h3 style={{ margin: "0 0 18px" }}>Overlap Classification</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie
                data={classificationData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={105}
                innerRadius={62}
                paddingAngle={3}
              >
                {classificationData.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  background: "#111827",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  color: "#F1F5F9",
                }}
              />
            </PieChart>
          </ResponsiveContainer>

          <div style={{ display: "grid", gap: "10px" }}>
            {classificationData.map((entry, index) => (
              <div key={entry.name} style={{ display: "flex", justifyContent: "space-between", fontSize: "12px" }}>
                <span>
                  <span style={{ color: COLORS[index % COLORS.length] }}>● </span>
                  {entry.name}
                </span>
                <strong>{entry.value.toLocaleString("en-IN")}</strong>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>Store Pair Overlap Details</h3>

        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", minWidth: "950px" }}>
            <thead>
              <tr>
                {[
                  "Rank",
                  "Store Pair",
                  "Store Categories",
                  "Distance (km)",
                  "Shared Visitors",
                  "Jaccard Overlap",
                  "Store A Shared %",
                  "Store B Shared %",
                  "Classification",
                ].map((heading) => (
                  <th key={heading} style={thStyle}>{heading}</th>
                ))}
              </tr>
            </thead>

            <tbody>
              {ranking.map((p, index) => (
                <tr key={`${p.Store_A}-${p.Store_B}`}>
                  <td style={tdStyle}>{index + 1}</td>
                  <td style={{ ...tdStyle, color: "#38BDF8", fontWeight: 600 }}>
                    {p.Store_A} – {p.Store_B}
                  </td>
                  <td style={tdStyle}>
                    {p.Store_A_Category} / {p.Store_B_Category}
                  </td>
                  <td style={tdStyle}>{Number(p.Distance_KM).toFixed(3)}</td>
                  <td style={tdStyle}>{Number(p.Shared_Visitors).toLocaleString("en-IN")}</td>
                  <td style={{ ...tdStyle, color: "#13B8A6", fontWeight: 600 }}>
                    {Number(p.Jaccard_Overlap_Percent).toFixed(2)}%
                  </td>
                  <td style={tdStyle}>{Number(p.Store_A_Shared_Visitor_Percent).toFixed(2)}%</td>
                  <td style={tdStyle}>{Number(p.Store_B_Shared_Visitor_Percent).toFixed(2)}%</td>
                  <td style={tdStyle}>{p.Overlap_Classification}</td>
                </tr>
              ))}

              {ranking.length === 0 && (
                <tr>
                  <td colSpan={9} style={{ ...tdStyle, textAlign: "center", color: muted }}>
                    No matching store pairs found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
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
