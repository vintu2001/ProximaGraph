import { useState, lazy, Suspense } from 'react'
import { useGraph } from '../hooks/useGraph'

const NetworkGraph = lazy(() => import('../components/NetworkGraph'))

export default function Explore() {
  const [userId, setUserId] = useState('')
  const [submittedId, setSubmittedId] = useState('')
  const [depth, setDepth] = useState(1)

  const { data: graphData, isLoading } = useGraph(submittedId, depth)

  const handleSubmit = (e) => {
    e.preventDefault()
    setSubmittedId(userId.trim())
  }

  return (
    <div className="h-[calc(100vh-56px)] flex flex-col">
      <div className="flex items-center gap-4 p-4 border-b border-slate-700">
        <form onSubmit={handleSubmit} className="flex items-center gap-3">
          <input
            type="text"
            value={userId}
            onChange={e => setUserId(e.target.value)}
            placeholder="Enter user ID"
            className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500"
          />
          <label className="flex items-center gap-2 text-sm text-slate-400">
            Depth
            <input
              type="range"
              min={1}
              max={3}
              value={depth}
              onChange={e => setDepth(Number(e.target.value))}
              className="w-24 accent-indigo-500"
            />
            <span className="w-4 text-slate-300">{depth}</span>
          </label>
          <button
            type="submit"
            className="px-4 py-2 text-sm bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg transition-colors"
          >
            Explore
          </button>
        </form>
        {isLoading && <span className="text-sm text-slate-500">Loading graph...</span>}
      </div>

      <div className="flex-1">
        {graphData ? (
          <Suspense fallback={<div className="h-full flex items-center justify-center text-slate-500 text-sm">Loading graph...</div>}>
            <NetworkGraph
              graphData={graphData}
              onNodeClick={node => setSubmittedId(node.id)}
            />
          </Suspense>
        ) : (
          <div className="h-full flex items-center justify-center text-slate-500 text-sm">
            Enter a user ID to explore their network
          </div>
        )}
      </div>
    </div>
  )
}
