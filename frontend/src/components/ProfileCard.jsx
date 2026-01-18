import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { BadgeCheck } from 'lucide-react'

function ScoreBadge({ score }) {
  const pct = Math.round((score ?? 0) * 100)
  const color =
    pct >= 80 ? 'text-green-400' : pct >= 50 ? 'text-yellow-400' : 'text-slate-400'
  return <span className={`text-xs font-semibold ${color}`}>{pct}%</span>
}

export default function ProfileCard({ user, showScore = false }) {
  const visibleInterests = (user.interests ?? []).slice(0, 3)
  const overflow = (user.interests ?? []).length - 3

  return (
    <motion.div
      whileHover={{ scale: 1.01, borderColor: '#6366F1' }}
      className="bg-slate-800 border border-slate-700 rounded-2xl p-4 flex flex-col gap-3 transition-colors"
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <div className="flex items-center gap-1">
            <span className="font-medium text-slate-100 text-sm">{user.name}</span>
            {user.is_verified && <BadgeCheck size={14} className="text-sky-400" />}
          </div>
          <span className="text-xs text-slate-500">{user.location}</span>
        </div>
        {showScore && <ScoreBadge score={user.score} />}
      </div>

      <p className="text-xs text-slate-400 line-clamp-2">{user.bio}</p>

      <div className="flex flex-wrap gap-1">
        {visibleInterests.map(tag => (
          <span
            key={tag}
            className="text-xs bg-slate-700 text-slate-300 px-2 py-0.5 rounded-full"
          >
            {tag}
          </span>
        ))}
        {overflow > 0 && (
          <span className="text-xs text-slate-500">+{overflow} more</span>
        )}
      </div>

      <div className="flex gap-2 pt-1">
        <Link
          to={`/profile/${user.user_id}`}
          className="flex-1 text-center text-xs py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white transition-colors"
        >
          View Profile
        </Link>
        <button className="flex-1 text-xs py-1.5 rounded-lg border border-slate-600 hover:border-indigo-500 text-slate-300 transition-colors">
          Connect
        </button>
      </div>
    </motion.div>
  )
}
