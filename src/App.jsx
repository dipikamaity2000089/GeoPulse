
import { useState } from "react";
import "./App.css";

import GlobalOverview from "./GlobalOverview";
import FootfallHeatmap from "./FootfallHeatmap";
import StoreAnalysis from "./StoreAnalysis";
import MobilityPatterns from "./MobilityPatterns";
import Cannibalization from "./Cannibalization";
import CompetitorAnalysis from "./CompetitorAnalysis";
import StoreRecommendations from "./StoreRecommendations";
import LocationSimulator from "./LocationSimulator";

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const menuItems = [
    { name: "Overview", icon: "◫" },
    { name: "Footfall Heatmap", icon: "⌖" },
    { name: "Store Analysis", icon: "▤" },
    { name: "Mobility Patterns", icon: "⇄" },
    { name: "Cannibalization", icon: "◎" },
    { name: "Competitor Analysis", icon: "⌂" },
    { name: "Store Recommendations", icon: "✧" },
    { name: "Location Simulator", icon: "⌘" },
  ];

  const muted = "#94A3B8";

  return (
    <div
      style={{
        display: "flex",
        minHeight: "100vh",
        background: "#0B1120",
        color: "#E2E8F0",
        fontFamily: "Inter, Arial, sans-serif",
      }}
    >
      {sidebarOpen && (
        <aside
          style={{
            width: "245px",
            background: "#0F172A",
            borderRight: "1px solid #253247",
            padding: "22px 14px",
            flexShrink: 0,
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
              marginBottom: "35px",
              padding: "0 10px",
            }}
          >
            <div
              style={{
                width: "38px",
                height: "38px",
                borderRadius: "11px",
                background: "linear-gradient(135deg, #22D3EE, #6366F1)",
                display: "grid",
                placeItems: "center",
                fontWeight: 800,
                color: "#FFFFFF",
                fontSize: "18px",
              }}
            >
              G
            </div>

            <div>
              <div style={{ fontSize: "19px", fontWeight: 750 }}>
                GeoPulse
              </div>
              <div
                style={{
                  color: muted,
                  fontSize: "11px",
                  marginTop: "3px",
                }}
              >
                LOCATION INTELLIGENCE
              </div>
            </div>
          </div>

          <div
            style={{
              fontSize: "11px",
              color: muted,
              padding: "0 10px",
              marginBottom: "12px",
              letterSpacing: "1px",
            }}
          >
            WORKSPACE
          </div>

          <nav style={{ display: "grid", gap: "5px" }}>
            {menuItems.map((item) => {
              const active = activePage === item.name;

              return (
                <button
                  key={item.name}
                  onClick={() => setActivePage(item.name)}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "12px",
                    width: "100%",
                    textAlign: "left",
                    padding: "12px",
                    border: "none",
                    borderRadius: "9px",
                    cursor: "pointer",
                    background: active ? "#1E293B" : "transparent",
                    color: active ? "#22D3EE" : "#CBD5E1",
                    fontSize: "13px",
                    fontWeight: active ? 650 : 450,
                  }}
                >
                  <span style={{ fontSize: "17px", width: "22px" }}>
                    {item.icon}
                  </span>
                  {item.name}
                </button>
              );
            })}
          </nav>

          <div
            style={{
              marginTop: "35px",
              borderTop: "1px solid #253247",
              padding: "18px 10px",
              color: muted,
              fontSize: "12px",
              lineHeight: 1.7,
            }}
          >
            <div style={{ color: "#CBD5E1", fontWeight: 600 }}>
              GeoPulse Analytics
            </div>
            <div>Global retail intelligence platform</div>
            <div style={{ marginTop: "8px" }}>
              Dataset · 90 Days
            </div>
            <div>10 Cities · 6 Countries</div>
          </div>
        </aside>
      )}

      <main style={{ flex: 1, minWidth: 0 }}>
        <header
          style={{
            height: "68px",
            borderBottom: "1px solid #253247",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "0 25px",
            background: "#0F172A",
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "15px",
            }}
          >
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              style={{
                background: "transparent",
                border: "1px solid #334155",
                color: "#E2E8F0",
                borderRadius: "8px",
                padding: "8px 11px",
                cursor: "pointer",
              }}
            >
              ☰
            </button>

            <span style={{ fontSize: "14px", fontWeight: 600 }}>
              {activePage}
            </span>
          </div>

          <div style={{ color: muted, fontSize: "12px" }}>
            GLOBAL RETAIL INTELLIGENCE
          </div>
        </header>

        <section
          style={{
            padding: "25px",
            maxWidth: "1600px",
            margin: "auto",
          }}
        >
          {activePage === "Overview" ? (
            <GlobalOverview />
          ) : activePage === "Footfall Heatmap" ? (
            <FootfallHeatmap />
          ) : activePage === "Store Analysis" ? (
            <StoreAnalysis />
          ) : activePage === "Mobility Patterns" ? (
            <MobilityPatterns />
          ) : activePage === "Cannibalization" ? (
            <Cannibalization />
          ) : activePage === "Competitor Analysis" ? (
            <CompetitorAnalysis />
          ) : activePage === "Store Recommendations" ? (
            <StoreRecommendations />
          ) : activePage === "Location Simulator" ? (
            <LocationSimulator />
          ) : null}
        </section>
      </main>
    </div>
  );
}

export default App;
