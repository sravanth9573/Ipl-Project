// Frontend/src/hooks/useWeather.ts
// Custom hook for fetching weather data for venues

import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '../services/api';

export interface WeatherData {
  status: string;
  temperature: number;
  humidity: number;
  weather: string;
  description: string;
  wind_speed: number;
  feels_like: number;
  pressure: number;
  visibility: number;
  condition_category: 'hot' | 'cold' | 'moderate';
  coordinates: {
    lat: number;
    lon: number;
  };
}

/**
 * Fetch weather data for a specific venue
 * Caches for 15 minutes, refetches every 30 minutes
 */
export function useWeather(venue: string, enabled = true) {
  return useQuery({
    queryKey: ['weather', venue],
    queryFn: async () => {
      if (!venue) {
        throw new Error('Venue is required');
      }
      return api.getWeather(venue);
    },
    staleTime: 10 * 60 * 1000, // 10 minutes
    refetchInterval: 30 * 60 * 1000, // Refetch every 30 minutes
    refetchOnWindowFocus: false,
    enabled: enabled && !!venue,
  });
}

/**
 * Fetch weather for multiple venues in parallel
 */
export function useWeatherBatch(venues: string[]) {
  return useQuery({
    queryKey: ['weather-batch', ...venues],
    queryFn: async () => {
      const results = await Promise.all(
        venues.map((v) => api.getWeather(v).catch(() => null))
      );
      return venues.reduce(
        (acc, venue, idx) => {
          if (results[idx]) {
            acc[venue] = results[idx];
          }
          return acc;
        },
        {} as Record<string, WeatherData>
      );
    },
    staleTime: 15 * 60 * 1000,
    refetchInterval: 30 * 60 * 1000,
    enabled: venues.length > 0,
  });
}

/**
 * Invalidate weather cache for a venue
 */
export function useInvalidateWeather(venue: string) {
  const queryClient = useQueryClient();

  return () => {
    queryClient.invalidateQueries({
      queryKey: ['weather', venue],
    });
  };
}
