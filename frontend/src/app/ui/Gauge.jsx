import StatusBadge from './StatusBadge.jsx'
import { SENSORS, statusOf } from './status.js'
import { num } from './format.js'

const pct = (v, s) => Math.min(100, Math.max(0, ((v - s.min) / (s.max - s.min)) * 100))

// One sensor reading: value, unit, status, bar with threshold ticks.
export default function Gauge({ reading }) {
  const s = SENSORS[reading.kind] || { min: 0, max: 100 }
  const tone = statusOf(reading.status).tone
  const value = Number(reading.value)
  const dirLabel = s.dir === 'up' ? 'plus haut = pire' : 'plus bas = pire'
  return (
    <div className="card gauge">
      <div className="gauge-head">
        <span className="gauge-label">{reading.label}</span>
        {s.dir && (
          <span className="gauge-dir" title={dirLabel}>
            <span aria-hidden="true">{s.dir === 'up' ? '▲' : '▼'}</span>
            <span className="visually-hidden">{dirLabel}</span>
          </span>
        )}
      </div>
      <p className="gauge-value">{num(value)}<small>{reading.unit}</small></p>
      <StatusBadge status={reading.status} />
      <div
        className="gauge-bar"
        role="meter"
        aria-label={reading.label}
        aria-valuemin={s.min}
        aria-valuemax={s.max}
        aria-valuenow={value}
        aria-valuetext={`${num(value)} ${reading.unit}, ${statusOf(reading.status).word}`}
      >
        <div className={`gauge-fill tone-${tone}`} style={{ width: `${pct(value, s)}%` }} />
        {s.warn != null && <span className="gauge-tick" style={{ left: `calc(${pct(s.warn, s)}% - 1px)` }} title={`Attention : ${s.warn}`} />}
        {s.danger != null && <span className="gauge-tick danger" style={{ left: `calc(${pct(s.danger, s)}% - 1px)` }} title={`Danger : ${s.danger}`} />}
      </div>
      <div className="gauge-scale" aria-hidden="true">
        <span>{s.min}</span>
        {s.warn != null && <span>{s.dir === 'up' ? '≥' : '≤'}{s.warn}</span>}
        <span>{s.max}</span>
      </div>
    </div>
  )
}
