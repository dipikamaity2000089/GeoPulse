
import { useEffect, useState } from "react";
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Polyline,
  Popup
} from "react-leaflet";
import {
  Play,
  Pause,
  RotateCcw,
  MapPin,
  Users,
  Route,
  Activity
} from "lucide-react";
import "leaflet/dist/leaflet.css";

const locations = [
  { id: "S001", name: "T. Nagar", lat: 13.0418, lng: 80.2341 },
  { id: "S002", name: "Anna Nagar", lat: 13.0850, lng: 80.2101 },
  { id: "S003", name: "Adyar", lat: 13.0067, lng: 80.2570 },
  { id: "S004", name: "Velachery", lat: 12.9750, lng: 80.2212 },
  { id: "S005", name: "Guindy", lat: 13.0067, lng: 80.2206 },
  { id: "S006", name: "Mylapore", lat: 13.0339, lng: 80.2619 },
  { id: "S007", name: "Tambaram", lat: 12.9249, lng: 80.1000 },
  { id: "S008", name: "Porur", lat: 13.0358, lng: 80.1568 }
];

const haversine = (a, b) => {
  const toRad = value => value * Math.PI / 180;
  const latDiff = toRad(b.lat - a.lat);
  const lngDiff = toRad(b.lng - a.lng);

  const value =
    Math.sin(latDiff / 2) ** 2 +
    Math.cos(toRad(a.lat)) *
    Math.cos(toRad(b.lat)) *
    Math.sin(lngDiff / 2) ** 2;

  return 6371 * 2 * Math.atan2(Math.sqrt(value), Math.sqrt(1 - value));
};

const interpolate = (start, end, progress) => ({
  lat: start.lat + (end.lat - start.lat) * progress,
  lng: start.lng + (end.lng - start.lng) * progress
});

export default function LocationSimulator() {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [progress, setProgress] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [visits, setVisits] = useState(0);
  const [distance, setDistance] = useState(0);
  const [visited, setVisited] = useState([0]);

  const nextIndex = (currentIndex + 1) % locations.length;

  const currentPosition = interpolate(
    locations[currentIndex],
    locations[nextIndex],
    progress
  );

  const routePositions = [
    ...visited.map(index => [
      locations[index].lat,
      locations[index].lng
    ]),
    [currentPosition.lat, currentPosition.lng]
  ];

  useEffect(() => {
    if (!isRunning) return;

    const timer = setInterval(() => {
      setProgress(previous => {
        const nextProgress = previous + 0.025;

        if (nextProgress >= 1) {
          const next = (currentIndex + 1) % locations.length;

          setCurrentIndex(next);
          setVisited(previousVisited => [
            ...previousVisited,
            next
          ]);
          setVisits(previousVisits => previousVisits + 1);
          setDistance(previousDistance =>
            previousDistance +
            haversine(locations[currentIndex], locations[next])
          );

          return 0;
        }

        return nextProgress;
      });
    }, 250);

    return () => clearInterval(timer);
  }, [isRunning, currentIndex]);

  const handleLocationChange = event => {
    const index = Number(event.target.value);

    setSelectedIndex(index);
    setCurrentIndex(index);
    setProgress(0);
    setVisits(0);
    setDistance(0);
    setVisited([index]);
    setIsRunning(false);
  };

  const handleReset = () => {
    setIsRunning(false);
    setCurrentIndex(selectedIndex);
    setProgress(0);
    setVisits(0);
    setDistance(0);
    setVisited([selectedIndex]);
  };

  const cardStyle = {
    background: "#ffffff",
    border: "1px solid #e5eaf0",
    borderRadius: "12px",
    padding: "18px",
    flex: "1",
    minWidth: "150px"
  };

  const buttonStyle = {
    border: "none",
    borderRadius: "8px",
    padding: "11px 17px",
    display: "flex",
    alignItems: "center",
    gap: "8px",
    cursor: "pointer",
    fontWeight: "600"
  };

  return (
    <div style={{
      padding: "24px",
      color: "#20364b",
      background: "#f3f6f9",
      minHeight: "100vh"
    }}>

      <div style={{ marginBottom: "24px" }}>
        <h2 style={{ margin: 0, fontSize: "25px" }}>
          Location Simulator
        </h2>
        <p style={{ color: "#718096", marginTop: "7px" }}>
          Simulate customer mobility and retail store visits across Chennai.
        </p>
      </div>

      <div style={{
        display: "flex",
        flexWrap: "wrap",
        gap: "15px",
        marginBottom: "22px"
      }}>

        <div style={cardStyle}>
          <MapPin color="#3978c5" size={23} />
          <p style={{ color: "#718096", marginBottom: "5px" }}>
            Current Location
          </p>
          <h3>{locations[currentIndex].name}</h3>
        </div>

        <div style={cardStyle}>
          <Users color="#16a085" size={23} />
          <p style={{ color: "#718096", marginBottom: "5px" }}>
            Simulated Visits
          </p>
          <h3>{visits}</h3>
        </div>

        <div style={cardStyle}>
          <Route color="#8e62c7" size={23} />
          <p style={{ color: "#718096", marginBottom: "5px" }}>
            Distance Travelled
          </p>
          <h3>{distance.toFixed(2)} km</h3>
        </div>

        <div style={cardStyle}>
          <Activity color="#e49a36" size={23} />
          <p style={{ color: "#718096", marginBottom: "5px" }}>
            Simulation Status
          </p>
          <h3>{isRunning ? "Running" : "Paused"}</h3>
        </div>
      </div>

      <div style={{
        background: "#ffffff",
        border: "1px solid #e5eaf0",
        borderRadius: "12px",
        padding: "20px",
        marginBottom: "20px"
      }}>

        <div style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "15px"
        }}>

          <div>
            <h3 style={{ marginTop: 0 }}>Simulation Controls</h3>
            <label htmlFor="starting-store">
              Select Starting Store
            </label>
            <br />

            <select
              id="starting-store"
              value={selectedIndex}
              onChange={handleLocationChange}
              disabled={isRunning}
              style={{
                marginTop: "9px",
                padding: "10px",
                border: "1px solid #d5dce5",
                borderRadius: "7px",
                minWidth: "190px"
              }}
            >
              {locations.map((location, index) => (
                <option key={location.id} value={index}>
                  {location.name}
                </option>
              ))}
            </select>
          </div>

          <div style={{
            display: "flex",
            flexWrap: "wrap",
            gap: "10px"
          }}>
            <button
              onClick={() => setIsRunning(true)}
              disabled={isRunning}
              style={{
                ...buttonStyle,
                background: isRunning ? "#dce5ee" : "#2475c5",
                color: isRunning ? "#718096" : "#ffffff"
              }}
            >
              <Play size={17} /> Start
            </button>

            <button
              onClick={() => setIsRunning(false)}
              disabled={!isRunning}
              style={{
                ...buttonStyle,
                background: "#e9eef5",
                color: "#34495e"
              }}
            >
              <Pause size={17} /> Pause
            </button>

            <button
              onClick={handleReset}
              style={{
                ...buttonStyle,
                background: "#fff0e8",
                color: "#d16b37"
              }}
            >
              <RotateCcw size={17} /> Reset
            </button>
          </div>
        </div>

        <div style={{ marginTop: "20px" }}>
          <div style={{
            display: "flex",
            justifyContent: "space-between",
            marginBottom: "8px",
            fontSize: "13px"
          }}>
            <span>Movement Progress</span>
            <span>{Math.round(progress * 100)}%</span>
          </div>

          <div style={{
            height: "9px",
            background: "#e8edf3",
            borderRadius: "10px",
            overflow: "hidden"
          }}>
            <div style={{
              width: `${progress * 100}%`,
              height: "100%",
              background: "#2475c5",
              transition: "width 0.2s"
            }} />
          </div>
        </div>
      </div>

      <div style={{
        background: "#ffffff",
        border: "1px solid #e5eaf0",
        borderRadius: "12px",
        padding: "15px"
      }}>
        <h3 style={{ margin: "5px 5px 15px" }}>
          Chennai Customer Movement Map
        </h3>

        <div style={{
          height: "480px",
          width: "100%",
          borderRadius: "10px",
          overflow: "hidden"
        }}>
          <MapContainer
            center={[13.0475, 80.2209]}
            zoom={11}
            style={{ height: "100%", width: "100%" }}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {locations.map((location, index) => (
              <CircleMarker
                key={location.id}
                center={[location.lat, location.lng]}
                radius={index === currentIndex ? 10 : 7}
                pathOptions={{
                  color: index === currentIndex ? "#e65c4f" : "#2475c5",
                  fillColor: index === currentIndex ? "#e65c4f" : "#2475c5",
                  fillOpacity: 0.85
                }}
              >
                <Popup>
                  <strong>{location.name}</strong>
                  <br />
                  Store ID: {location.id}
                </Popup>
              </CircleMarker>
            ))}

            <Polyline
              positions={routePositions}
              pathOptions={{
                color: "#e49a36",
                weight: 4,
                dashArray: "7, 8"
              }}
            />

            <CircleMarker
              center={[currentPosition.lat, currentPosition.lng]}
              radius={8}
              pathOptions={{
                color: "#16a085",
                fillColor: "#16a085",
                fillOpacity: 1
              }}
            >
              <Popup>Simulated Customer Position</Popup>
            </CircleMarker>
          </MapContainer>
        </div>

        <div style={{
          display: "flex",
          gap: "20px",
          flexWrap: "wrap",
          marginTop: "15px",
          fontSize: "13px",
          color: "#64748b"
        }}>
          <span>🔵 Retail Locations</span>
          <span>🟢 Simulated Customer</span>
          <span>🟠 Movement Route</span>
        </div>
      </div>

      <p style={{
        fontSize: "12px",
        color: "#8793a2",
        marginTop: "15px"
      }}>
        Note: This is a synthetic simulation for demonstration and
        retail mobility analysis. It does not track real customers.
        Map tiles require an internet connection.
      </p>
    </div>
  );
}
