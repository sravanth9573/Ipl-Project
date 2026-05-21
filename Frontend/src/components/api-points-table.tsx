import { usePointsTable } from '@/services/api';
import { Loader2, AlertCircle, Trophy, TrendingUp } from 'lucide-react';
import { TeamLogo } from '@/components/team-logo';

interface ApiPointsTableComponentProps {
  season?: number;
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

const TEAM_IDS: Record<string, string> = {
  "Chennai Super Kings": "Chennai Super Kings",
  "Mumbai Indians": "Mumbai Indians",
  "Royal Challengers Bengaluru": "Royal Challengers Bengaluru",
  "Kolkata Knight Riders": "Kolkata Knight Riders",
  "Sunrisers Hyderabad": "Sunrisers Hyderabad",
  "Rajasthan Royals": "Rajasthan Royals",
  "Punjab Kings": "Punjab Kings",
  "Delhi Capitals": "Delhi Capitals",
  "Gujarat Titans": "Gujarat Titans",
  "Lucknow Super Giants": "Lucknow Super Giants",
};

function getRankStyle(rank: number): {
  bg: string; border: string; badge: string | null; badgeColor: string;
} {
  if (rank === 1) return { bg: "bg-yellow-500/10", border: "border-l-4 border-l-yellow-400", badge: "🥇", badgeColor: "text-yellow-400" };
  if (rank === 2) return { bg: "bg-slate-400/10", border: "border-l-4 border-l-slate-400", badge: "🥈", badgeColor: "text-slate-400" };
  if (rank === 3) return { bg: "bg-orange-500/10", border: "border-l-4 border-l-orange-400", badge: "🥉", badgeColor: "text-orange-400" };
  if (rank === 4) return { bg: "bg-emerald-500/5", border: "border-l-4 border-l-emerald-500", badge: "✦", badgeColor: "text-emerald-500" };
  return { bg: "", border: "border-l-4 border-l-transparent", badge: null, badgeColor: "" };
}

function WinBar({ won, lost, total }: { won: number; lost: number; total: number }) {
  if (!total) return null;
  const winPct = (won / total) * 100;
  return (
    <div className="w-16 h-1.5 rounded-full bg-border overflow-hidden">
      <div
        className="h-full rounded-full bg-emerald-500 transition-all"
        style={{ width: `${winPct}%` }}
      />
    </div>
  );
}

export function ApiPointsTableComponent({ season = 2026 }: ApiPointsTableComponentProps) {
  const { data, isLoading, error } = usePointsTable(season);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-6 w-6 animate-spin text-primary" />
        <span className="ml-2 text-muted-foreground">Loading points table…</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-destructive bg-destructive/10 p-4">
        <div className="flex items-center gap-2">
          <AlertCircle className="h-5 w-5 text-destructive" />
          <p className="text-sm text-destructive">Error loading points table: {(error as Error).message}</p>
        </div>
      </div>
    );
  }

  const standings = data?.standings ?? [];

  return (
    <div className="space-y-3">

      {/* Legend */}
      <div className="flex flex-wrap items-center gap-4 px-1 text-xs text-muted-foreground">
        <div className="flex items-center gap-1.5">
          <span className="inline-block w-3 h-3 rounded-sm bg-yellow-400/30 border border-yellow-400" />
          <span>1st place</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block w-3 h-3 rounded-sm bg-slate-400/30 border border-slate-400" />
          <span>2nd place</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block w-3 h-3 rounded-sm bg-orange-400/30 border border-orange-400" />
          <span>3rd place</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="inline-block w-3 h-3 rounded-sm bg-emerald-500/20 border border-emerald-500" />
          <span>Playoff zone</span>
        </div>
      </div>

      {/* Table */}
      <div className="rounded-xl border border-border overflow-hidden shadow-sm">

        {/* Header */}
        <div className="grid grid-cols-[2rem_1fr_2.5rem_2.5rem_2.5rem_2.5rem_4rem_4rem_5rem] gap-2 items-center
                        px-4 py-3 bg-muted/60 border-b border-border text-xs font-semibold text-muted-foreground uppercase tracking-wider">
          <span>#</span>
          <span>Team</span>
          <span className="text-center">P</span>
          <span className="text-center">W</span>
          <span className="text-center">L</span>
          <span className="text-center">NR</span>
          <span className="text-center">NRR</span>
          <span className="text-center">Pts</span>
          <span className="text-center">Form</span>
        </div>

        {/* Rows */}
        {standings.map((team, idx) => {
          const rank = idx + 1;
          const { bg, border, badge, badgeColor } = getRankStyle(rank);
          const teamColor = TEAM_COLORS[team.teamName] || "#6366f1";
          const nrr = Number(team.nrr ?? 0);
          const isPlayoff = rank <= 4;

          return (
            <div
              key={team.teamId}
              className={`
                grid grid-cols-[2rem_1fr_2.5rem_2.5rem_2.5rem_2.5rem_4rem_4rem_5rem] gap-2 items-center
                px-4 py-3 border-b border-border last:border-0
                hover:bg-accent/40 transition-colors
                ${bg} ${border}
              `}
            >
              {/* Rank */}
              <div className="flex items-center justify-center">
                {badge ? (
                  <span className={`text-base leading-none ${badgeColor}`}>{badge}</span>
                ) : (
                  <span className="text-sm font-semibold text-muted-foreground">{rank}</span>
                )}
              </div>

              {/* Team */}
              <div className="flex items-center gap-3 min-w-0">
                <div
                  className="p-1 rounded-lg shrink-0"
                  style={{ background: `${teamColor}22`, border: `1px solid ${teamColor}44` }}
                >
                  <TeamLogo teamId={TEAM_IDS[team.teamName] || team.teamName} size={28} />
                </div>
                <div className="min-w-0">
                  <div className="font-semibold text-sm leading-tight truncate">{team.teamName}</div>
                  {isPlayoff && (
                    <div className="text-[10px] text-emerald-500 font-medium flex items-center gap-1 mt-0.5">
                      <TrendingUp className="h-2.5 w-2.5" />
                      Playoff zone
                    </div>
                  )}
                </div>
              </div>

              {/* P */}
              <div className="text-center text-sm text-muted-foreground">{team.played}</div>

              {/* W */}
              <div className="text-center text-sm font-semibold text-emerald-500">{team.won}</div>

              {/* L */}
              <div className="text-center text-sm font-semibold text-red-500">{team.lost}</div>

              {/* NR */}
              <div className="text-center text-sm text-muted-foreground">{team.abandoned ?? 0}</div>

              {/* NRR */}
              <div className={`text-center text-sm font-semibold ${nrr >= 0 ? "text-emerald-500" : "text-red-500"}`}>
                {nrr >= 0 ? "+" : ""}{nrr.toFixed(3)}
              </div>

              {/* Points */}
              <div className="text-center">
                <span
                  className="inline-flex items-center justify-center w-8 h-8 rounded-full text-sm font-bold text-white"
                  style={{ background: teamColor }}
                >
                  {team.points}
                </span>
              </div>

              {/* Win bar */}
              <div className="flex justify-center">
                <WinBar won={team.won} lost={team.lost} total={team.played} />
              </div>

            </div>
          );
        })}
      </div>

      {/* Separator line after top 4 note */}
      <p className="text-xs text-center text-muted-foreground pt-1">
        Top 4 teams qualify for playoffs · NRR = Net Run Rate
      </p>
    </div>
  );
}
