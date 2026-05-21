// Frontend/src/components/PredictionWidget.tsx
// Dedicated prediction widget for live and upcoming matches with team colors

import React, { useMemo } from 'react';
import { Loader2, RefreshCw } from 'lucide-react';
import { getTeamColor } from '../lib/teamColors';
import { cn } from '../lib/utils';

interface Prediction {
  winner: string;
  confidence: number;
  probability_team1: number;
  probability_team2: number;
  key_factors?: string[];
}

interface PredictionWidgetProps {
  matchId: string;
  team1: string;
  team2: string;
  team1Logo?: string;
  team2Logo?: string;
  matchDate?: string;
  venue?: string;
  isPredicted?: boolean;
  prediction?: Prediction;
  isLoading?: boolean;
  onRefresh?: () => void;
  className?: string;
}

export const PredictionWidget: React.FC<PredictionWidgetProps> = ({
  matchId,
  team1,
  team2,
  prediction,
  isLoading = false,
  onRefresh,
  className = '',
}) => {
  const team1Color = useMemo(() => getTeamColor(team1), [team1]);
  const team2Color = useMemo(() => getTeamColor(team2), [team2]);

  if (isLoading) {
    return (
      <div
        className={cn(
          'rounded-lg border border-border p-4 my-4 bg-card',
          className
        )}
      >
        <div className="flex items-center justify-center gap-2">
          <Loader2 className="animate-spin" size={20} />
          <span className="text-sm text-muted-foreground">Loading prediction...</span>
        </div>
      </div>
    );
  }

  if (!prediction) {
    return (
      <div
        className={cn(
          'rounded-lg border border-border p-4 my-4 bg-card text-center',
          className
        )}
      >
        <p className="text-sm text-muted-foreground">
          Prediction not available
        </p>
      </div>
    );
  }

  return (
    <div
      className={cn(
        'rounded-lg border border-border p-4 my-4 bg-card space-y-4',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-foreground">Match Prediction</h3>
        {onRefresh && (
          <button
            onClick={onRefresh}
            className="p-1 hover:bg-accent rounded-md transition-colors"
            title="Refresh prediction"
          >
            <RefreshCw size={16} className="text-muted-foreground" />
          </button>
        )}
      </div>

      {/* Prediction Bars */}
      <div className="space-y-3">
        {/* Team 1 */}
        <div className="space-y-1">
          <div className="flex items-center justify-between text-sm">
            <span
              className="font-medium truncate"
              style={{ color: team1Color.primary }}
            >
              {team1}
            </span>
            <span className="font-bold text-foreground">
              {prediction.probability_team1}%
            </span>
          </div>
          <div className="h-3 bg-muted rounded-full overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-300 ease-out"
              style={{
                width: `${prediction.probability_team1}%`,
                backgroundColor: team1Color.primary,
              }}
            />
          </div>
        </div>

        {/* Team 2 */}
        <div className="space-y-1">
          <div className="flex items-center justify-between text-sm">
            <span
              className="font-medium truncate"
              style={{ color: team2Color.primary }}
            >
              {team2}
            </span>
            <span className="font-bold text-foreground">
              {prediction.probability_team2}%
            </span>
          </div>
          <div className="h-3 bg-muted rounded-full overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-300 ease-out"
              style={{
                width: `${prediction.probability_team2}%`,
                backgroundColor: team2Color.primary,
              }}
            />
          </div>
        </div>
      </div>

      {/* Confidence */}
      <div className="pt-2 border-t border-border">
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Confidence</span>
          <span className="font-semibold text-foreground">
            {prediction.confidence}%
          </span>
        </div>
        <div className="h-2 bg-muted rounded-full mt-1 overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-300"
            style={{
              width: `${prediction.confidence}%`,
              backgroundColor: prediction.confidence >= 70 ? '#10b981' : '#f59e0b',
            }}
          />
        </div>
      </div>

      {/* Key Factors */}
      {prediction.key_factors && prediction.key_factors.length > 0 && (
        <div className="pt-2 border-t border-border">
          <p className="text-xs font-medium text-muted-foreground mb-2">
            Key Factors
          </p>
          <ul className="space-y-1">
            {prediction.key_factors.slice(0, 3).map((factor, idx) => (
              <li key={idx} className="text-xs text-foreground flex gap-2">
                <span className="text-muted-foreground">•</span>
                <span>{factor}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Winner Badge */}
      <div className="flex items-center justify-center pt-2 border-t border-border">
        <div
          className="px-4 py-2 rounded-full font-medium text-sm transition-all"
          style={{
            backgroundColor: `${prediction.winner === team1 ? team1Color.primary : team2Color.primary}20`,
            color: prediction.winner === team1 ? team1Color.primary : team2Color.primary,
          }}
        >
          {prediction.winner === team1 ? `${team1} favored` : `${team2} favored`}
        </div>
      </div>
    </div>
  );
};

export default PredictionWidget;
