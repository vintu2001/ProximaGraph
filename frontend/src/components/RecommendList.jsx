import ProfileCard from './ProfileCard'

export default function RecommendList({ recommendations = [] }) {
  if (recommendations.length === 0) {
    return <p className="text-sm text-slate-500">No recommendations available.</p>
  }

  return (
    <div className="flex flex-col gap-3">
      {recommendations.map(rec => (
        <ProfileCard
          key={rec.user_id}
          user={{ ...rec, score: rec.similarity_score }}
          showScore
        />
      ))}
    </div>
  )
}
