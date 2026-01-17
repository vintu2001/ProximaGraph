import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { searchUsers } from '../api/client'

export function useSearch() {
  const [query, setQuery] = useState('')
  const [debouncedQuery, setDebouncedQuery] = useState('')

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(query), 300)
    return () => clearTimeout(timer)
  }, [query])

  const { data, isLoading, error } = useQuery({
    queryKey: ['search', debouncedQuery],
    queryFn: () => searchUsers(debouncedQuery),
    enabled: debouncedQuery.length > 1,
  })

  return {
    query,
    setQuery,
    results: data?.results ?? [],
    total: data?.total ?? 0,
    isLoading,
    error,
  }
}
