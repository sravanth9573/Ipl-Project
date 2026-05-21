// Frontend/src/services/api.js
import { useQuery, useMutation } from '@tanstack/react-query';

export const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request(path) {
  const res = await fetch(`${API_BASE}${path}`);
  const data = await res.json().catch(() => ({}));
  if (!res.ok || data?.status === "error") {
    throw new Error(data?.message || data?.detail || `API request failed: ${res.status}`);
  }
  return data;
}

// ============================================
// RAW API FUNCTIONS
// ============================================
export const api = {
  // Home & General
  getHome: async () => {
    return request(`/`);
  },

  // Teams
  getTeams: async () => {
    return request(`/teams`);
  },

  // Venues / Stadiums
  getVenues: async () => {
    return request(`/venues`);
  },

  // Matches
  getMatches: async (type = "all", limit = 20) => {
    return request(`/matches?type=${encodeURIComponent(type)}&limit=${encodeURIComponent(limit)}`);
  },

  // Upcoming Matches
  getUpcomingMatches: async (limit = 20) => {
    return request(`/matches/upcoming?limit=${encodeURIComponent(limit)}`);
  },

  // Live Matches
  getLiveMatches: async (limit = 10) => {
    return request(`/matches/live?limit=${encodeURIComponent(limit)}`);
  },

  // Completed Matches
  getCompletedMatches: async (limit = 20) => {
    return request(`/matches/completed?limit=${encodeURIComponent(limit)}`);
  },

  // Live Scorecard
  getLiveScorecard: async (matchId) => {
    return request(`/live-scorecard/${encodeURIComponent(matchId)}`);
  },

  // Points Table
  getPointsTable: async (season = 2026) => {
    return request(`/points-table?season=${encodeURIComponent(season)}`);
  },

  // AI Prediction
  predictMatch: async (data) => {
    const res = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok || json?.status === "error") {
      throw new Error(json?.message || json?.detail || `Prediction failed: ${res.status}`);
    }
    return json;
  },

  // Weather
  getWeather: async (venue) => {
    return request(`/weather/${encodeURIComponent(venue)}`);
  },

  // Ball-by-ball live scores
  getLiveScores: async (matchId) => {
    return request(`/live-match/${encodeURIComponent(matchId)}/ball-by-ball`);
  },

  // API Status
  getStatus: async () => {
    return request(`/status`);
  },
};

// ============================================
// REACT QUERY HOOKS FOR COMPONENTS
// ============================================

// Hook for fetching teams
export const useTeams = () => {
  return useQuery({
    queryKey: ['teams'],
    queryFn: () => api.getTeams(),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

// Hook for fetching venues/stadiums
export const useVenues = () => {
  return useQuery({
    queryKey: ['venues'],
    queryFn: () => api.getVenues(),
    staleTime: 5 * 60 * 1000,
  });
};

// Hook for fetching matches
export const useMatches = (type = "all", limit = 20) => {
  return useQuery({
    queryKey: ['matches', type, limit],
    queryFn: () => api.getMatches(type, limit),
    refetchInterval: 20_000, // Refetch every 20 seconds
  });
};

// Hook for fetching upcoming matches
export const useUpcomingMatches = (limit = 20) => {
  return useQuery({
    queryKey: ['upcomingMatches', limit],
    queryFn: () => api.getUpcomingMatches(limit),
    refetchInterval: 30_000, // Refetch every 30 seconds
    staleTime: 20_000,
  });
};

// Hook for fetching live matches - OPTIMIZED: 5 second polling for real-time
export const useLiveMatches = (limit = 10) => {
  return useQuery({
    queryKey: ['liveMatches', limit],
    queryFn: () => api.getLiveMatches(limit),
    refetchInterval: 5_000, // 5 seconds for real-time updates
    staleTime: 2_000, // 2 seconds before considered stale
    refetchOnWindowFocus: true,
  });
};

// New: Live ball-by-ball scores
export const useLiveScores = (matchId) => {
  return useQuery({
    queryKey: ['liveScores', matchId],
    queryFn: () => api.getLiveScores(matchId),
    refetchInterval: 5_000, // 5 second updates during live match
    staleTime: 2_000,
    enabled: !!matchId,
  });
};

// Optimized: Points table - longer intervals since it rarely changes
export const usePointsTable = (season = 2026) => {
  return useQuery({
    queryKey: ['pointsTable', season],
    queryFn: () => api.getPointsTable(season),
    staleTime: 20_000,
    refetchInterval: 30_000,
    refetchOnWindowFocus: true,
  });
};

// New: Weather data with long TTL
export const useWeather = (venue) => {
  return useQuery({
    queryKey: ['weather', venue],
    queryFn: () => api.getWeather(venue),
    staleTime: 30 * 60 * 1000, // 30 minutes
    refetchInterval: 60 * 60 * 1000, // 1 hour
    enabled: !!venue,
  });
};

// New: API Status
export const useApiStatus = () => {
  return useQuery({
    queryKey: ['apiStatus'],
    queryFn: () => api.getStatus(),
    refetchInterval: 30_000, // Check every 30 seconds
    staleTime: 10_000,
  });
};

// Hook for predicting match
export const usePredictMatch = () => {
  return useMutation({
    mutationFn: (data) => api.predictMatch(data),
  });
};
