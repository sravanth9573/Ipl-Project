import React from "react";
import { TeamLogo } from "@/components/team-logo";
import type { WeatherData } from "@/lib/api";

type MatchCardProps = {
  match: any;
  prediction?: any;
  weather?: WeatherData | null;
  variant?: "default" | "hero";
};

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

const TEAM_SHORT: Record<string, string> = {
  "Chennai Super Kings": "CSK",
  "Mumbai Indians": "MI",
  "Royal Challengers Bengaluru": "RCB",
  "Kolkata Knight Riders": "KKR",
  "Sunrisers Hyderabad": "SRH",
  "Rajasthan Royals": "RR",
  "Punjab Kings": "PBKS",
  "Delhi Capitals": "DC",
  "Gujarat Titans": "GT",
  "Lucknow Super Giants": "LSG",
};

export function MatchCard({ match, prediction: predictionData, weather, variant = "default" }: MatchCardProps) {
  const isHero = variant === "hero";
  const displayWeather = weather ?? match.weather ?? null;
  const isFallbackWeather = displayWeather?.source === "fallback";

  const matchDate = match.date
    ? new Intl.DateTimeFormat("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric",
        hour: match.status === "upcoming" ? "numeric" : undefined,
        minute: match.status === "upcoming" ? "2-digit" : undefined,
      }).format(new Date(match.date))
    : "";

  const homeColor = TEAM_COLORS[match.team1] || "#1f2937";
  const awayColor = TEAM_COLORS[match.team2] || "#374151";
  const team1Short = TEAM_SHORT[match.team1] || match.team1;
  const team2Short = TEAM_SHORT[match.team2] || match.team2;

  const prediction =
    predictionData?.prob_a ?? predictionData?.team1_probability ?? match.prediction ?? 50;
  const winner = match.winner;
  const winnerShort = TEAM_SHORT[winner] || winner;
  const displayPrediction =
    match.status === "completed" && winner
      ? winner === match.team1
        ? 100
        : 0
      : prediction;
  const barFill =
    match.status === "completed" && winner ? 100 : displayPrediction;

  return (
    <div
      className={`rounded-2xl border p-5 shadow-lg space-y-4 ${
        isHero
          ? "bg-black/50 backdrop-blur-md border-white/20"
          : "bg-white border-border"
      }`}
    >
      {/* Teams row with logos */}
      <div className="flex justify-between items-center gap-2">

        {/* Team 1 */}
        <div className="flex items-center gap-2 min-w-0">
          <TeamLogo teamId={match.team1} size={40} className="shrink-0" />
          <div className="min-w-0">
            <h2 className={`text-base font-bold leading-tight ${isHero ? "text-white" : ""}`}>
              {team1Short}
            </h2>
            <p className={`text-sm truncate ${isHero ? "text-white/60" : "text-gray-500"}`}>
              {match.team1Score}
            </p>
          </div>
        </div>

        {/* VS / status */}
        <div className="text-center shrink-0 px-1">
          <p className={`font-bold text-sm ${isHero ? "text-white/50" : "text-gray-500"}`}>VS</p>
          <p className={`text-xs ${isHero ? "text-red-400 font-semibold animate-pulse" : "text-gray-400"}`}>
            {match.status}
          </p>
        </div>

        {/* Team 2 */}
        <div className="flex items-center gap-2 justify-end min-w-0">
          <div className="min-w-0 text-right">
            <h2 className={`text-base font-bold leading-tight ${isHero ? "text-white" : ""}`}>
              {team2Short}
            </h2>
            <p className={`text-sm truncate ${isHero ? "text-white/60" : "text-gray-500"}`}>
              {match.team2Score}
            </p>
          </div>
          <TeamLogo teamId={match.team2} size={40} className="shrink-0" />
        </div>

      </div>

      {matchDate && (
        <div className={`text-sm font-medium ${isHero ? "text-white/60" : "text-gray-600"}`}>
          {matchDate}
        </div>
      )}

      {/* Prediction bar */}
      <div
        className="rounded-xl p-4 text-white"
        style={{
          background: `linear-gradient(90deg, ${homeColor}, ${awayColor})`,
        }}
      >
        <div className="grid grid-cols-[1fr_auto_1fr] items-start gap-3 mb-3 font-semibold">
          <span className="min-w-0 text-left text-sm leading-snug break-words">
            {team1Short}
          </span>
          <span className="max-w-[11rem] text-center text-sm leading-snug break-words">
            {match.status === "completed" && winner
              ? `${winnerShort} 100%`
              : `${displayPrediction}%`}
          </span>
          <span className="min-w-0 text-right text-sm leading-snug break-words">
            {team2Short}
          </span>
        </div>

        <div className="w-full bg-black/20 rounded-full h-3 overflow-hidden">
          <div
            className="bg-white h-3"
            style={{ width: `${barFill}%` }}
          />
        </div>
      </div>

      {/* Weather */}
      {displayWeather && (
        <div className={`flex gap-3 text-sm ${isHero ? "text-white/60" : "text-gray-600"}`}>
          {isFallbackWeather ? (
            <span>Weather unavailable</span>
          ) : (
            <>
              <span>🌡 {displayWeather.temperature}°C</span>
              <span>{displayWeather.condition}</span>
              <span>{displayWeather.description}</span>
              {(displayWeather.windSpeed ?? displayWeather.wind_speed) != null && (
                <span>{Math.round(displayWeather.windSpeed ?? displayWeather.wind_speed)} m/s wind</span>
              )}
            </>
          )}
        </div>
      )}

      {/* Venue */}
      <div className={`text-sm ${isHero ? "text-white/50" : "text-gray-500"}`}>
        📍 {match.venue}
      </div>
    </div>
  );
}
