import { useQuery } from '@tanstack/react-query'
import { getGraph } from '../api/client'

export function useGraph(userId, depth = 1) {
  return useQuery({
    queryKey: ['graph', userId, depth],
    queryFn: () => getGraph(userId, depth),
    enabled: Boolean(userId),
  })
}
