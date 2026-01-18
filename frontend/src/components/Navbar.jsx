import { Link } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="h-14 bg-slate-800 border-b border-slate-700 flex items-center px-6 gap-8">
      <span className="text-indigo-400 font-semibold text-lg tracking-tight">ProximaGraph</span>
      <Link to="/" className="text-slate-300 hover:text-slate-100 text-sm transition-colors">
        Dashboard
      </Link>
      <Link to="/explore" className="text-slate-300 hover:text-slate-100 text-sm transition-colors">
        Explore
      </Link>
    </nav>
  )
}
