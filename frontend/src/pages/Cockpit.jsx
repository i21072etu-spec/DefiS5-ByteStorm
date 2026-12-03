// /cockpit: readings as lines, alerts, route, sensor form.
// Refresh every 5 s. "via terminal" marks changes made with curl.
import { useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'

const LEVEL_LABEL = { info: 'Info', warning: 'Attention', danger: 'Danger' }
const KINDS = [
  ['temperature', 'Température (°C)'],
  ['humidite', 'Hygrométrie (%)'],
  ['vent', 'Vent (km/h)'],
  ['frequence_cardiaque', 'Fréquence cardiaque (bpm)'],
  ['hydratation', 'Hydratation (%)'],
  ['batterie_robot', 'Batterie robot (%)'],
]

const time = (iso) => (iso ? iso.slice(11, 16) : '')
const day = (iso) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : '')
const num = (v) => (Number.isInteger(v) ? v : Number(v).toFixed(1))
const word = (status) => (status === 'ok' ? 'OK' : (LEVEL_LABEL[status] || status))

function ViaTerminal({ source }) {
  return source === 'terminal' ? <span className="badge-terminal">via terminal</span> : null
}

function ReadingLine({ reading }) {
  return (
    <li>
      <span>{reading.label}</span>
      <b className={reading.status === 'danger' ? 'hot' : undefined}>{num(reading.value)} {reading.unit}</b>
      <span className={reading.status === 'danger' ? 'hot' : 'muted'}>{word(reading.status)}</span>
      <span className="muted">{time(reading.recorded_at)}</span>
    </li>
  )
}

function AlertItem({ alert, onAck }) {
  return (
    <li>
      <span>
        <strong className={alert.level === 'danger' ? 'hot' : undefined}>{LEVEL_LABEL[alert.level]}</strong>
        {' '}n°{alert.id} · {day(alert.created_at)} {time(alert.created_at)} · {alert.kind}{' '}
        <ViaTerminal source={alert.source} />
        <span style={{ display: 'block' }}>{alert.message}</span>
      </span>
      {alert.acknowledged ? (
        <span className="muted">acquittée {time(alert.acknowledged_at)} <ViaTerminal source={alert.ack_source} /></span>
      ) : (
        onAck && <button type="button" className="big-button" onClick={() => onAck(alert)}>Acquitter</button>
      )}
    </li>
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
    <form onSubmit={submit}>
      <h2>Simuler un capteur</h2>
      <p style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', alignItems: 'center' }}>
        <select className="field" value={kind} onChange={(e) => setKind(e.target.value)} aria-label="Capteur">
          {KINDS.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
        </select>
        <input className="field" style={{ width: 90 }} value={value} onChange={(e) => setValue(e.target.value)} aria-label="Valeur" inputMode="decimal" />
        <button type="submit" className="big-button">Envoyer</button>
      </p>
      {error && <p className="error">{error}</p>}
      {result && (
        <p>
          Mesure enregistrée : {result.reading.label} {num(result.reading.value)} {result.reading.unit} ({word(result.reading.status)})
          {result.new_alerts.length > 0 && <strong className="hot"> · {result.new_alerts.length} nouvelle(s) alerte(s)</strong>}
        </p>
      )}
      <Command command={`curl -d "temperature=52" ${window.location.origin}/cockpit/capteurs`} />
    </form>
  )
}

function Dashboard() {
  const { data, error, reload } = usePolling('/api/cockpit/', 5000)
  const [ack, ackError] = useAck(reload)
  if (error) return <p className="error">{error}</p>
  if (!data) return <p className="muted">Chargement…</p>
  const temp = data.readings.find((r) => r.kind === 'temperature')
  const title = temp
    ? `${temp.unit === '°C' ? Number(temp.value).toFixed(1) : num(temp.value)} ${temp.unit}`
    : 'Cockpit'
  const first = data.alerts_active[0]
  return (
    <>
      <h1 className={temp?.status === 'danger' ? 'figure hot' : 'figure'}>{title}</h1>
      <p className="kicker">Dernier relevé à {time(data.updated_at)}</p>
      <ul className="log">{data.readings.map((r) => <ReadingLine key={r.kind} reading={r} />)}</ul>

      <h2>Alertes actives ({data.alerts_active.length})</h2>
      {data.alerts_active.length === 0 && <p>Aucune alerte active.</p>}
      <ul className="log">{data.alerts_active.map((a) => <AlertItem key={a.id} alert={a} onAck={ack} />)}</ul>
      {ackError && <p className="error">{ackError}</p>}
      {first && <Command command={`curl -d "ack=1" ${window.location.origin}/cockpit/alertes/${first.id}`} />}

      <h2>Météo</h2>
      <ul className="log">
        {data.forecast.map((f) => (
          <li key={f.day}>
            <span>{day(f.day)} · {f.summary}</span>
            <span className={f.t_max >= 50 ? 'hot' : undefined}>{num(f.t_min)}° / {num(f.t_max)}°</span>
            <span className="muted">{num(f.wind_kmh)} km/h · {f.humidity_pct} %</span>
          </li>
        ))}
      </ul>

      <h2>Itinéraire</h2>
      <p>{data.waypoints_reached}/{data.waypoints_total} étapes atteintes</p>
      {data.next_waypoint
        ? <p>Prochaine étape : <strong>{data.next_waypoint.name}</strong> <span className="muted">({data.next_waypoint.lat}, {data.next_waypoint.lon})</span></p>
        : <p>Toutes les étapes sont atteintes.</p>}

      <SensorForm onDone={reload} />
    </>
  )
}

function Alerts() {
  const { data, error, reload } = usePolling('/api/cockpit/alertes/', 5000)
  const [ack, ackError] = useAck(reload)
  if (error) return <p className="error">{error}</p>
  if (!data) return <p className="muted">Chargement…</p>
  const active = data.filter((a) => !a.acknowledged).length
  return (
    <>
      <h1>Journal des alertes</h1>
      <p className="kicker">{active} active(s) / {data.length}</p>
      {data.length === 0 && <p className="muted">Aucune alerte enregistrée.</p>}
      <ul className="log">{data.map((a) => <AlertItem key={a.id} alert={a} onAck={ack} />)}</ul>
      {ackError && <p className="error">{ackError}</p>}
    </>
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
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', background: 'transparent' }} role="img" aria-label="Carte de l'itinéraire">
      {pts.slice(1).map((p, i) => (
        <line key={p.order} x1={pts[i].x} y1={pts[i].y} x2={p.x} y2={p.y}
          stroke={p.reached ? 'var(--text)' : 'var(--sand)'} strokeWidth="2" strokeDasharray={p.reached ? '' : '6 6'} />
      ))}
      {pts.map((p, i) => (
        <g key={p.order}>
          {i === 0
            ? <polygon points={`${p.x},${p.y - 11} ${p.x - 10},${p.y + 7} ${p.x + 10},${p.y + 7}`} fill="var(--text)" />
            : <circle cx={p.x} cy={p.y} r="7" fill={p.reached ? 'var(--text)' : 'transparent'}
                stroke={p === next ? 'var(--danger)' : 'var(--sand)'} strokeWidth="2" />}
          <text x={p.x + 12} y={p.y + 4} fill="var(--text)" fontSize="13">{p.order}. {p.name}</text>
        </g>
      ))}
      <text x={W - 28} y={24} fill="var(--sand)" fontSize="14">N</text>
    </svg>
  )
}

function Itinerary() {
  const { data, error } = usePolling('/api/cockpit/itineraire/', 5000)
  if (error) return <p className="error">{error}</p>
  if (!data) return <p className="muted">Chargement…</p>
  return (
    <>
      <h1>Itinéraire</h1>
      <p className="kicker">Désert du Namib</p>
      <MapSvg waypoints={data} />
      <ul className="log">
        {data.map((w) => (
          <li key={w.order}>
            <span>{w.order}. {w.name} <span className="muted">{w.lat}, {w.lon}</span></span>
            <span className={w.reached ? 'muted' : 'hot'}>{w.reached ? 'atteinte' : 'à venir'}</span>
          </li>
        ))}
      </ul>
      <Command command={`curl -sL ${window.location.origin}/cockpit/itineraire`} />
    </>
  )
}

const TABS = [
  ['/cockpit', 'Relevé'],
  ['/cockpit/alertes', 'Alertes'],
  ['/cockpit/itineraire', 'Itinéraire'],
]

export default function Cockpit() {
  const { pathname } = useLocation()
  const path = pathname.replace(/\/+$/, '')
  return (
    <section>
      <nav className="subnav">
        {TABS.map(([to, label]) => (
          <NavLink key={to} to={to} end>{label}</NavLink>
        ))}
      </nav>
      {path === '/cockpit/alertes' ? <Alerts /> : path === '/cockpit/itineraire' ? <Itinerary /> : <Dashboard />}
    </section>
  )
}
