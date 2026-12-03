// Owner: Person B (docs/roles/ROLE-backend.md, task 8).
// /cockpit: reading gauges, forecast, active alerts with "Acquitter", next waypoint,
// sensor simulation form. /cockpit/alertes: alert log. /cockpit/itineraire: map + list.
// Refresh every 5 s; "via terminal" badges for changes made with curl.
import { useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'

const STATUS_COLOR = { ok: 'var(--ok)', info: 'var(--sand)', warning: 'var(--warn)', danger: 'var(--danger)' }
const LEVEL_LABEL = { info: 'Info', warning: 'Attention', danger: 'Danger' }
const GAUGE = {
  temperature: [0, 60],
  humidite: [0, 100],
  vent: [0, 100],
  frequence_cardiaque: [40, 200],
  hydratation: [0, 100],
  batterie_robot: [0, 100],
}
const KINDS = [
  ['temperature', 'Température (°C)'],
  ['humidite', 'Hygrométrie (%)'],
  ['vent', 'Vent (km/h)'],
  ['frequence_cardiaque', 'Fréquence cardiaque (bpm)'],
  ['hydratation', 'Hydratation (%)'],
  ['batterie_robot', 'Batterie robot (%)'],
]

const s = {
  tabs: { display: 'flex', gap: '0.5rem', margin: '0.5rem 0 1.5rem', flexWrap: 'wrap' },
  tab: { padding: '0.4rem 0.9rem', borderRadius: 6, background: 'var(--panel)', color: 'var(--sand)', textDecoration: 'none' },
  tabActive: { background: 'var(--orange)', color: '#14110f', fontWeight: 'bold' },
  grid: { display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))', gap: '0.75rem', marginBottom: '1.5rem' },
  card: { background: 'var(--panel)', borderRadius: 8, padding: '0.9rem 1rem' },
  panel: { background: 'var(--panel)', borderRadius: 8, padding: '1rem 1.25rem', marginBottom: '1.25rem' },
  value: { fontSize: '1.8rem', fontWeight: 800 },
  barOuter: { height: 8, background: '#3a312a', borderRadius: 4, overflow: 'hidden', margin: '0.5rem 0 0.3rem' },
  muted: { color: 'var(--sand)', opacity: 0.7, fontSize: '0.85rem' },
  badge: { background: 'var(--warn)', color: '#14110f', borderRadius: 4, padding: '0 0.4rem', fontSize: '0.75rem', fontWeight: 'bold', whiteSpace: 'nowrap' },
  alert: (level) => ({ borderLeft: `4px solid ${STATUS_COLOR[level]}`, padding: '0.5rem 0.75rem', margin: '0.5rem 0', background: '#191512', borderRadius: 4 }),
  button: { background: 'var(--orange)', color: '#14110f', border: 0, borderRadius: 6, padding: '0.35rem 0.8rem', fontWeight: 'bold', cursor: 'pointer' },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { textAlign: 'left', padding: '0.4rem', color: 'var(--sand)', borderBottom: '1px solid #3a312a' },
  td: { padding: '0.4rem', borderBottom: '1px solid #2d2620' },
  code: { fontFamily: 'monospace', color: 'var(--orange)', wordBreak: 'break-all' },
  input: { background: '#14110f', color: 'var(--text)', border: '1px solid #3a312a', borderRadius: 4, padding: '0.35rem 0.5rem' },
}

const time = (iso) => (iso ? iso.slice(11, 16) : '')
const day = (iso) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : '')
const num = (v) => (Number.isInteger(v) ? v : Number(v).toFixed(1))

function ViaTerminal({ source }) {
  return source === 'terminal' ? <span style={s.badge} title="Modifié depuis curl">via terminal</span> : null
}

function TerminalHint({ command }) {
  return <p style={s.muted}>Dans votre terminal : <code style={s.code}>{command}</code></p>
}

function Gauge({ reading }) {
  const [lo, hi] = GAUGE[reading.kind] || [0, 100]
  const pct = Math.max(0, Math.min(100, ((reading.value - lo) / (hi - lo)) * 100))
  const color = STATUS_COLOR[reading.status]
  return (
    <div style={{ ...s.card, outline: reading.status === 'ok' ? 'none' : `1px solid ${color}` }}>
      <div style={s.muted}>{reading.label}</div>
      <div style={{ ...s.value, color }}>{num(reading.value)} <small style={{ fontSize: '1rem' }}>{reading.unit}</small></div>
      <div style={s.barOuter}><div style={{ width: `${pct}%`, height: '100%', background: color, transition: 'width 0.4s' }} /></div>
      <div style={{ ...s.muted, display: 'flex', justifyContent: 'space-between' }}>
        <span style={{ color }}>{reading.status === 'ok' ? 'OK' : LEVEL_LABEL[reading.status]}</span>
        <span>{time(reading.recorded_at)}</span>
      </div>
    </div>
  )
}

function AlertItem({ alert, onAck }) {
  return (
    <div style={s.alert(alert.level)}>
      <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center', flexWrap: 'wrap' }}>
        <strong style={{ color: STATUS_COLOR[alert.level] }}>{LEVEL_LABEL[alert.level]}</strong>
        <span style={s.muted}>n°{alert.id} · {day(alert.created_at)} {time(alert.created_at)} · {alert.kind}</span>
        <ViaTerminal source={alert.source} />
        <span style={{ flex: 1 }} />
        {alert.acknowledged ? (
          <span style={{ color: 'var(--ok)' }}>
            ✔ acquittée à {time(alert.acknowledged_at)} <ViaTerminal source={alert.ack_source} />
          </span>
        ) : (
          onAck && <button type="button" style={s.button} onClick={() => onAck(alert)}>Acquitter</button>
        )}
      </div>
      <div style={{ marginTop: '0.3rem' }}>{alert.message}</div>
    </div>
  )
}

function useAck(reload) {
  const [error, setError] = useState(null)
  async function ack(alert) {
    setError(null)
    try {
      await apiPost(`/api/cockpit/alertes/${alert.id}/`, {})
      reload()
    } catch (e) {
      setError(e.message)
    }
  }
  return [ack, error]
}

function SensorForm({ onDone }) {
  const [kind, setKind] = useState('temperature')
  const [value, setValue] = useState('52')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  async function submit(e) {
    e.preventDefault()
    setError(null)
    try {
      const res = await apiPost('/api/cockpit/capteurs/', { kind, value })
      setResult(res)
      onDone()
    } catch (err) {
      setError(err.message)
      setResult(null)
    }
  }

  return (
    <div style={s.panel}>
      <h2 style={{ marginTop: 0 }}>Simuler un capteur</h2>
      <form onSubmit={submit} style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', alignItems: 'center' }}>
        <select style={s.input} value={kind} onChange={(e) => setKind(e.target.value)} aria-label="Capteur">
          {KINDS.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
        </select>
        <input style={{ ...s.input, width: 90 }} value={value} onChange={(e) => setValue(e.target.value)} aria-label="Valeur" inputMode="decimal" />
        <button type="submit" style={s.button}>Envoyer</button>
      </form>
      {error && <p className="error">{error}</p>}
      {result && (
        <p>
          Mesure enregistrée : {result.reading.label} {num(result.reading.value)} {result.reading.unit}{' '}
          <strong style={{ color: STATUS_COLOR[result.reading.status] }}>
            ({result.reading.status === 'ok' ? 'OK' : LEVEL_LABEL[result.reading.status]})
          </strong>
          {result.new_alerts.length > 0 && <strong style={{ color: 'var(--danger)' }}> · {result.new_alerts.length} nouvelle(s) alerte(s)</strong>}
        </p>
      )}
      <TerminalHint command={`curl -d "temperature=52" ${window.location.origin}/cockpit/capteurs`} />
    </div>
  )
}

function Dashboard() {
  const { data, error, reload } = usePolling('/api/cockpit/', 5000)
  const [ack, ackError] = useAck(reload)
  if (error) return <p className="error">{error}</p>
  if (!data) return <p style={s.muted}>Chargement…</p>
  return (
    <>
      <p style={s.muted}>Dernier relevé à {time(data.updated_at)} · mise à jour automatique toutes les 5 s</p>
      <div style={s.grid}>{data.readings.map((r) => <Gauge key={r.kind} reading={r} />)}</div>

      <div style={s.panel}>
        <h2 style={{ marginTop: 0 }}>Alertes actives ({data.alerts_active.length})</h2>
        {data.alerts_active.length === 0 && <p style={{ color: 'var(--ok)' }}>Aucune alerte active.</p>}
        {data.alerts_active.map((a) => <AlertItem key={a.id} alert={a} onAck={ack} />)}
        {ackError && <p className="error">{ackError}</p>}
        {data.alerts_active[0] && (
          <TerminalHint command={`curl -d "ack=1" ${window.location.origin}/cockpit/alertes/${data.alerts_active[0].id}`} />
        )}
      </div>

      <div style={s.panel}>
        <h2 style={{ marginTop: 0 }}>Météo</h2>
        <table style={s.table}>
          <thead><tr>{['Jour', 'Min', 'Max', 'Vent', 'Humidité', 'Prévision'].map((h) => <th key={h} style={s.th}>{h}</th>)}</tr></thead>
          <tbody>
            {data.forecast.map((f) => (
              <tr key={f.day}>
                <td style={s.td}>{day(f.day)}</td>
                <td style={s.td}>{num(f.t_min)}°</td>
                <td style={{ ...s.td, color: f.t_max >= 50 ? 'var(--danger)' : f.t_max >= 45 ? 'var(--warn)' : 'inherit' }}>{num(f.t_max)}°</td>
                <td style={{ ...s.td, color: f.wind_kmh >= 50 ? 'var(--danger)' : 'inherit' }}>{num(f.wind_kmh)} km/h</td>
                <td style={s.td}>{f.humidity_pct} %</td>
                <td style={s.td}>{f.summary}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div style={s.panel}>
        <h2 style={{ marginTop: 0 }}>Itinéraire</h2>
        <p>{data.waypoints_reached}/{data.waypoints_total} étapes atteintes</p>
        {data.next_waypoint
          ? <p>Prochaine étape : <strong>{data.next_waypoint.name}</strong> <span style={s.muted}>({data.next_waypoint.lat}, {data.next_waypoint.lon})</span></p>
          : <p style={{ color: 'var(--ok)' }}>Toutes les étapes sont atteintes.</p>}
      </div>

      <SensorForm onDone={reload} />
    </>
  )
}

function Alerts() {
  const { data, error, reload } = usePolling('/api/cockpit/alertes/', 5000)
  const [ack, ackError] = useAck(reload)
  if (error) return <p className="error">{error}</p>
  if (!data) return <p style={s.muted}>Chargement…</p>
  const active = data.filter((a) => !a.acknowledged).length
  return (
    <div style={s.panel}>
      <h2 style={{ marginTop: 0 }}>Journal des alertes <span style={s.muted}>{active} active(s) / {data.length}</span></h2>
      {data.length === 0 && <p style={s.muted}>Aucune alerte enregistrée.</p>}
      {data.map((a) => <AlertItem key={a.id} alert={a} onAck={ack} />)}
      {ackError && <p className="error">{ackError}</p>}
    </div>
  )
}

function MapSvg({ waypoints }) {
  if (!waypoints.length) return null
  const W = 640
  const H = 300
  const pad = 40
  const lats = waypoints.map((w) => w.lat)
  const lons = waypoints.map((w) => w.lon)
  const cos = Math.cos((lats.reduce((a, b) => a + b, 0) / lats.length) * (Math.PI / 180))
  const xs = lons.map((l) => l * cos)
  const spanX = Math.max(...xs) - Math.min(...xs) || 1
  const spanY = Math.max(...lats) - Math.min(...lats) || 1
  const k = Math.min((W - 2 * pad) / spanX, (H - 2 * pad) / spanY)
  const offX = (W - spanX * k) / 2
  const offY = (H - spanY * k) / 2
  const pts = waypoints.map((w, i) => ({
    ...w,
    x: offX + (xs[i] - Math.min(...xs)) * k,
    y: offY + (Math.max(...lats) - w.lat) * k,
  }))
  const next = pts.find((p) => !p.reached)
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', background: '#2a2018', borderRadius: 8 }} role="img" aria-label="Carte de l'itinéraire">
      {pts.slice(1).map((p, i) => (
        <line key={p.order} x1={pts[i].x} y1={pts[i].y} x2={p.x} y2={p.y}
          stroke={p.reached ? 'var(--ok)' : '#8a7a66'} strokeWidth="3" strokeDasharray={p.reached ? '' : '6 6'} />
      ))}
      {pts.map((p, i) => (
        <g key={p.order}>
          {i === 0
            ? <polygon points={`${p.x},${p.y - 11} ${p.x - 10},${p.y + 7} ${p.x + 10},${p.y + 7}`} fill="#c678dd" />
            : <circle cx={p.x} cy={p.y} r="8" fill={p.reached ? 'var(--ok)' : '#14110f'}
                stroke={p === next ? 'var(--danger)' : 'var(--sand)'} strokeWidth="3" />}
          <text x={p.x + 13} y={p.y + 5} fill="var(--text)" fontSize="13">{p.order}. {p.name}</text>
        </g>
      ))}
      <text x={W - 24} y={28} fill="var(--sand)" fontSize="16" fontWeight="bold">N ↑</text>
    </svg>
  )
}

function Itinerary() {
  const { data, error } = usePolling('/api/cockpit/itineraire/', 5000)
  if (error) return <p className="error">{error}</p>
  if (!data) return <p style={s.muted}>Chargement…</p>
  return (
    <div style={s.panel}>
      <h2 style={{ marginTop: 0 }}>Itinéraire · désert du Namib</h2>
      <MapSvg waypoints={data} />
      <table style={{ ...s.table, marginTop: '1rem' }}>
        <thead><tr>{['Étape', 'Nom', 'Latitude', 'Longitude', 'État'].map((h) => <th key={h} style={s.th}>{h}</th>)}</tr></thead>
        <tbody>
          {data.map((w) => (
            <tr key={w.order}>
              <td style={s.td}>{w.order}</td>
              <td style={s.td}>{w.name}</td>
              <td style={s.td}>{w.lat}</td>
              <td style={s.td}>{w.lon}</td>
              <td style={{ ...s.td, color: w.reached ? 'var(--ok)' : 'var(--warn)' }}>{w.reached ? 'atteinte' : 'à venir'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <TerminalHint command={`curl -sL ${window.location.origin}/cockpit/itineraire`} />
    </div>
  )
}

const TABS = [
  ['/cockpit', 'Tableau de bord'],
  ['/cockpit/alertes', 'Alertes'],
  ['/cockpit/itineraire', 'Itinéraire'],
]

export default function Cockpit() {
  const { pathname } = useLocation()
  const path = pathname.replace(/\/+$/, '')
  return (
    <section>
      <h1>Cockpit numérique</h1>
      <nav style={s.tabs}>
        {TABS.map(([to, label]) => (
          <NavLink key={to} to={to} end style={({ isActive }) => ({ ...s.tab, ...(isActive ? s.tabActive : {}) })}>
            {label}
          </NavLink>
        ))}
      </nav>
      {path === '/cockpit/alertes' ? <Alerts /> : path === '/cockpit/itineraire' ? <Itinerary /> : <Dashboard />}
    </section>
  )
}
