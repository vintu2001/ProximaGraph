import { useState, lazy, Suspense } from 'react'
import { useQuery } from '@tanstack/react-query'
import SearchBar from '../components/SearchBar'
import ProfileCard from '../components/ProfileCard'
import Sidebar from '../components/Sidebar'
import { useSearch } from '../hooks/useSearch'
import { getGraph } from '../api/client'

const NetworkGraph = lazy(() => import('../components/NetworkGraph'))

export default function Dashboard() {
  const { query, setQuery, results, isLoading } = useSearch()
  const [selectedUserId, setSelectedUserId] = useState(null)
  const [activeInterests, setActiveInterests] = useState([])
  const [verifiedOnly, setVerifiedOnly] = useState(false)

  const { data: graphData } = useQuery({
    queryKey: ['graph', selectedUserId],
    queryFn: () => getGraph(selectedUserId, 1),
    enabled: Boolean(selectedUserId),
  })

  const filtered = results.filter(u => {
    if (verifiedOnly && !u.is_verified) return false
    if (activeInterests.length > 0) {
      const hasInterest = activeInterests.some(i => (u.interests ?? []).includes(i))
      if (!hasInterest) return false
    }
    return true
  })

  const toggleInterest = (tag) => {
    setActiveInterests(prev =>
      prev.includes(tag) ? prev.filter(t => t !== tag) : [...prev, tag]
    )
  }

  return (
    <div className="flex h-[calc(100vh-56px)]">
      <div className="border-r border-slate-700">
        <Sidebar
          activeInterests={activeInterests}
          onToggleInterest={toggleInterest}
          verifiedOnly={verifiedOnly}
          onToggleVerified={setVerifiedOnly}
        />
      </div>

      <main className="flex-1 flex flex-col overflow-hidden">
        <div className="p-4 border-b border-slate-700">
          <SearchBar value={query} onChange={setQuery} isLoading={isLoading} />
        </div>
        <div className="flex-1 overflow-y-auto p-4 grid grid-cols-3 gap-4 auto-rows-min">
          {filtered.map(user => (
            <div key={user.user_id} onClick={() => setSelectedUserId(user.user_id)}>
              <ProfileCard user={user} showScore />
            </div>
          ))}
          {filtered.length === 0 && query.length > 1 && !isLoading && (
            <p className="col-span-3 text-center text-slate-500 text-sm mt-8">
              No results found.
            </p>
          )}
        </div>
      </main>

      <aside className="w-80 border-l border-slate-700">
        {selectedUserId && graphData ? (
          <Suspense fallback={<div className="h-full flex items-center justify-center text-slate-500 text-sm">Loading graph...</div>}>
            <NetworkGraph
              graphData={graphData}
              onNodeClick={node => setSelectedUserId(node.id)}
            />
          </Suspense>
        ) : (
          <div className="h-full flex items-center justify-center text-sm text-slate-500 p-4 text-center">
            Select a user to view their network
          </div>
        )}
      </aside>
    </div>
  )
}
