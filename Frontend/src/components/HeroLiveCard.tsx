import { useEffect, useState } from "react";
import { API_BASE_URL } from "@/lib/api";
import { TeamLogo } from "@/components/team-logo";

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

interface HeroLiveCardProps {
  matchId: string;
  team1: string;
  team2: string;
}

export function HeroLiveCard({ matchId, team1, team2 }: HeroLiveCardProps) {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/live-scorecard/${matchId}`);
        const json = await res.json();
        if (!json.error) setData(json);
      } catch {}
      finally { setLoading(false); }
    };
    fetchData();
    const id = setInterval(fetchData, 10000);
    return () => clearInterval(id);
  }, [matchId]);

  const colorA = TEAM_COLORS[team1] || "#6366f1";
  const colorB = TEAM_COLORS[team2] || "#ec4899";

  // Find batting team and bowling team from whichever team has batting players
  const battingTeam = data?.team1?.players?.some((p: any) => p.status === "batting")
    ? data.team1
    : data?.team2?.players?.some((p: any) => p.status === "batting")
    ? data.team2
    : null;

  const bowlingTeam = data?.team1?.players?.some((p: any) => p.status === "bowling")
    ? data.team1
    : data?.team2?.players?.some((p: any) => p.status === "bowling")
    ? data.team2
    : null;

  const batsmen = battingTeam?.players?.filter((p: any) => p.status === "batting") ?? [];
  const bowlers = bowlingTeam?.players?.filter((p: any) => p.status === "bowling").slice(0, 2) ?? [];

  const ballStyle = (b: string) => {
    if (b === "6")  return { bg: "#16a34a", color: "#fff" };
    if (b === "4")  return { bg: "#15803d", color: "#fff" };
    if (b === "W")  return { bg: "#dc2626", color: "#fff" };
    if (b === "0")  return { bg: "rgba(255,255,255,0.08)", color: "rgba(255,255,255,0.4)" };
    return            { bg: "rgba(255,255,255,0.15)", color: "#fff" };
  };

  return (
    <div style={{
      background: `linear-gradient(135deg, ${colorA}cc 0%, ${colorA}88 40%, ${colorB}88 60%, ${colorB}cc 100%)`,
      border: "1px solid rgba(255,255,255,0.2)",
      borderRadius: 16,
      overflow: "hidden",
      boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
      position: "relative",
    }}>
      {/* Dark overlay for readability */}
      <div style={{ position: "absolute", inset: 0, background: "rgba(0,0,0,0.52)", pointerEvents: "none" }} />

      <div style={{ position: "relative", zIndex: 1 }}>

        {/* ── Header ── */}
        <div style={{
          display: "flex", alignItems: "center", justifyContent: "space-between",
          padding: "10px 16px",
          borderBottom: "1px solid rgba(255,255,255,0.1)",
          background: "rgba(0,0,0,0.18)",
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: 7 }}>
            <span style={{
              width: 8, height: 8, borderRadius: "50%", background: "#ef4444",
              display: "inline-block", animation: "livePulse 1s ease-in-out infinite",
            }} />
            <span style={{ fontSize: 11, fontWeight: 800, letterSpacing: "0.15em", color: "#ef4444", textTransform: "uppercase" }}>
              Live
            </span>
          </div>
          <span style={{ fontSize: 11, color: "rgba(255,255,255,0.5)" }}>
            {data?.status || "In Progress"}
          </span>
        </div>

        {/* ── Loading ── */}
        {loading && (
          <div style={{ padding: 24, textAlign: "center", color: "rgba(255,255,255,0.4)", fontSize: 13 }}>
            Loading scorecard…
          </div>
        )}

        {/* ── Main content ── */}
        {!loading && data && (
          <>
            {/* Scores */}
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "14px 16px 6px" }}>

              {/* Team 1 */}
              <div style={{ flex: 1 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 5 }}>
                  <TeamLogo teamId={team1} size={28} />
                  <span style={{ fontSize: 12, fontWeight: 700, color: "rgba(255,255,255,0.8)" }}>
                    {data.team1?.name?.split(" ").slice(-1)[0]}
                  </span>
                </div>
                <div style={{ fontSize: 26, fontWeight: 900, color: "#fff", lineHeight: 1 }}>
                  {data.team1?.score || "—"}
                </div>
                {data.team1?.overs && (
                  <div style={{ fontSize: 11, color: "rgba(255,255,255,0.45)", marginTop: 3 }}>
                    ({data.team1.overs} ov) · RR {Number(data.team1.runRate).toFixed(2)}
                  </div>
                )}
              </div>

              {/* VS badge */}
              <div style={{ padding: "0 10px" }}>
                <div style={{
                  background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.15)",
                  borderRadius: 6, padding: "3px 7px",
                  fontSize: 10, fontWeight: 900, color: "rgba(255,255,255,0.45)", letterSpacing: "0.1em",
                }}>VS</div>
              </div>

              {/* Team 2 */}
              <div style={{ flex: 1, textAlign: "right" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "flex-end", gap: 8, marginBottom: 5 }}>
                  <span style={{ fontSize: 12, fontWeight: 700, color: "rgba(255,255,255,0.8)" }}>
                    {data.team2?.name?.split(" ").slice(-1)[0]}
                  </span>
                  <TeamLogo teamId={team2} size={28} />
                </div>
                <div style={{ fontSize: 26, fontWeight: 900, color: data.team2?.score ? "#fff" : "rgba(255,255,255,0.35)", lineHeight: 1 }}>
                  {data.team2?.score || "Yet to bat"}
                </div>
                {data.team2?.overs && (
                  <div style={{ fontSize: 11, color: "rgba(255,255,255,0.45)", marginTop: 3 }}>
                    ({data.team2.overs} ov) · RR {Number(data.team2.runRate).toFixed(2)}
                  </div>
                )}
              </div>
            </div>

            {/* Toss */}
            {data.tossWinner && (
              <div style={{ textAlign: "center", fontSize: 11, color: "rgba(255,255,255,0.35)", paddingBottom: 8 }}>
                {data.tossWinner} chose to {data.tossChoice}
              </div>
            )}

            <div style={{ margin: "0 16px", height: 1, background: "rgba(255,255,255,0.08)" }} />

            {/* Batting */}
            {batsmen.length > 0 && (
              <div style={{ padding: "10px 16px 4px" }}>
                <div style={{ fontSize: 10, fontWeight: 700, color: "rgba(255,255,255,0.4)", textTransform: "uppercase", letterSpacing: "0.12em", marginBottom: 7 }}>
                  Batting
                </div>
                {batsmen.map((p: any, i: number) => (
                  <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 5 }}>
                    <span style={{ fontSize: 13, color: "#fff", fontWeight: 600 }}>
                      {p.name} <span style={{ color: "rgba(255,255,255,0.4)", fontSize: 11 }}>*</span>
                    </span>
                    <span style={{ fontSize: 12, color: "rgba(255,255,255,0.75)" }}>
                      {p.runs} <span style={{ color: "rgba(255,255,255,0.35)" }}>({p.balls})</span>
                      {(p.fours > 0 || p.sixes > 0) && (
                        <span style={{ fontSize: 10, color: "rgba(255,255,255,0.35)", marginLeft: 6 }}>
                          {p.fours > 0 && `${p.fours}×4`} {p.sixes > 0 && `${p.sixes}×6`}
                        </span>
                      )}
                    </span>
                  </div>
                ))}
              </div>
            )}

            {/* Bowling */}
            {bowlers.length > 0 && (
              <div style={{ padding: "4px 16px 10px" }}>
                <div style={{ fontSize: 10, fontWeight: 700, color: "rgba(255,255,255,0.4)", textTransform: "uppercase", letterSpacing: "0.12em", marginBottom: 7 }}>
                  Bowling
                </div>
                {bowlers.map((p: any, i: number) => (
                  <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 5 }}>
                    <span style={{ fontSize: 13, color: "#fff", fontWeight: 600 }}>{p.name}</span>
                    <span style={{ fontSize: 12, color: "rgba(255,255,255,0.75)" }}>
                      {p.runs}/{p.wickets ?? 0} <span style={{ color: "rgba(255,255,255,0.35)" }}>({p.overs ?? Math.floor((p.balls ?? 0) / 6)}.{(p.balls ?? 0) % 6})</span>
                    </span>
                  </div>
                ))}
              </div>
            )}

            <div style={{ margin: "0 16px", height: 1, background: "rgba(255,255,255,0.08)" }} />

            {/* Recent balls */}
            {data.recentBalls?.length > 0 && (
              <div style={{ padding: "10px 16px" }}>
                <div style={{ fontSize: 10, fontWeight: 700, color: "rgba(255,255,255,0.4)", textTransform: "uppercase", letterSpacing: "0.12em", marginBottom: 8 }}>
                  This over
                </div>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {data.recentBalls.map((b: string, i: number) => {
                    const s = ballStyle(b);
                    return (
                      <div key={i} style={{
                        width: 30, height: 30, borderRadius: "50%",
                        background: s.bg, border: "1px solid rgba(255,255,255,0.2)",
                        display: "flex", alignItems: "center", justifyContent: "center",
                        fontSize: 12, fontWeight: 800, color: s.color,
                      }}>
                        {b}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Footer: RRR / Partnership / Projected */}
            {(data.requiredRunRate > 0 || data.currentPartnership || data.projectedScore > 0) && (
              <div style={{
                display: "flex", justifyContent: "space-around",
                padding: "9px 16px 13px",
                borderTop: "1px solid rgba(255,255,255,0.08)",
                background: "rgba(0,0,0,0.15)",
              }}>
                {data.requiredRunRate > 0 && (
                  <div style={{ textAlign: "center" }}>
                    <div style={{ fontSize: 15, fontWeight: 900, color: "#fff" }}>
                      {Number(data.requiredRunRate).toFixed(2)}
                    </div>
                    <div style={{ fontSize: 10, color: "rgba(255,255,255,0.4)", textTransform: "uppercase", letterSpacing: "0.1em", marginTop: 2 }}>RRR</div>
                  </div>
                )}
                {data.currentPartnership && (
                  <div style={{ textAlign: "center" }}>
                    <div style={{ fontSize: 15, fontWeight: 900, color: "#fff" }}>
                      {data.currentPartnership.runs} ({data.currentPartnership.balls})
                    </div>
                    <div style={{ fontSize: 10, color: "rgba(255,255,255,0.4)", textTransform: "uppercase", letterSpacing: "0.1em", marginTop: 2 }}>Partnership</div>
                  </div>
                )}
                {data.projectedScore > 0 && (
                  <div style={{ textAlign: "center" }}>
                    <div style={{ fontSize: 15, fontWeight: 900, color: "#fff" }}>{data.projectedScore}</div>
                    <div style={{ fontSize: 10, color: "rgba(255,255,255,0.4)", textTransform: "uppercase", letterSpacing: "0.1em", marginTop: 2 }}>Projected</div>
                  </div>
                )}
              </div>
            )}
          </>
        )}

        {/* No data fallback */}
        {!loading && !data && (
          <div style={{ padding: 20, textAlign: "center", color: "rgba(255,255,255,0.4)", fontSize: 13 }}>
            Scorecard unavailable
          </div>
        )}

      </div>

      <style>{`
        @keyframes livePulse {
          0%,100%{opacity:1;transform:scale(1)}
          50%{opacity:0.3;transform:scale(0.6)}
        }
      `}</style>
    </div>
  );
}