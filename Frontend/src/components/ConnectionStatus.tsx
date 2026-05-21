// Frontend/src/components/ConnectionStatus.tsx
// API connection status indicator showing health of all services

import React, { useMemo } from 'react';
import { CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { cn } from '../lib/utils';

interface ApiStatus {
  sportsmonk?: 'connected' | 'disconnected' | 'connecting';
  weather?: 'connected' | 'disconnected' | 'connecting';
  predictions?: 'connected' | 'disconnected' | 'connecting';
  timestamp?: string;
}

interface ConnectionStatusProps {
  status?: ApiStatus;
  isLoading?: boolean;
  className?: string;
  showLabels?: boolean;
}

const StatusBadge: React.FC<{
  name: string;
  status?: string;
}> = ({ name, status }) => {
  const isConnected = status === 'connected';
  const isConnecting = status === 'connecting';

  return (
    <div
      className={cn(
        'flex items-center gap-1 px-2 py-1 rounded text-xs font-medium transition-colors',
        isConnected && 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
        isConnecting &&
          'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
        !isConnected &&
          !isConnecting &&
          'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
      )}
    >
      {isConnecting ? (
        <Loader2 size={12} className="animate-spin" />
      ) : isConnected ? (
        <CheckCircle size={12} className="flex-shrink-0" />
      ) : (
        <AlertCircle size={12} className="flex-shrink-0" />
      )}
      <span className="truncate">{name}</span>
    </div>
  );
};

export const ConnectionStatus: React.FC<ConnectionStatusProps> = ({
  status,
  isLoading = false,
  className = '',
  showLabels = true,
}) => {
  const allConnected = useMemo(() => {
    if (!status) return false;
    return (
      status.sportsmonk === 'connected' &&
      status.weather === 'connected' &&
      status.predictions === 'connected'
    );
  }, [status]);

  if (isLoading || !status) {
    return (
      <div
        className={cn(
          'fixed bottom-4 right-4 flex items-center gap-2 px-3 py-2 rounded-lg bg-card border border-border',
          className
        )}
      >
        <Loader2 className="animate-spin w-4 h-4 text-muted-foreground" />
        <span className="text-xs text-muted-foreground">Checking status...</span>
      </div>
    );
  }

  return (
    <div
      className={cn(
        'fixed bottom-4 right-4 rounded-lg bg-card border border-border shadow-sm',
        className
      )}
    >
      <div className="flex items-center gap-2 p-3">
        {/* Overall status indicator */}
        <div
          className={cn(
            'w-2 h-2 rounded-full transition-colors',
            allConnected ? 'bg-green-500' : 'bg-red-500'
          )}
        />

        {/* Status badges */}
        <div className="flex flex-col gap-1 md:flex-row md:gap-2">
          {status.sportsmonk && (
            <StatusBadge name="SportsMonk" status={status.sportsmonk} />
          )}
          {status.weather && (
            <StatusBadge name="Weather" status={status.weather} />
          )}
          {status.predictions && (
            <StatusBadge name="Predictions" status={status.predictions} />
          )}
        </div>

        {/* Timestamp */}
        {status.timestamp && showLabels && (
          <div className="hidden lg:block ml-2 pl-2 border-l border-border">
            <p className="text-xs text-muted-foreground">
              {new Date(status.timestamp).toLocaleTimeString()}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default ConnectionStatus;
