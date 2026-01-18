import { useEffect, useRef } from 'react'
import { motion } from 'framer-motion'
import { Search, Loader2 } from 'lucide-react'

export default function SearchBar({ value, onChange, isLoading }) {
  const inputRef = useRef(null)

  useEffect(() => {
    const handler = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        inputRef.current?.focus()
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [])

  return (
    <div className="relative w-full">
      <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
        {isLoading
          ? <Loader2 size={16} className="text-slate-400 animate-spin" />
          : <Search size={16} className="text-slate-400" />
        }
      </div>
      <motion.input
        ref={inputRef}
        type="text"
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder="Search users... (Cmd+K)"
        className="w-full bg-slate-800 border border-slate-700 rounded-xl pl-10 pr-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors"
        whileFocus={{ boxShadow: '0 0 0 2px rgba(99,102,241,0.3)' }}
      />
    </div>
  )
}
