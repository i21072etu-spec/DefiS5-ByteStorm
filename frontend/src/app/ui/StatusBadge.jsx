import { statusOf } from './status.js'

export default function StatusBadge({ status, size, label }) {
  const s = statusOf(status)
  return (
    <span className={`badge tone-text-${s.tone}${size === 'lg' ? ' badge-lg' : ''}`}>
      <span aria-hidden="true">{s.symbol}</span>
      {label ? `${label} · ${s.word}` : s.word}
    </span>
  )
}
