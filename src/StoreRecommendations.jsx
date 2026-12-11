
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
import {
  Store,
  Users,
  TrendingUp,
  Award,
  Search,
  Lightbulb,
  Target,
  Info,
} from "lucide-react";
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

function FactorBar({ label, value, weight, color }) {
  return (
    <div style={{ marginBottom: "20px" }}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        marginBottom: "8px",
        fontSize: "13px",
      }}>
        <span style={{ color: "#E2E8F0" }}>{label}</span>
        <span style={{ color: "#F1F5F9", fontWeight: 600 }}>
          {value.toFixed(2)} / {weight}
        </span>
      </div>

      <div style={{
        height: "9px",
        background: "#263448",
        borderRadius: "10px",
        overflow: "hidden",
      }}>
        <div style={{
          width: `${Math.min((value / weight) * 100, 100)}%`,
          height: "100%",
          background: color,
          borderRadius: "10px",
        }} />
      </div>
    </div>
  );
}

export default function StoreRecommendations() {
  const [stores, setStores] = useState([]);
  const [category, setCategory] = useState("All Categories");
  const [search, setSearch] = useState("");
  const [selectedStoreId, setSelectedStoreId] = useState("");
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

    const maxVisits = Math.max(
      0, ...stores.map(s => Number(s.Total_Visits) || 0)
    );

    const maxDevices = Math.max(
      0, ...stores.map(s => Number(s.Unique_Devices) || 0)
    );

    const maxDwell = Math.max(
      0, ...stores.map(s => Number(s.Average_Dwell_Minutes) || 0)
    );

    return stores.map(store => {
      const visits = Number(store.Total_Visits) || 0;
      const devices = Number(store.Unique_Devices) || 0;
      const dwell = Number(store.Average_Dwell_Minutes) || 0;

      const visitContribution = (visits / (maxVisits || 1)) * 50;
      const deviceContribution = (devices / (maxDevices || 1)) * 30;
      const dwellContribution = (dwell / (maxDwell || 1)) * 20;

      const score =
        visitContribution + deviceContribution + dwellContribution;

      const factors = [
        {
          label: "Total Visits",
          value: visitContribution,
          weight: 50,
        },
        {
          label: "Unique Devices",
          value: deviceContribution,
          weight: 30,
        },
        {
          label: "Average Dwell Time",
          value: dwellContribution,
          weight: 20,
        },
      ];

      const strongestFactor = [...factors].sort(
        (a, b) => b.value / b.weight - a.value / a.weight
      )[0];

      const weakestFactor = [...factors].sort(
        (a, b) => a.value / a.weight - b.value / b.weight
      )[0];

      const recommendation =
        score >= 75 ? "High Potential" :
        score >= 55 ? "Promising" : "Needs Review";

      return {
        ...store,
        Recommendation_Score: Number(score.toFixed(2)),
        Recommendation: recommendation,
        Visit_Contribution: visitContribution,
        Device_Contribution: deviceContribution,
        Dwell_Contribution: dwellContribution,
        Strongest_Factor: strongestFactor.label,
        Weakest_Factor: weakestFactor.label,
      };
    }).sort((a, b) => b.Recommendation_Score - a.Recommendation_Score);
  }, [stores]);

  const categories = [...new Set(
    recommendations.map(s => s.Store_Category).filter(Boolean)
  )].sort();

  const filtered = recommendations.filter(store => {
    const matchCategory =
      category === "All Categories" || store.Store_Category === category;

    const matchSearch =
      `${store.Store_ID} ${store.Store_Name || ""} ${store.District || ""}`
        .toLowerCase()
        .includes(search.toLowerCase());

    return matchCategory && matchSearch;
  });

  const selectedStore =
    filtered.find(s => s.Store_ID === selectedStoreId) || filtered[0];

  const highPotential = filtered.filter(
    s => s.Recommendation === "High Potential"
  ).length;

  const averageScore = filtered.length
    ? (
        filtered.reduce((sum, s) => sum + s.Recommendation_Score, 0) /
        filtered.length
      ).toFixed(1)
    : "0.0";

  if (loading) {
    return (
      <div style={{ color: "#E2E8F0", padding: "30px" }}>
        Loading recommendations...
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ color: "#F87171", padding: "30px" }}>
        Error: {error}
      </div>
    );
  }

  return (
    <div style={{ display: "grid", gap: "22px", color: "#E2E8F0" }}>

      <div>
        <h1 style={{ margin: "0 0 8px", fontSize: "26px" }}>
          Store Recommendations
        </h1>
        <p style={{ margin: 0, color: muted }}>
          Discover promising retail locations and understand the factors
          behind their performance scores.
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

        <div style={{
          ...selectStyle,
          display: "flex",
          alignItems: "center",
          gap: "8px",
        }}>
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
          value={filtered.reduce(
            (sum, s) => sum + (Number(s.Total_Visits) || 0), 0
          ).toLocaleString("en-IN")}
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
        <h3 style={{ margin: "0 0 18px" }}>
          Top 10 Recommended Stores
        </h3>

        <ResponsiveContainer width="100%" height={340}>
          <BarChart
            data={filtered.slice(0, 10)}
            margin={{ top: 5, right: 10, left: 0, bottom: 5 }}
          >
            <CartesianGrid
              stroke="#263448"
              strokeDasharray="3 3"
              vertical={false}
            />
            <XAxis
              dataKey="Store_ID"
              stroke={muted}
              tick={{ fill: muted, fontSize: 11 }}
            />
            <YAxis
              domain={[0, 100]}
              stroke={muted}
              tick={{ fill: muted, fontSize: 11 }}
            />
            <Tooltip
              contentStyle={{
                background: "#111827",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#F1F5F9",
              }}
            />
            <Bar
              dataKey="Recommendation_Score"
              name="Recommendation Score"
              fill="#13B8A6"
              radius={[5, 5, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>
          Store Recommendation Ranking
        </h3>

        <p style={{ color: muted, fontSize: "12px", marginTop: 0 }}>
          Select any store to explore its recommendation details.
        </p>

        <div style={{ overflowX: "auto" }}>
          <table style={{
            width: "100%",
            borderCollapse: "collapse",
            minWidth: "750px",
          }}>
            <thead>
              <tr>
                {[
                  "Rank",
                  "Store ID",
                  "Category",
                  "District",
                  "Visits",
                  "Score",
                  "Recommendation",
                ].map(h => (
                  <th key={h} style={thStyle}>{h}</th>
                ))}
              </tr>
            </thead>

            <tbody>
              {filtered.map((store, index) => (
                <tr
                  key={store.Store_ID}
                  onClick={() => setSelectedStoreId(store.Store_ID)}
                  style={{
                    cursor: "pointer",
                    background:
                      selectedStore?.Store_ID === store.Store_ID
                        ? "#1E293B"
                        : "transparent",
                  }}
                >
                  <td style={tdStyle}>{index + 1}</td>

                  <td style={{
                    ...tdStyle,
                    color: "#38BDF8",
                    fontWeight: 600,
                  }}>
                    {store.Store_ID}
                  </td>

                  <td style={tdStyle}>{store.Store_Category}</td>
                  <td style={tdStyle}>{store.District}</td>

                  <td style={tdStyle}>
                    {Number(store.Total_Visits || 0).toLocaleString("en-IN")}
                  </td>

                  <td style={tdStyle}>
                    {store.Recommendation_Score}
                  </td>

                  <td style={{
                    ...tdStyle,
                    color:
                      store.Recommendation === "High Potential"
                        ? "#13B8A6"
                        : store.Recommendation === "Promising"
                        ? "#F59E0B"
                        : "#94A3B8",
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

      {selectedStore && (
        <div style={{
          ...panel,
          borderColor: "#0F766E",
          display: "grid",
          gap: "20px",
        }}>
          <div style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: "12px",
          }}>
            <div>
              <h3 style={{ margin: "0 0 6px", fontSize: "19px" }}>
                <Target
                  size={19}
                  color="#13B8A6"
                  style={{ verticalAlign: "middle", marginRight: "8px" }}
                />
                Recommendation Explanation
              </h3>
              <p style={{ margin: 0, color: muted, fontSize: "13px" }}>
                Performance breakdown for {selectedStore.Store_ID}
              </p>
            </div>

            <div style={{ textAlign: "right" }}>
              <div style={{
                color: "#13B8A6",
                fontSize: "28px",
                fontWeight: 700,
              }}>
                {selectedStore.Recommendation_Score}
              </div>
              <span style={{ color: muted, fontSize: "12px" }}>
                Overall score / 100
              </span>
            </div>
          </div>

          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
            gap: "14px",
          }}>
            <div style={detailCard}>
              <span style={detailLabel}>Store Category</span>
              <strong>{selectedStore.Store_Category || "N/A"}</strong>
            </div>

            <div style={detailCard}>
              <span style={detailLabel}>District</span>
              <strong>{selectedStore.District || "N/A"}</strong>
            </div>

            <div style={detailCard}>
              <span style={detailLabel}>Recommendation</span>
              <strong style={{ color: "#13B8A6" }}>
                {selectedStore.Recommendation}
              </strong>
            </div>
          </div>

          <div>
            <h4 style={{ margin: "0 0 18px" }}>
              Score Contribution Breakdown
            </h4>

            <FactorBar
              label="Total Visits (50% weight)"
              value={selectedStore.Visit_Contribution}
              weight={50}
              color="#38BDF8"
            />

            <FactorBar
              label="Unique Devices (30% weight)"
              value={selectedStore.Device_Contribution}
              weight={30}
              color="#A78BFA"
            />

            <FactorBar
              label="Average Dwell Time (20% weight)"
              value={selectedStore.Dwell_Contribution}
              weight={20}
              color="#F59E0B"
            />
          </div>

          <div style={{
            background: "#0F292D",
            border: "1px solid #155E56",
            borderRadius: "10px",
            padding: "16px",
          }}>
            <h4 style={{
              color: "#5EEAD4",
              margin: "0 0 10px",
            }}>
              <Lightbulb
                size={17}
                style={{ verticalAlign: "middle", marginRight: "7px" }}
              />
              Why is this store recommended?
            </h4>

            <p style={{
              color: "#CBD5E1",
              fontSize: "13px",
              lineHeight: 1.7,
              margin: 0,
            }}>
              {selectedStore.Store_ID} is classified as{" "}
              <strong>{selectedStore.Recommendation}</strong>.
              Its strongest relative scoring factor is{" "}
              <strong>{selectedStore.Strongest_Factor}</strong>.
              This factor contributes the highest proportion of its
              available weighted score.
            </p>
          </div>

          <div style={{
            background: "#292315",
            border: "1px solid #785B23",
            borderRadius: "10px",
            padding: "16px",
          }}>
            <h4 style={{
              color: "#FBBF24",
              margin: "0 0 10px",
            }}>
              <TrendingUp
                size={17}
                style={{ verticalAlign: "middle", marginRight: "7px" }}
              />
              Improvement Opportunity
            </h4>

            <p style={{
              color: "#CBD5E1",
              fontSize: "13px",
              lineHeight: 1.7,
              margin: 0,
            }}>
              <strong>{selectedStore.Weakest_Factor}</strong> is currently
              the weakest relative scoring factor for this store.
              Improving its performance in this area may increase
              its recommendation score.
            </p>
          </div>

          <p style={{
            color: muted,
            fontSize: "11px",
            margin: 0,
          }}>
            <Info
              size={13}
              style={{ verticalAlign: "middle", marginRight: "5px" }}
            />
            Factor contributions are normalized against the highest
            values in the complete dataset. Improvement suggestions
            are analytical indicators, not guaranteed outcomes.
          </p>
        </div>
      )}

      <div style={{ ...panel, borderColor: "#334155" }}>
        <h3 style={{ marginTop: 0 }}>Scoring Methodology</h3>
        <p style={{
          color: muted,
          fontSize: "13px",
          lineHeight: 1.7,
        }}>
          Recommendation Score = 50% Footfall + 30% Unique Devices
          + 20% Average Dwell Time. Each metric is normalized against
          the highest value in the dataset. Scores are intended for
          comparative analysis, not as predictions of future store success.
        </p>
      </div>
    </div>
  );
}

const detailCard = {
  background: "#1E293B",
  border: "1px solid #334155",
  borderRadius: "9px",
  padding: "14px",
  display: "grid",
  gap: "8px",
};

const detailLabel = {
  color: "#94A3B8",
  fontSize: "12px",
};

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
