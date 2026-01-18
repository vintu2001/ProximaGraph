import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { BadgeCheck } from 'lucide-react'
import { getUserProfile } from '../api/client'
import { useRecommendations } from '../hooks/useRecommendations'
import RecommendList from '../components/RecommendList'

export default function UserProfile() {
  const { id } = useParams()

  const { data: user, isLoading } = useQuery({
    queryKey: ['user', id],
    queryFn: () => getUserProfile(id),
    enabled: Boolean(id),
  })

  const { data: recData } = useRecommendations(id)

  if (isLoading) {
    return <div className="p-8 text-slate-400">Loading...</div>
  }
  if (!user) {
    return <div className="p-8 text-slate-400">User not found.</div>
  }

  return (
    <div className="max-w-3xl mx-auto p-8 flex flex-col gap-8">
      <div className="bg-gradient-to-br from-indigo-900 via-slate-800 to-slate-900 rounded-2xl p-8 flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-semibold text-slate-100">{user.name}</h1>
          {user.is_verified && <BadgeCheck size={20} className="text-sky-400" />}
        </div>
        <span className="text-slate-400 text-sm">{user.location}</span>
        <p className="text-slate-300 text-sm leading-relaxed">{user.bio}</p>
        <div className="flex flex-wrap gap-2 pt-2">
          {(user.interests ?? []).map(tag => (
            <span
              key={tag}
              className="text-xs bg-indigo-700 text-indigo-200 px-3 py-1 rounded-full"
            >
              {tag}
            </span>
          ))}
        </div>
        <div className="flex gap-6 pt-2 text-sm text-slate-400">
          <span>{user.follower_count?.toLocaleString()} followers</span>
          <span>Age {user.age}</span>
        </div>
      </div>

      <div>
        <h2 className="text-lg font-medium text-slate-200 mb-4">Recommended Connections</h2>
        <RecommendList recommendations={recData?.recommendations ?? []} />
      </div>
    </div>
  )
}
