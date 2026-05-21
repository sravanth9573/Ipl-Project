// Frontend/src/components/WeatherWidget.tsx
import React, { useMemo, useState, useEffect } from 'react';
import { Cloud, CloudRain, Sun, Wind, Droplets, Loader2, AlertTriangle } from 'lucide-react';
import { cn } from '../lib/utils';

// ── inline helpers (avoids dependency on teamColors if that module is missing) ──
function categorizeWeather(temp: number): 'hot' | 'cold' | 'moderate' {
  if (temp >= 35) return 'hot';
  if (temp <= 18) return 'cold';
  return 'moderate';
}
function getWeatherColor(category: string) {
  if (category === 'hot')      return '#ef4444';
  if (category === 'cold')     return '#3b82f6';
  return '#22c55e';
}

// ── venues shown as quick-select tabs ──────────────────────────────────────────
const VENUE_TABS = [
  { label: 'Wankhede',      venue: 'Wankhede Stadium' },
  { label: 'Chinnaswamy',   venue: 'M. Chinnaswamy Stadium' },
  { label: 'Eden Gardens',  venue: 'Eden Gardens' },
  { label: 'MA Chidambaram',venue: 'MA Chidambaram Stadium' },
  { label: 'Arun Jaitley',  venue: 'Arun Jaitley Stadium' },
  { label: 'Rajiv Gandhi',  venue: 'Rajiv Gandhi International Stadium' },
];

const ALL_VENUES = [
  'Wankhede Stadium',
  'MA Chidambaram Stadium',
  'M. Chinnaswamy Stadium',
  'Eden Gardens',
  'Arun Jaitley Stadium',
  'Rajiv Gandhi International Stadium',
  'Sawai Mansingh Stadium',
  'PCA Stadium, Mullanpur',
  'Narendra Modi Stadium',
  'Ekana Cricket Stadium',
];

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';

interface WeatherData {
  status: string;
  temperature: number;
  humidity: number;
  weather: string;
  description: string;
  wind_speed: number;
  pressure: number;
  visibility: number;
}

// ── WeatherIcon ────────────────────────────────────────────────────────────────
const WeatherIcon: React.FC<{ condition?: string; category?: string }> = ({ condition, category }) => {
  const iconClass = 'w-8 h-8';
  const colorMap: Record<string, string> = { hot: 'text-red-500', cold: 'text-blue-500', moderate: 'text-green-500' };
  const color = category ? (colorMap[category] ?? '') : '';

  if (!condition) return <Sun className={cn(iconClass, 'text-yellow-500')} />;
  const c = condition.toLowerCase();
  if (c.includes('rain') || c.includes('drizzle')) return <CloudRain className={cn(iconClass, 'text-blue-600')} />;
  if (c.includes('cloud') || c.includes('overcast')) return <Cloud className={cn(iconClass, color || 'text-gray-500')} />;
  if (c.includes('sunny') || c.includes('clear'))   return <Sun className={cn(iconClass, color || 'text-yellow-500')} />;
  return <Cloud className={cn(iconClass, 'text-gray-400')} />;
};

// ── Main self-fetching widget ──────────────────────────────────────────────────
const WeatherWidget: React.FC = () => {
  const [selectedVenue, setSelectedVenue] = useState(ALL_VENUES[0]);
  const [weather, setWeather]             = useState<WeatherData | null>(null);
  const [loading, setLoading]             = useState(false);
  const [error, setError]                 = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    const fetchWeather = async () => {
      setLoading(true);
      setError(null);
      setWeather(null);
      try {
        const res = await fetch(`${API_BASE}/weather/${encodeURIComponent(selectedVenue)}`);
        const data = await res.json();
        if (cancelled) return;
        if (data.status === 'success') {
          setWeather(data);
        } else {
          setError(data.message ?? 'Weather unavailable');
        }
      } catch (e: any) {
        if (!cancelled) setError('Could not reach weather API');
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    fetchWeather();
    return () => { cancelled = true; };
  }, [selectedVenue]);

  const category     = useMemo(() => weather ? categorizeWeather(weather.temperature) : 'moderate', [weather]);
  const weatherColor = useMemo(() => getWeatherColor(category), [category]);

  return (
    <section className="mb-10">
      <div className="mb-3 flex items-center gap-2">
        <span className="text-xl">🌤️</span>
        <h2 className="text-lg font-bold tracking-tight">Stadium Weather</h2>
      </div>

      {/* Venue dropdown + tab strip */}
      <div className="mb-4 flex flex-wrap items-center gap-2">
        {/* Dropdown for all venues */}
        <select
          value={selectedVenue}
          onChange={(e) => setSelectedVenue(e.target.value)}
          className="rounded-md border border-border bg-card px-3 py-1.5 text-sm text-foreground shadow-sm focus:outline-none focus:ring-2 focus:ring-primary"
        >
          {ALL_VENUES.map((v) => (
            <option key={v} value={v}>{v}</option>
          ))}
        </select>
      </div>

      {/* Quick-select tabs */}
      <div className="mb-4 flex flex-wrap gap-2">
        {VENUE_TABS.map(({ label, venue }) => (
          <button
            key={venue}
            onClick={() => setSelectedVenue(venue)}
            className={cn(
              'rounded-full border px-3 py-1 text-xs font-medium transition-colors',
              selectedVenue === venue
                ? 'border-primary bg-primary text-primary-foreground'
                : 'border-border bg-card text-muted-foreground hover:border-primary/50'
            )}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Weather card */}
      <div
        className="rounded-lg border border-border bg-card p-5"
        style={{ borderLeftWidth: '4px', borderLeftColor: weatherColor }}
      >
        {loading && (
          <div className="flex items-center gap-2 text-muted-foreground">
            <Loader2 className="animate-spin w-5 h-5" />
            <span className="text-sm">Fetching weather…</span>
          </div>
        )}

        {!loading && error && (
          <div className="flex items-center gap-2 text-amber-500">
            <AlertTriangle className="w-5 h-5" />
            <span className="text-sm">{error}</span>
          </div>
        )}

        {!loading && weather && (
          <div className="space-y-4">
            {/* Venue + label */}
            <div>
              <h3 className="font-semibold text-foreground">{selectedVenue}</h3>
              <p className="text-xs text-muted-foreground">Current Conditions</p>
            </div>

            {/* Temp + icon */}
            <div className="flex items-center gap-4">
              <WeatherIcon condition={weather.weather} category={category} />
              <div>
                <p className="text-3xl font-bold" style={{ color: weatherColor }}>
                  {Math.round(weather.temperature)}°C
                </p>
                <p className="text-sm text-muted-foreground capitalize">{weather.description}</p>
              </div>
            </div>

            {/* Stats grid */}
            <div className="grid grid-cols-2 gap-3 pt-3 border-t border-border sm:grid-cols-4">
              <div>
                <div className="flex items-center gap-1 mb-1">
                  <Droplets size={14} className="text-blue-500" />
                  <span className="text-xs text-muted-foreground">Humidity</span>
                </div>
                <p className="text-sm font-semibold">{weather.humidity}%</p>
              </div>
              <div>
                <div className="flex items-center gap-1 mb-1">
                  <Wind size={14} className="text-cyan-500" />
                  <span className="text-xs text-muted-foreground">Wind</span>
                </div>
                <p className="text-sm font-semibold">{weather.wind_speed.toFixed(1)} m/s</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground mb-1">Pressure</p>
                <p className="text-sm font-semibold">{weather.pressure} hPa</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground mb-1">Visibility</p>
                <p className="text-sm font-semibold">{weather.visibility.toFixed(1)} km</p>
              </div>
            </div>

            {/* Category badge */}
            <div className="flex pt-2 border-t border-border">
              <span
                className="px-3 py-1 rounded-full text-xs font-medium text-white capitalize"
                style={{ backgroundColor: weatherColor }}
              >
                {category === 'hot' && '🔥 '}
                {category === 'cold' && '❄️ '}
                {category === 'moderate' && '⛅ '}
                {category} conditions
              </span>
            </div>
          </div>
        )}
      </div>
    </section>
  );
};

export default WeatherWidget;
