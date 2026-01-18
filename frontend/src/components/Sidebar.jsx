const INTERESTS = [
  'technology', 'music', 'sports', 'art', 'gaming',
  'travel', 'food', 'science', 'finance', 'fashion',
]

export default function Sidebar({ activeInterests, onToggleInterest, verifiedOnly, onToggleVerified }) {
  return (
    <aside className="w-52 shrink-0 flex flex-col gap-5 p-4">
      <div>
        <p className="text-xs uppercase text-slate-500 mb-2 tracking-widest">Interests</p>
        <div className="flex flex-wrap gap-2">
          {INTERESTS.map(tag => (
            <button
              key={tag}
              onClick={() => onToggleInterest(tag)}
              className={`text-xs px-2 py-1 rounded-full border transition-colors ${
                activeInterests.includes(tag)
                  ? 'bg-indigo-500 border-indigo-500 text-white'
                  : 'border-slate-600 text-slate-400 hover:border-indigo-500'
              }`}
            >
              {tag}
            </button>
          ))}
        </div>
      </div>
      <div>
        <label className="flex items-center gap-2 cursor-pointer text-sm text-slate-400">
          <input
            type="checkbox"
            checked={verifiedOnly}
            onChange={e => onToggleVerified(e.target.checked)}
            className="rounded border-slate-600 bg-slate-800 text-indigo-500"
          />
          Verified only
        </label>
      </div>
    </aside>
  )
}
