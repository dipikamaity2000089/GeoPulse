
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
  Cell
} from "recharts";
import {
  Store,
  Users,
  Clock,
  TrendingUp,
  Search,
  AlertTriangle,
  Lightbulb,
  Target,
  Activity
} from "lucide-react";
import { loadCSV } from "./csvLoader";

const COLORS = [
  "#13B8A6",
  "#38BDF8",
  "#818CF8",
  "#F59E0B",
  "#F472B6",
  "#A78BFA"
];

const muted = "#94A3B8";

const panel = {
  background: "#111827",
  border: "1px solid #253247",
  borderRadius: "14px",
  padding: "20px"
};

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

function InsightCard({ icon, title, description, color }) {
  return (
    <div style={{
      ...panel,
      display: "flex",
      gap: "14px",
      alignItems: "flex-start",
      minWidth: 0
    }}>
      <div style={{
        color,
        background: `${color}18`,
        padding: "10px",
        borderRadius: "10px",
        flexShrink: 0
      }}>
        {icon}
      </div>

      <div style={{ minWidth: 0 }}>
        <h4 style={{
          margin: "0 0 7px",
          color: "#F1F5F9"
        }}>
          {title}
        </h4>

        <p style={{
          margin: 0,
          color: muted,
          fontSize: "13px",
          lineHeight: 1.6
        }}>
          {description}
        </p>
      </div>
    </div>
  );
}

function getPerformance(store, averageVisits) {
  const visits = Number(store.Total_Visits || 0);

  if (averageVisits === 0) return "No Data";

  if (visits >= averageVisits * 1.15) {
    return "High Performing";
  }

  if (visits >= averageVisits * 0.85) {
    return "Average Performing";
  }

  return "Low Performing";
}

export default function StoreAnalysis() {
  const [stores, setStores] = useState([]);
  const [category, setCategory] = useState("All Categories");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadCSV("store_footfall_analysis.csv")
      .then((data) => setStores(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const categories = useMemo(
    () => [
      ...new Set(
        stores.map((s) => s.Store_Category).filter(Boolean)
      )
    ].sort(),
    [stores]
  );

  const filtered = useMemo(
    () =>
      stores.filter((s) => {
        const matchCategory =
          category === "All Categories" ||
          s.Store_Category === category;

        const matchSearch =
          `${s.Store_ID} ${s.Store_Name} ${s.District}`
            .toLowerCase()
            .includes(search.toLowerCase());

        return matchCategory && matchSearch;
      }),
    [stores, category, search]
  );

  const totalVisits = filtered.reduce(
    (sum, s) => sum + Number(s.Total_Visits || 0),
    0
  );

  const totalDevices = filtered.reduce(
    (sum, s) => sum + Number(s.Unique_Devices || 0),
    0
  );

  const avgDwell = filtered.length
    ? filtered.reduce(
        (sum, s) => sum + Number(s.Average_Dwell_Minutes || 0),
        0
      ) / filtered.length
    : 0;

  const avgVisits = filtered.length
    ? totalVisits / filtered.length
    : 0;

  const avgDevices = filtered.length
    ? totalDevices / filtered.length
    : 0;

  const topStore = [...filtered].sort(
    (a, b) =>
      Number(b.Total_Visits || 0) -
      Number(a.Total_Visits || 0)
  )[0];

  const categoryData = useMemo(() => {
    const map = {};

    filtered.forEach((s) => {
      const name = s.Store_Category || "Unknown";

      map[name] =
        (map[name] || 0) + Number(s.Total_Visits || 0);
    });

    return Object.entries(map)
      .map(([name, visits]) => ({ name, visits }))
      .sort((a, b) => b.visits - a.visits);
  }, [filtered]);

  const ranking = useMemo(
    () =>
      [...filtered].sort(
        (a, b) =>
          Number(b.Total_Visits || 0) -
          Number(a.Total_Visits || 0)
      ),
    [filtered]
  );

  const performanceData = useMemo(() => {
    const counts = {
      "High Performing": 0,
      "Average Performing": 0,
      "Low Performing": 0
    };

    filtered.forEach((store) => {
      const status = getPerformance(store, avgVisits);

      if (counts[status] !== undefined) {
        counts[status]++;
      }
    });

    return Object.entries(counts).map(([name, value]) => ({
      name,
      value
    }));
  }, [filtered, avgVisits]);

  const lowStores = useMemo(
    () =>
      filtered
        .filter(
          (s) =>
            getPerformance(s, avgVisits) === "Low Performing"
        )
        .sort(
          (a, b) =>
            Number(a.Total_Visits || 0) -
            Number(b.Total_Visits || 0)
        ),
    [filtered, avgVisits]
  );

  const insights = useMemo(() => {
    if (!filtered.length) return [];

    const highCount =
      performanceData.find(
        (item) => item.name === "High Performing"
      )?.value || 0;

    const lowCount = lowStores.length;

    const topCategory = categoryData[0];

    const insightsList = [];

    if (topStore) {
      insightsList.push({
        title: "Leading Store",
        description: `${topStore.Store_ID} (${topStore.Store_Name || "Store"}) leads the current selection with ${Number(topStore.Total_Visits || 0).toLocaleString("en-IN")} visits.`,
        color: "#13B8A6",
        icon: <TrendingUp size={20} />
      });
    }

    if (topCategory) {
      insightsList.push({
        title: "Leading Store Category",
        description: `${topCategory.name} contributes the highest recorded footfall with ${topCategory.visits.toLocaleString("en-IN")} visits.`,
        color: "#38BDF8",
        icon: <Activity size={20} />
      });
    }

    insightsList.push({
      title: "Performance Overview",
      description: `${highCount} stores are performing above the high-performance threshold, while ${lowCount} stores need attention based on visit volume.`,
      color: "#A78BFA",
      icon: <Target size={20} />
    });

    return insightsList;
  }, [
    filtered,
    performanceData,
    lowStores,
    categoryData,
    topStore
  ]);

  const improvementTips = useMemo(() => {
    return lowStores.slice(0, 5).map((store) => {
      const metrics = [
        {
          name: "Visit Volume",
          ratio: avgVisits > 0
            ? Number(store.Total_Visits || 0) / avgVisits
            : 1,
          opportunity:
            "Visit volume is the weakest metric. Review local visibility, store accessibility and customer reach."
        },
        {
          name: "Unique Devices",
          ratio: avgDevices > 0
            ? Number(store.Unique_Devices || 0) / avgDevices
            : 1,
          opportunity:
            "Unique device count is the weakest metric. Review customer reach and visitor acquisition opportunities."
        },
        {
          name: "Dwell Time",
          ratio: avgDwell > 0
            ? Number(store.Average_Dwell_Minutes || 0) / avgDwell
            : 1,
          opportunity:
            "Average dwell time is the weakest metric. Review customer engagement and the in-store experience."
        }
      ];

      const weakestMetric = metrics.reduce(
        (weakest, current) =>
          current.ratio < weakest.ratio ? current : weakest
      );

      return {
        ...store,
        weakestMetric: weakestMetric.name,
        opportunity: weakestMetric.opportunity
      };
    });
  }, [
    lowStores,
    avgVisits,
    avgDevices,
    avgDwell
  ]);

  if (loading) {
    return (
      <div style={{ color: "#E2E8F0", padding: "30px" }}>
        Loading store analysis...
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
    <div style={{
      display: "grid",
      gap: "22px",
      color: "#E2E8F0"
    }}>
      <div>
        <h1 style={{
          margin: "0 0 8px",
          fontSize: "26px"
        }}>
          Store Analysis
        </h1>

        <p style={{ margin: 0, color: muted }}>
          Detailed performance comparison across retail locations
        </p>
      </div>

      <div style={{
        display: "flex",
        gap: "12px",
        flexWrap: "wrap"
      }}>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          style={selectStyle}
        >
          <option>All Categories</option>

          {categories.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>

        <div style={{
          display: "flex",
          alignItems: "center",
          gap: "8px",
          ...selectStyle
        }}>
          <Search size={16} color={muted} />

          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search store or district..."
            style={{
              background: "transparent",
              border: "none",
              outline: "none",
              color: "#E2E8F0",
              width: "210px"
            }}
          />
        </div>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
        gap: "14px"
      }}>
        <MetricCard
          icon={<Store size={18} />}
          title="Stores Analyzed"
          value={filtered.length}
          subtitle="Matching current filters"
          color="#38BDF8"
        />

        <MetricCard
          icon={<Users size={18} />}
          title="Total Visits"
          value={totalVisits.toLocaleString("en-IN")}
          subtitle="Recorded store visits"
          color="#13B8A6"
        />

        <MetricCard
          icon={<Clock size={18} />}
          title="Avg. Dwell Time"
          value={`${Math.round(avgDwell)} min`}
          subtitle="Average per store"
          color="#F59E0B"
        />

        <MetricCard
          icon={<TrendingUp size={18} />}
          title="Top Store"
          value={topStore?.Store_ID || "—"}
          subtitle={
            topStore
              ? `${Number(topStore.Total_Visits).toLocaleString("en-IN")} visits`
              : "No matching store"
          }
          color="#A78BFA"
        />
      </div>

      <div>
        <h2 style={sectionTitle}>
          Smart Store Performance Insights
        </h2>

        <p style={sectionDescription}>
          Automated store classification and data-driven observations
        </p>

        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: "14px",
          marginTop: "16px"
        }}>
          <MetricCard
            icon={<TrendingUp size={18} />}
            title="High Performing"
            value={performanceData[0]?.value || 0}
            subtitle="At least 115% of average visits"
            color="#13B8A6"
          />

          <MetricCard
            icon={<Activity size={18} />}
            title="Average Performing"
            value={performanceData[1]?.value || 0}
            subtitle="85% to below 115% of average"
            color="#38BDF8"
          />

          <MetricCard
            icon={<AlertTriangle size={18} />}
            title="Needs Attention"
            value={lowStores.length}
            subtitle="Below 85% of average visits"
            color="#F59E0B"
          />
        </div>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
        gap: "14px"
      }}>
        {insights.map((item) => (
          <InsightCard
            key={item.title}
            {...item}
          />
        ))}
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 18px" }}>
          Store Performance Distribution
        </h3>

        <ResponsiveContainer width="100%" height={290}>
          <PieChart>
            <Pie
              data={performanceData}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              outerRadius={105}
              innerRadius={62}
              paddingAngle={3}
            >
              {performanceData.map((entry, index) => (
                <Cell
                  key={entry.name}
                  fill={["#13B8A6", "#38BDF8", "#F59E0B"][index]}
                />
              ))}
            </Pie>

            <Tooltip
              contentStyle={{
                background: "#111827",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#F1F5F9"
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>
          <span style={{ color: "#F59E0B" }}>● </span>
          Underperforming Stores
        </h3>

        {lowStores.length === 0 ? (
          <p style={{ color: muted }}>
            No stores currently fall below the performance threshold.
          </p>
        ) : (
          <div style={{ display: "grid", gap: "10px" }}>
            {lowStores.slice(0, 10).map((store) => (
              <div
                key={store.Store_ID}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "12px",
                  flexWrap: "wrap",
                  padding: "12px",
                  border: "1px solid #334155",
                  borderRadius: "9px"
                }}
              >
                <div>
                  <strong>{store.Store_ID}</strong>

                  <p style={{
                    color: muted,
                    fontSize: "12px",
                    margin: "5px 0 0"
                  }}>
                    {store.Store_Name || "Store"} · {store.District || "District unavailable"}
                  </p>
                </div>

                <div style={{ textAlign: "right" }}>
                  <strong>
                    {Number(store.Total_Visits || 0).toLocaleString("en-IN")}
                  </strong>

                  <p style={{
                    color: "#F59E0B",
                    fontSize: "11px",
                    margin: "4px 0 0"
                  }}>
                    Low visit volume
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>
          <Lightbulb
            size={18}
            color="#38BDF8"
            style={{
              verticalAlign: "middle",
              marginRight: "8px"
            }}
          />
          Improvement Opportunities
        </h3>

        {improvementTips.length === 0 ? (
          <p style={{ color: muted }}>
            No improvement alerts for the current selection.
          </p>
        ) : (
          <div style={{ display: "grid", gap: "12px" }}>
            {improvementTips.map((store) => (
              <div
                key={store.Store_ID}
                style={{
                  padding: "14px",
                  background: "#172235",
                  borderRadius: "10px",
                  border: "1px solid #334155"
                }}
              >
                <div style={{
                  display: "flex",
                  justifyContent: "space-between",
                  gap: "10px",
                  flexWrap: "wrap"
                }}>
                  <strong style={{ color: "#38BDF8" }}>
                    {store.Store_ID}
                  </strong>

                  <span style={{
                    color: "#F59E0B",
                    fontSize: "12px"
                  }}>
                    Weakest: {store.weakestMetric}
                  </span>
                </div>

                <p style={{
                  color: "#CBD5E1",
                  fontSize: "13px",
                  lineHeight: 1.6,
                  margin: "7px 0 0"
                }}>
                  {store.opportunity}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
        gap: "18px"
      }}>
        <div style={panel}>
          <h3 style={{ margin: "0 0 18px" }}>
            Top 10 Stores by Visits
          </h3>

          <ResponsiveContainer width="100%" height={330}>
            <BarChart
              data={ranking.slice(0, 10)}
              margin={{
                top: 5,
                right: 10,
                left: 0,
                bottom: 5
              }}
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
                dataKey="Total_Visits"
                fill="#13B8A6"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={panel}>
          <h3 style={{ margin: "0 0 18px" }}>
            Category Footfall Share
          </h3>

          <ResponsiveContainer width="100%" height={330}>
            <PieChart>
              <Pie
                data={categoryData}
                dataKey="visits"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={112}
                innerRadius={65}
                paddingAngle={3}
              >
                {categoryData.map((entry, index) => (
                  <Cell
                    key={entry.name}
                    fill={COLORS[index % COLORS.length]}
                  />
                ))}
              </Pie>

              <Tooltip
                contentStyle={{
                  background: "#111827",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  color: "#F1F5F9"
                }}
              />
            </PieChart>
          </ResponsiveContainer>

          <div style={{
            display: "grid",
            gap: "9px"
          }}>
            {categoryData.map((entry, index) => (
              <div
                key={entry.name}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  fontSize: "12px"
                }}
              >
                <span>
                  <span style={{
                    color: COLORS[index % COLORS.length]
                  }}>
                    ●
                  </span>{" "}
                  {entry.name}
                </span>

                <strong>
                  {entry.visits.toLocaleString("en-IN")}
                </strong>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div style={panel}>
        <h3 style={{ margin: "0 0 16px" }}>
          Store Performance Ranking
        </h3>

        <div style={{ overflowX: "auto" }}>
          <table style={{
            width: "100%",
            borderCollapse: "collapse",
            minWidth: "800px"
          }}>
            <thead>
              <tr>
                {[
                  "Rank",
                  "Store ID",
                  "Category",
                  "District",
                  "Visits",
                  "Unique Devices",
                  "Avg Dwell (min)",
                  "Performance"
                ].map((heading) => (
                  <th key={heading} style={thStyle}>
                    {heading}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {ranking.map((store, index) => {
                const status = getPerformance(store, avgVisits);

                const statusColor =
                  status === "High Performing"
                    ? "#13B8A6"
                    : status === "Low Performing"
                      ? "#F59E0B"
                      : "#38BDF8";

                return (
                  <tr key={store.Store_ID}>
                    <td style={tdStyle}>{index + 1}</td>

                    <td style={{
                      ...tdStyle,
                      color: "#38BDF8",
                      fontWeight: 600
                    }}>
                      {store.Store_ID}
                    </td>

                    <td style={tdStyle}>
                      {store.Store_Category}
                    </td>

                    <td style={tdStyle}>
                      {store.District}
                    </td>

                    <td style={tdStyle}>
                      {Number(store.Total_Visits || 0).toLocaleString("en-IN")}
                    </td>

                    <td style={tdStyle}>
                      {Number(store.Unique_Devices || 0).toLocaleString("en-IN")}
                    </td>

                    <td style={tdStyle}>
                      {Number(store.Average_Dwell_Minutes || 0).toFixed(1)}
                    </td>

                    <td style={tdStyle}>
                      <span style={{
                        color: statusColor,
                        background: `${statusColor}18`,
                        padding: "5px 9px",
                        borderRadius: "20px",
                        fontSize: "11px",
                        whiteSpace: "nowrap"
                      }}>
                        {status}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

const sectionTitle = {
  margin: "0 0 7px",
  fontSize: "19px",
  color: "#F1F5F9"
};

const sectionDescription = {
  margin: 0,
  color: muted,
  fontSize: "13px"
};

const selectStyle = {
  background: "#1E293B",
  border: "1px solid #334155",
  color: "#E2E8F0",
  padding: "10px 12px",
  borderRadius: "8px",
  outline: "none"
};

const thStyle = {
  textAlign: "left",
  color: "#94A3B8",
  fontSize: "12px",
  fontWeight: 600,
  padding: "12px 10px",
  borderBottom: "1px solid #334155",
  whiteSpace: "nowrap"
};

const tdStyle = {
  padding: "12px 10px",
  borderBottom: "1px solid #253247",
  fontSize: "13px",
  whiteSpace: "nowrap"
};
