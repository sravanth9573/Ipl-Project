import { useState, useEffect } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const IPL_VENUES = [
  "Wankhede Stadium",
  "M. Chinnaswamy Stadium",
  "Eden Gardens",
  "MA Chidambaram Stadium",
  "Arun Jaitley Stadium",
  "Rajiv Gandhi International Stadium",
  "Narendra Modi Stadium",
  "Sawai Mansingh Stadium",
  "PCA Stadium",
  "Ekana Cricket Stadium",
];

const SHORT_NAMES = {
  "Wankhede Stadium": "Wankhede",
  "M. Chinnaswamy Stadium": "Chinnaswamy",
  "Eden Gardens": "Eden Gardens",
  "MA Chidambaram Stadium": "MA Chidambaram",
  "Arun Jaitley Stadium": "Arun Jaitley",
  "Rajiv Gandhi International Stadium": "Rajiv Gandhi",
  "Narendra Modi Stadium": "Narendra Modi",
  "Sawai Mansingh Stadium": "Sawai Mansingh",
  "PCA Stadium": "PCA",
  "Ekana Cricket Stadium": "Ekana",
};

const WEATHER_ICONS = {
  Clear: "☀️",
  Clouds: "⛅",
  Rain: "🌧️",
  Drizzle: "🌦️",
  Thunderstorm: "⛈️",
  Snow: "❄️",
  Mist: "🌫️",
  Haze: "🌫️",
  Smoke: "💨",
};

// Sky gradient themes per weather condition
const SKY_THEMES = {
  Clear: {
    cardBg: "linear-gradient(145deg, #FF8C00 50%, #FFA733 55%, #FFD166 55%, #87CEEB 100%)",
    sunOrb: "radial-gradient(circle at 80% 20%, #FFEC80 0%, #FFB800 40%, transparent 90%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.88)",
    labelText: "rgba(255,255,255,0.75)",
    statBg: "rgba(255,255,255,0.20)",
    statBorder: "rgba(255,255,255,0.38)",
    badgeBg: "rgba(255,255,255,0.22)",
    badgeBorder: "rgba(255,255,255,0.4)",
    iconBg: "rgba(255,255,255,0.25)",
    tempColor: "#ffffff",
    conditionColor: "#fff",
    conditionBg: "rgba(255,255,255,0.2)",
    shadow: "0 8px 40px rgba(255,140,0,0.4)",
  },
  Clouds: {
    cardBg: "linear-gradient(145deg, #4a7fa5 0%, #6a9dc0 30%, #93b8d4 60%, #c5d8e8 100%)",
    sunOrb: "radial-gradient(circle at 75% 18%, rgba(255,255,255,0.3) 0%, transparent 60%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.85)",
    labelText: "rgba(255,255,255,0.72)",
    statBg: "rgba(255,255,255,0.20)",
    statBorder: "rgba(255,255,255,0.35)",
    badgeBg: "rgba(255,255,255,0.2)",
    badgeBorder: "rgba(255,255,255,0.38)",
    iconBg: "rgba(255,255,255,0.22)",
    tempColor: "#ffffff",
    conditionColor: "#fff",
    conditionBg: "rgba(255,255,255,0.18)",
    shadow: "0 8px 40px rgba(74,127,165,0.4)",
  },
  Rain: {
    cardBg: "linear-gradient(145deg, #0d2137 0%, #1a3a5c 28%, #1e5080 58%, #2563a8 100%)",
    sunOrb: "radial-gradient(circle at 70% 15%, rgba(100,160,220,0.2) 0%, transparent 60%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.82)",
    labelText: "rgba(255,255,255,0.65)",
    statBg: "rgba(255,255,255,0.12)",
    statBorder: "rgba(255,255,255,0.22)",
    badgeBg: "rgba(255,80,80,0.25)",
    badgeBorder: "rgba(255,100,100,0.4)",
    iconBg: "rgba(255,255,255,0.15)",
    tempColor: "#7dd3fc",
    conditionColor: "#fca5a5",
    conditionBg: "rgba(220,38,38,0.2)",
    shadow: "0 8px 40px rgba(13,33,55,0.6)",
  },
  Drizzle: {
    cardBg: "linear-gradient(145deg, #1a3a5c 0%, #2a5580 30%, #3d7aaa 60%, #6aaed6 100%)",
    sunOrb: "radial-gradient(circle at 72% 16%, rgba(120,180,230,0.25) 0%, transparent 60%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.83)",
    labelText: "rgba(255,255,255,0.67)",
    statBg: "rgba(255,255,255,0.14)",
    statBorder: "rgba(255,255,255,0.24)",
    badgeBg: "rgba(255,160,50,0.25)",
    badgeBorder: "rgba(255,180,70,0.4)",
    iconBg: "rgba(255,255,255,0.16)",
    tempColor: "#bae6fd",
    conditionColor: "#fde68a",
    conditionBg: "rgba(217,119,6,0.22)",
    shadow: "0 8px 40px rgba(26,58,92,0.5)",
  },
  Thunderstorm: {
    cardBg: "linear-gradient(145deg, #0f0320 0%, #1e0840 28%, #3b1270 58%, #5b21b6 100%)",
    sunOrb: "radial-gradient(circle at 68% 14%, rgba(167,139,250,0.3) 0%, transparent 55%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.80)",
    labelText: "rgba(255,255,255,0.62)",
    statBg: "rgba(255,255,255,0.10)",
    statBorder: "rgba(255,255,255,0.18)",
    badgeBg: "rgba(220,38,38,0.28)",
    badgeBorder: "rgba(248,113,113,0.4)",
    iconBg: "rgba(255,255,255,0.12)",
    tempColor: "#c4b5fd",
    conditionColor: "#fca5a5",
    conditionBg: "rgba(220,38,38,0.22)",
    shadow: "0 8px 40px rgba(15,3,32,0.7)",
  },
  Snow: {
    cardBg: "linear-gradient(145deg, #90c8e8 0%, #b8d8f0 30%, #d4ecf8 60%, #eef6fc 100%)",
    sunOrb: "radial-gradient(circle at 78% 18%, rgba(255,255,255,0.6) 0%, transparent 55%)",
    textColor: "#1a4a6e",
    subText: "rgba(26,74,110,0.78)",
    labelText: "rgba(26,74,110,0.62)",
    statBg: "rgba(255,255,255,0.45)",
    statBorder: "rgba(255,255,255,0.65)",
    badgeBg: "rgba(255,255,255,0.4)",
    badgeBorder: "rgba(255,255,255,0.6)",
    iconBg: "rgba(255,255,255,0.5)",
    tempColor: "#1a4a6e",
    conditionColor: "#2563eb",
    conditionBg: "rgba(37,99,235,0.12)",
    shadow: "0 8px 40px rgba(100,180,230,0.35)",
  },
  Mist: {
    cardBg: "linear-gradient(145deg, #546e7a 0%, #78909c 30%, #90a4ae 60%, #b0bec5 100%)",
    sunOrb: "radial-gradient(circle at 72% 17%, rgba(255,255,255,0.2) 0%, transparent 55%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.82)",
    labelText: "rgba(255,255,255,0.65)",
    statBg: "rgba(255,255,255,0.18)",
    statBorder: "rgba(255,255,255,0.30)",
    badgeBg: "rgba(255,255,255,0.18)",
    badgeBorder: "rgba(255,255,255,0.32)",
    iconBg: "rgba(255,255,255,0.2)",
    tempColor: "#ffffff",
    conditionColor: "#fff",
    conditionBg: "rgba(255,255,255,0.18)",
    shadow: "0 8px 40px rgba(84,110,122,0.4)",
  },
  Haze: {
    cardBg: "linear-gradient(145deg, #a05c10 0%, #c47a2a 28%, #d4914d 58%, #f5c880 100%)",
    sunOrb: "radial-gradient(circle at 76% 16%, rgba(255,220,100,0.5) 0%, transparent 60%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.84)",
    labelText: "rgba(255,255,255,0.68)",
    statBg: "rgba(255,255,255,0.18)",
    statBorder: "rgba(255,255,255,0.32)",
    badgeBg: "rgba(255,255,255,0.2)",
    badgeBorder: "rgba(255,255,255,0.35)",
    iconBg: "rgba(255,255,255,0.22)",
    tempColor: "#ffffff",
    conditionColor: "#fff",
    conditionBg: "rgba(255,255,255,0.2)",
    shadow: "0 8px 40px rgba(160,92,16,0.45)",
  },
  default: {
    cardBg: "linear-gradient(145deg, #4a7fa5 0%, #6a9dc0 30%, #93b8d4 60%, #c5d8e8 100%)",
    sunOrb: "radial-gradient(circle at 75% 18%, rgba(255,255,255,0.3) 0%, transparent 60%)",
    textColor: "#ffffff",
    subText: "rgba(255,255,255,0.85)",
    labelText: "rgba(255,255,255,0.72)",
    statBg: "rgba(255,255,255,0.20)",
    statBorder: "rgba(255,255,255,0.35)",
    badgeBg: "rgba(255,255,255,0.2)",
    badgeBorder: "rgba(255,255,255,0.38)",
    iconBg: "rgba(255,255,255,0.22)",
    tempColor: "#ffffff",
    conditionColor: "#fff",
    conditionBg: "rgba(255,255,255,0.18)",
    shadow: "0 8px 40px rgba(74,127,165,0.4)",
  },
};

function getSkyTheme(weather) {
  return SKY_THEMES[weather] || SKY_THEMES.default;
}

function getCondition(weather) {
  if (["Rain", "Thunderstorm", "Drizzle"].includes(weather))
    return { text: "⚠ Play may be affected", key: "bad" };
  if (weather === "Clear")
    return { text: "✓ Ideal playing conditions", key: "good" };
  return { text: "● Conditions look OK", key: "ok" };
}

function SkeletonCard() {
  return (
    <div style={{
      background: "linear-gradient(145deg, #4a7fa5 0%, #93b8d4 100%)",
      borderRadius: 20,
      padding: 28,
      minHeight: 220,
    }}>
      {[["50%", 12], ["70%", 20], ["35%", 60], ["100%", 76]].map(([w, h], i) => (
        <div key={i} style={{
          width: w, height: h,
          background: "linear-gradient(90deg,rgba(255,255,255,0.15) 25%,rgba(255,255,255,0.28) 50%,rgba(255,255,255,0.15) 75%)",
          backgroundSize: "200% 100%",
          borderRadius: 8,
          marginBottom: 12,
          animation: "shimmer 1.4s ease-in-out infinite",
        }} />
      ))}
      <style>{`@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}`}</style>
    </div>
  );
}

function WeatherCard({ venue }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (!venue) return;
    setLoading(true);
    setError(null);
    setData(null);
    setVisible(false);

    fetch(`${API_BASE}/weather/${encodeURIComponent(venue)}`)
      .then((r) => r.json())
      .then((json) => {
        if (json.status === "success") {
          setData(json);
          setTimeout(() => setVisible(true), 30);
        } else {
          setError(json.message || "Weather unavailable");
        }
      })
      .catch(() => setError("Could not reach server"))
      .finally(() => setLoading(false));
  }, [venue]);

  if (loading) return <SkeletonCard />;

  if (error) {
    return (
      <div style={{
        background: "linear-gradient(145deg, #1a3a5c, #2563a8)",
        borderRadius: 20,
        padding: 28,
        color: "#bae6fd",
        fontSize: 14,
        display: "flex",
        alignItems: "center",
        gap: 12,
      }}>
        <span style={{ fontSize: 24 }}>⚠️</span>
        <span>{error}</span>
      </div>
    );
  }

  if (!data) return null;

  const theme = getSkyTheme(data.weather);
  const condition = getCondition(data.weather);
  const icon = WEATHER_ICONS[data.weather] || "🌡️";

  // Condition badge colors based on key
  const badgeColors = {
    good:  { bg: "rgba(34,197,94,0.25)",  border: "rgba(74,222,128,0.5)",  text: "#bbf7d0" },
    bad:   { bg: "rgba(239,68,68,0.25)",   border: "rgba(252,165,165,0.5)", text: "#fecaca" },
    ok:    { bg: "rgba(234,179,8,0.25)",   border: "rgba(253,224,71,0.5)",  text: "#fef08a" },
  };
  const badge = badgeColors[condition.key];

  return (
    <div style={{
      position: "relative",
      background: theme.cardBg,
      borderRadius: 20,
      overflow: "hidden",
      boxShadow: theme.shadow,
      opacity: visible ? 1 : 0,
      transform: visible ? "translateY(0)" : "translateY(12px)",
      transition: "opacity 0.4s ease, transform 0.4s ease, background 0.6s ease",
    }}>
      {/* Soft orb / light source overlay */}
      <div style={{
        position: "absolute", inset: 0,
        background: theme.sunOrb,
        pointerEvents: "none",
      }} />

      {/* Subtle texture dots */}
      <div style={{
        position: "absolute", inset: 0,
        backgroundImage: "radial-gradient(circle, rgba(255,255,255,0.06) 1px, transparent 1px)",
        backgroundSize: "28px 28px",
        pointerEvents: "none",
      }} />

      <div style={{ position: "relative", padding: 28 }}>

        {/* Header row */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <p style={{
              fontSize: 10, letterSpacing: "0.14em",
              color: theme.labelText,
              textTransform: "uppercase",
              margin: "0 0 5px", fontWeight: 700,
            }}>
              Match Day Weather
            </p>
            <p style={{
              color: theme.textColor,
              fontWeight: 800, fontSize: 17,
              margin: 0,
              textShadow: "0 1px 4px rgba(0,0,0,0.18)",
            }}>
              {venue}
            </p>
          </div>

          {/* Icon circle */}
          <div style={{
            width: 62, height: 62,
            borderRadius: "50%",
            background: theme.iconBg,
            border: "2px solid rgba(255,255,255,0.35)",
            backdropFilter: "blur(8px)",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: 30,
            boxShadow: "0 4px 16px rgba(0,0,0,0.15)",
          }}>
            {icon}
          </div>
        </div>

        {/* Temperature */}
        <div style={{ display: "flex", alignItems: "flex-end", gap: 6, marginTop: 22 }}>
          <span style={{
            fontSize: 72, fontWeight: 900,
            color: theme.tempColor, lineHeight: 1,
            letterSpacing: "-3px",
            textShadow: "0 2px 12px rgba(0,0,0,0.2)",
          }}>
            {Math.round(data.temperature)}
          </span>
          <span style={{
            fontSize: 24, color: theme.subText,
            marginBottom: 10, fontWeight: 600,
          }}>°C</span>
          <span style={{
            fontSize: 14, color: theme.subText,
            marginBottom: 12, marginLeft: 6,
            textTransform: "capitalize", fontWeight: 500,
          }}>
            {data.description}
          </span>
        </div>

        {/* Stats row */}
        <div style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr 1fr",
          gap: 10, marginTop: 20,
        }}>
          {[
            { label: "Humidity", value: `${data.humidity}%`, icon: "💧" },
            { label: "Wind",     value: `${parseFloat(data.wind_speed).toFixed(1)} m/s`, icon: "💨" },
            { label: "Pressure", value: `${data.pressure} hPa`, icon: "🔵" },
          ].map(({ label, value, icon: statIcon }) => (
            <div key={label} style={{
              background: theme.statBg,
              borderRadius: 14,
              padding: "14px 8px",
              textAlign: "center",
              border: `1px solid ${theme.statBorder}`,
              backdropFilter: "blur(6px)",
            }}>
              <p style={{ fontSize: 18, margin: "0 0 5px" }}>{statIcon}</p>
              <p style={{
                fontSize: 9, textTransform: "uppercase",
                letterSpacing: "0.1em",
                color: theme.labelText, margin: 0, fontWeight: 700,
              }}>
                {label}
              </p>
              <p style={{
                color: theme.textColor, fontWeight: 800,
                fontSize: 13, margin: "5px 0 0",
              }}>
                {value}
              </p>
            </div>
          ))}
        </div>

        {/* Condition badge */}
        <div style={{
          marginTop: 16,
          display: "inline-flex",
          alignItems: "center",
          gap: 6,
          background: badge.bg,
          border: `1px solid ${badge.border}`,
          borderRadius: 999,
          padding: "6px 16px",
          backdropFilter: "blur(4px)",
        }}>
          <p style={{
            fontSize: 12, fontWeight: 700,
            color: badge.text, margin: 0,
          }}>
            {condition.text}
          </p>
        </div>

      </div>
    </div>
  );
}

export default function WeatherWidget() {
  const [selectedVenue, setSelectedVenue] = useState(IPL_VENUES[0]);

  return (
    <section style={{ margin: "32px 0" }}>
      {/* Header */}
      <div style={{
        display: "flex", alignItems: "center",
        justifyContent: "space-between",
        flexWrap: "wrap", gap: 12, marginBottom: 16,
      }}>
        <h2 style={{
          color: "#0f172a", fontWeight: 700,
          fontSize: 18, margin: 0,
          display: "flex", alignItems: "center", gap: 8,
        }}>
          🌤️ Stadium Weather
        </h2>

        <select
          value={selectedVenue}
          onChange={(e) => setSelectedVenue(e.target.value)}
          style={{
            background: "#ffffff", color: "#0f172a",
            fontSize: 13, borderRadius: 10,
            padding: "8px 14px",
            border: "1px solid #e2e8f0",
            cursor: "pointer", outline: "none",
            boxShadow: "0 1px 4px rgba(0,0,0,0.06)",
          }}
        >
          {IPL_VENUES.map((v) => (
            <option key={v} value={v}>{v}</option>
          ))}
        </select>
      </div>

      {/* Card */}
      <WeatherCard venue={selectedVenue} />

      {/* Quick-pick chips */}
      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 14 }}>
        {IPL_VENUES.slice(0, 6).map((v) => {
          const isActive = selectedVenue === v;
          return (
            <button
              key={v}
              onClick={() => setSelectedVenue(v)}
              style={{
                fontSize: 12, padding: "6px 16px",
                borderRadius: 999,
                border: isActive ? "1px solid #378ADD" : "1px solid #e2e8f0",
                background: isActive ? "#378ADD" : "#ffffff",
                color: isActive ? "#ffffff" : "#64748b",
                cursor: "pointer",
                transition: "all 0.2s ease",
                fontWeight: isActive ? 600 : 400,
                boxShadow: isActive ? "0 2px 8px #378ADD40" : "0 1px 3px rgba(0,0,0,0.06)",
              }}
            >
              {SHORT_NAMES[v] || v}
            </button>
          );
        })}
      </div>
    </section>
  );
}
