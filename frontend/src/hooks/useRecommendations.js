import { useQuery } from '@tanstack/react-query'
import { getRecommendations } from '../api/client'

export function useRecommendations(userId, topN = 10) {
  return useQuery({
    queryKey: ['recommendations', userId, topN],
    queryFn: () => getRecommendations(userId, topN),
    enabled: Boolean(userId),
  })
}
