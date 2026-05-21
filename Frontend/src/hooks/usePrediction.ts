// Frontend/src/hooks/usePrediction.ts
// Custom hook for fetching match predictions with caching

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../services/api';

export interface PredictionParams {
  team_a: string;
  team_b: string;
  venue: string;
  format?: string;
}

/**
 * Fetch prediction for a specific match
 * Auto-refetches every 30 seconds if match is live
 */
export function usePrediction(
  matchId: string,
  params?: PredictionParams,
  enabled = true
) {
  return useQuery({
    queryKey: ['prediction', matchId],
    queryFn: async () => {
      if (!params) {
        throw new Error('Match parameters required for prediction');
      }
      return api.predictMatch(params);
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchInterval: 30 * 1000, // Refetch every 30 seconds
    refetchOnWindowFocus: false,
    enabled: enabled && !!matchId && !!params,
  });
}

/**
 * Mutation for manually triggering prediction refresh
 */
export function usePredictionMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (params: PredictionParams) => api.predictMatch(params),
    onSuccess: (data, params) => {
      queryClient.setQueryData(['prediction', params.team_a + params.team_b], data);
    },
  });
}

/**
 * Invalidate prediction cache for a match
 */
export function useInvalidatePrediction(matchId: string) {
  const queryClient = useQueryClient();

  return () => {
    queryClient.invalidateQueries({
      queryKey: ['prediction', matchId],
    });
  };
}
