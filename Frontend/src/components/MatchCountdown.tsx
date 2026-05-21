import { useState, useEffect, useRef } from "react";

interface CountdownProps {
  matchTime: string;
  teamA: string;
  teamB: string;
  teamAShort: string;
  teamBShort: string;
  venue: string;
  compact?: boolean;
}

const TEAM_COLORS: Record<string, string> = {
  "Chennai Super Kings": "#facc15",
  "Mumbai Indians": "#2563eb",
  "Royal Challengers Bengaluru": "#dc2626",
  "Kolkata Knight Riders": "#7c3aed",
  "Sunrisers Hyderabad": "#ea580c",
  "Rajasthan Royals": "#ec4899",
  "Punjab Kings": "#ef4444",
  "Delhi Capitals": "#3b82f6",
  "Gujarat Titans": "#1e3a8a",
  "Lucknow Super Giants": "#06b6d4",
};

function useCountdown(matchTime: string) {
  const [timeLeft, setTimeLeft] = useState({ days: 0, hours: 0, minutes: 0, seconds: 0, expired: false });

  useEffect(() => {
    const tick = () => {
      const diff = new Date(matchTime).getTime() - Date.now();
      if (diff <= 0) {
        setTimeLeft({ days: 0, hours: 0, minutes: 0, seconds: 0, expired: true });
        return;
      }
      setTimeLeft({
        days:    Math.floor(diff / 86400000),
        hours:   Math.floor((diff % 86400000) / 3600000),
        minutes: Math.floor((diff % 3600000) / 60000),
        seconds: Math.floor((diff % 60000) / 1000),
        expired: false,
      });
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, [matchTime]);

  return timeLeft;
}

function Digit({
  value,
  label,
  compact,
}: {
  value: number;
  label: string;
  compact?: boolean;
}) {
  const prev = useRef(value);
  const [flipping, setFlipping] = useState(false);

  useEffect(() => {
    if (prev.current !== value) {
      setFlipping(true);
      const t = setTimeout(() => setFlipping(false), 150);
      prev.current = value;
      return () => clearTimeout(t);
    }
  }, [value]);

  const display = String(value).padStart(2, "0");
  const w = compact ? "52px" : "72px";
  const h = compact ? "58px" : "80px";
  const fs = compact ? "1.7rem" : "2.4rem";

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <div
        style={{
          width: w,
          height: h,
          borderRadius: 8,
          background: "rgba(0,0,0,0.35)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          boxShadow: "0 4px 15px rgba(0,0,0,0.4)",
          border: "1px solid rgba(255,255,255,0.25)",
          transform: flipping ? "scaleY(0.85)" : "scaleY(1)",
          transition: "transform 0.15s ease",
          backdropFilter: "blur(4px)",
        }}
      >
        <span
          style={{
            fontSize: fs,
            fontWeight: 800,
            color: "#ffffff",
            WebkitTextFillColor: "#ffffff",
            fontVariantNumeric: "tabular-nums",
            letterSpacing: "-1px",
            fontFamily: "'Georgia', serif",
            textShadow: "0 1px 6px rgba(0,0,0,0.6)",
            lineHeight: 1,
          }}
        >
          {display}
        </span>
      </div>
      <span
        style={{
          fontSize: "0.6rem",
          fontWeight: 700,
          letterSpacing: "0.15em",
          textTransform: "uppercase",
          color: "rgba(255,255,255,0.8)",
        }}
      >
        {label}
      </span>
    </div>
  );
}

export function MatchCountdown({
  matchTime,
  teamA,
  teamB,
  teamAShort,
  teamBShort,
  venue,
  compact = false,
}: CountdownProps) {
  const { days, hours, minutes, seconds, expired } = useCountdown(matchTime);

  const matchDate = new Date(matchTime);
  const dateStr = matchDate.toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
  const timeStr = matchDate.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });

  const colorA = TEAM_COLORS[teamA] || "#6366f1";
  const colorB = TEAM_COLORS[teamB] || "#ec4899";

  if (expired) return null;

  // ── Compact hero variant ──────────────────────────────────────────────────
  if (compact) {
    return (
      <div
        style={{
          // Team color gradient — left=teamA, right=teamB, darkened with overlay
          background: `linear-gradient(135deg, ${colorA}dd 0%, ${colorA}99 40%, ${colorB}99 60%, ${colorB}dd 100%)`,
          border: "1px solid rgba(255,255,255,0.2)",
          borderRadius: "16px",
          padding: "20px",
          boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
          position: "relative",
          overflow: "hidden",
        }}
      >
        {/* Dark overlay so text stays readable */}
        <div style={{
          position: "absolute", inset: 0,
          background: "rgba(0,0,0,0.45)",
          borderRadius: "16px",
          pointerEvents: "none",
        }} />

        {/* Diagonal highlight stripe */}
        <div style={{
          position: "absolute", top: -30, right: -30,
          width: 120, height: 120,
          background: "rgba(255,255,255,0.06)",
          transform: "rotate(45deg)",
          pointerEvents: "none",
        }} />

        {/* All content above the overlay */}
        <div style={{ position: "relative", zIndex: 1 }}>

          {/* Header */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
            <span style={{
              display: "inline-flex", alignItems: "center", gap: 6,
              background: "rgba(255,255,255,0.15)", border: "1px solid rgba(255,255,255,0.3)",
              color: "#ffffff", fontSize: "0.65rem", fontWeight: 700,
              letterSpacing: "0.12em", textTransform: "uppercase",
              padding: "3px 10px", borderRadius: 999,
            }}>
              <span style={{
                width: 6, height: 6, borderRadius: "50%", background: "#fff",
                display: "inline-block",
                animation: "heroPulse 1.5s ease-in-out infinite",
              }} />
              Next Match
            </span>
            <span style={{ fontSize: "0.65rem", color: "rgba(255,255,255,0.75)", fontWeight: 500 }}>
              {dateStr} · {timeStr}
            </span>
          </div>

          {/* Teams */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 12, marginBottom: 18 }}>
            <span style={{
              flex: 1, textAlign: "right", fontSize: "0.9rem", fontWeight: 800,
              color: "#ffffff", letterSpacing: -0.3,
              textShadow: "0 1px 6px rgba(0,0,0,0.6)",
            }}>
              {teamA}
            </span>
            <div style={{
              background: "rgba(255,255,255,0.15)", border: "1px solid rgba(255,255,255,0.3)",
              borderRadius: 8, padding: "3px 8px", flexShrink: 0,
            }}>
              <span style={{ fontSize: "0.65rem", fontWeight: 900, color: "rgba(255,255,255,0.9)", letterSpacing: "0.1em" }}>VS</span>
            </div>
            <span style={{
              flex: 1, textAlign: "left", fontSize: "0.9rem", fontWeight: 800,
              color: "#ffffff", letterSpacing: -0.3,
              textShadow: "0 1px 6px rgba(0,0,0,0.6)",
            }}>
              {teamB}
            </span>
          </div>

          {/* Digits */}
          <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "center", gap: 6, marginBottom: 14 }}>
            {days > 0 && <Digit value={days} label="Days" compact />}
            <Digit value={hours} label="Hrs" compact />
            <div style={{ fontSize: "1.5rem", fontWeight: 800, color: "rgba(255,255,255,0.7)", lineHeight: "58px" }}>:</div>
            <Digit value={minutes} label="Min" compact />
            <div style={{ fontSize: "1.5rem", fontWeight: 800, color: "rgba(255,255,255,0.7)", lineHeight: "58px" }}>:</div>
            <Digit value={seconds} label="Sec" compact />
          </div>

          {/* Venue */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 5, fontSize: "0.68rem", color: "rgba(255,255,255,0.7)", fontWeight: 500 }}>
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ flexShrink: 0 }}>
              <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
              <circle cx="12" cy="10" r="3"/>
            </svg>
            {venue}
          </div>

        </div>

        <style>{`
          @keyframes heroPulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.5; transform: scale(0.8); }
          }
        `}</style>
      </div>
    );
  }

  // ── Full-width default variant ────────────────────────────────────────────
  return (
    <div
      style={{
        background: `linear-gradient(135deg, ${colorA}cc 0%, ${colorA}88 35%, ${colorB}88 65%, ${colorB}cc 100%)`,
        borderRadius: 16,
        padding: "24px 28px",
        marginBottom: 24,
        position: "relative",
        overflow: "hidden",
        border: "1px solid rgba(255,255,255,0.15)",
        boxShadow: "0 20px 60px rgba(0,0,0,0.4)",
      }}
    >
      {/* Dark overlay */}
      <div style={{
        position: "absolute", inset: 0,
        background: "rgba(0,0,0,0.5)",
        borderRadius: 16,
        pointerEvents: "none",
      }} />

      <div style={{ position: "relative", zIndex: 1 }}>
        {/* Header */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 }}>
          <span style={{
            display: "inline-flex", alignItems: "center", gap: 6,
            background: "rgba(255,255,255,0.15)", border: "1px solid rgba(255,255,255,0.3)",
            color: "#fff", fontSize: "0.7rem", fontWeight: 700,
            letterSpacing: "0.12em", textTransform: "uppercase",
            padding: "4px 10px", borderRadius: 999,
          }}>
            <span style={{
              width: 6, height: 6, borderRadius: "50%", background: "#fff",
              display: "inline-block",
              animation: "heroPulse 1.5s ease-in-out infinite",
            }} />
            Next Match
          </span>
          <span style={{ fontSize: "0.72rem", color: "rgba(255,255,255,0.6)", fontWeight: 500 }}>
            {dateStr} · {timeStr} IST
          </span>
        </div>

        {/* Teams */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 16, marginBottom: 20 }}>
          <span style={{ flex: 1, textAlign: "right", fontSize: "1.1rem", fontWeight: 800, color: "#fff", letterSpacing: -0.3, textShadow: "0 1px 6px rgba(0,0,0,0.5)" }}>
            {teamA}
          </span>
          <div style={{
            background: "rgba(255,255,255,0.1)", border: "1px solid rgba(255,255,255,0.2)",
            borderRadius: 8, padding: "4px 10px", flexShrink: 0,
          }}>
            <span style={{ fontSize: "0.7rem", fontWeight: 900, color: "rgba(255,255,255,0.7)", letterSpacing: "0.1em" }}>VS</span>
          </div>
          <span style={{ flex: 1, textAlign: "left", fontSize: "1.1rem", fontWeight: 800, color: "#fff", letterSpacing: -0.3, textShadow: "0 1px 6px rgba(0,0,0,0.5)" }}>
            {teamB}
          </span>
        </div>

        {/* Digits */}
        <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "center", gap: 8, marginBottom: 16 }}>
          {days > 0 && <Digit value={days} label="Days" />}
          <Digit value={hours} label="Hours" />
          <div style={{ fontSize: "2rem", fontWeight: 800, color: "rgba(255,255,255,0.5)", lineHeight: "80px" }}>:</div>
          <Digit value={minutes} label="Mins" />
          <div style={{ fontSize: "2rem", fontWeight: 800, color: "rgba(255,255,255,0.5)", lineHeight: "80px" }}>:</div>
          <Digit value={seconds} label="Secs" />
        </div>

        {/* Venue */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 5, fontSize: "0.72rem", color: "rgba(255,255,255,0.6)", fontWeight: 500 }}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ opacity: 0.7, flexShrink: 0 }}>
            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
            <circle cx="12" cy="10" r="3"/>
          </svg>
          {venue}
        </div>
      </div>

      <style>{`
        @keyframes heroPulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.5; transform: scale(0.8); }
        }
      `}</style>
    </div>
  );
}