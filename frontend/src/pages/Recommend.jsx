import React, { useState } from "react";
import axios from "axios";

export default function Recommend() {
  const [weather, setWeather] = useState(null);
  const [occasion, setOcc] = useState("casual");
  const [outfit, setOutfit] = useState(null);
  const [locText, setLocText] = useState("");
  const [loading, setLoading] = useState(false);
  const [recLoading, setRecLoading] = useState(false);

  const fetchWeather = async () => {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser.");
      return;
    }

    setLoading(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude, longitude } = pos.coords;
        setLocText(`Location: Lat ${latitude.toFixed(2)}, Lon ${longitude.toFixed(2)}`);
        try {
          const r = await axios.get(`/api/weather?lat=${latitude}&lon=${longitude}`);
          setWeather(r.data);
        } catch {
          alert("Unable to fetch weather data.");
        }
        setLoading(false);
      },
      () => {
        alert("Failed to get your location. Please allow location access.");
        setLoading(false);
      }
    );
  };

  const getRecommend = async () => {
    if (!weather) {
      alert("Please get your weather first.");
      return;
    }
    setRecLoading(true);
    try {
      const r = await axios.post("/api/recommend", { weather, occasion });
      setOutfit({
        tops: r.data.top ? [r.data.top] : [],
        bottoms: r.data.bottom ? [r.data.bottom] : [],
      });
    } catch {
      alert("Recommendation failed.");
    }
    setRecLoading(false);
  };

  return (
    <div>
      <h2>Recommend</h2>
      <div className="controls">
        <button className="btn" onClick={fetchWeather} disabled={loading}>
          {loading ? "Detecting..." : "Get My Location & Weather"}
        </button>
        <select
          className="select"
          value={occasion}
          onChange={(e) => setOcc(e.target.value)}
        >
          <option value="casual">Casual</option>
          <option value="formal">Formal</option>
          <option value="party">Party</option>
        </select>
        <button className="btn" onClick={getRecommend} disabled={recLoading}>
          {recLoading ? "Recommending..." : "Recommend"}
        </button>
      </div>

      {locText && <div style={{ marginBottom: 8 }}>{locText}</div>}
      {weather && (
        <div style={{ marginBottom: 12 }}>
          <strong>Weather:</strong> {weather.weather?.[0]?.description} • {weather.main?.temp}°C
        </div>
      )}

      {recLoading && (
        <div style={{ textAlign: "center", marginTop: 40 }}>
          <div className="spinner" />
          <div style={{ color: "#ccc", marginTop: 10 }}>Finding your perfect outfit...</div>
        </div>
      )}

      {!recLoading && outfit && (
        <div style={{ marginTop: 30 }}>
          <h3 style={{ textAlign: "center", marginBottom: 20 }}>👕 Suggested Outfit 👖</h3>
          <div
            style={{
              display: "flex",
              justifyContent: "center",
              gap: "2.5rem",
              flexWrap: "wrap",
            }}
          >
            {outfit.tops?.map((top) => (
              <div
                key={top.id}
                style={{
                  backgroundColor: "#0b1622",
                  borderRadius: "12px",
                  padding: "12px",
                  width: "220px",
                  textAlign: "center",
                  boxShadow: "0 0 10px rgba(0,0,0,0.3)",
                }}
              >
                <img
                  src={top.url}
                  alt={top.label}
                  style={{
                    width: "100%",
                    borderRadius: "10px",
                    marginBottom: "10px",
                  }}
                />
                <div style={{ fontWeight: "bold", color: "white" }}>{top.label}</div>
                <div style={{ color: "#ccc", fontSize: "14px" }}>TOP</div>
              </div>
            ))}

            {outfit.bottoms?.map((bot) => (
              <div
                key={bot.id}
                style={{
                  backgroundColor: "#0b1622",
                  borderRadius: "12px",
                  padding: "12px",
                  width: "220px",
                  textAlign: "center",
                  boxShadow: "0 0 10px rgba(0,0,0,0.3)",
                }}
              >
                <img
                  src={bot.url}
                  alt={bot.label}
                  style={{
                    width: "100%",
                    borderRadius: "10px",
                    marginBottom: "10px",
                  }}
                />
                <div style={{ fontWeight: "bold", color: "white" }}>{bot.label}</div>
                <div style={{ color: "#ccc", fontSize: "14px" }}>BOTTOM</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <style>{`
        .spinner {
          width: 40px;
          height: 40px;
          border: 4px solid rgba(255,255,255,0.2);
          border-top-color: #3b82f6;
          border-radius: 50%;
          animation: spin 1s linear infinite;
          margin: 0 auto;
        }
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
