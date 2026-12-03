import { useEffect, useState } from 'react'

function ago(seconds) {
  if (seconds < 60) return `${seconds} s`
  const m = Math.floor(seconds / 60)
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h`
}

// "à jour · 3 s": seconds since the last successful refresh.
export default function Freshness({ updatedAt, error }) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [])
  if (!updatedAt) return null
  const s = Math.max(0, Math.round((now - updatedAt) / 1000))
  if (error) {
    return <span className="freshness stale" role="status"><span aria-hidden="true">▲</span> Hors ligne · {ago(s)}</span>
  }
  return (
    <span className="freshness" title="Mise à jour automatique toutes les 5 s">
      <span className="dot" aria-hidden="true" /> à jour · {ago(s)}
    </span>
  )
}
