// /cockpit: alerts first, sensor gauges, forecast, next waypoint, sensor simulation.
// /cockpit/alertes: alert history. /cockpit/itineraire: SVG map.
// Refresh every 5 s. "via terminal" marks changes made with curl.
import { useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'
import PageHeader from '../app/ui/PageHeader.jsx'
import AlertCard from '../app/ui/AlertCard.jsx'
import Gauge from '../app/ui/Gauge.jsx'
import StatusBadge from '../app/ui/StatusBadge.jsx'
import LiveGate from '../app/ui/LiveGate.jsx'
import { SENSOR_ORDER } from '../app/ui/status.js'
import { ddmm, haversineKm, hhmm, num, origin, plural, weekday } from '../app/ui/format.js'

const KINDS = [
  ['temperature', 'Température (°C)'],
  ['humidite', 'Hygrométrie (%)'],
  ['vent', 'Vent (km/h)'],
  ['frequence_cardiaque', 'Fréquence cardiaque (bpm)'],
  ['hydratation', 'Hydratation (%)'],
  ['batterie_robot', 'Batterie robot (%)'],
]
const LEVEL_RANK = { danger: 0, warning: 1, info: 2 }
const byDanger = (a, b) => (LEVEL_RANK[a.level] ?? 3) - (LEVEL_RANK[b.level] ?? 3) || b.id - a.id

function useAck(reload) {
  const [busy, setBusy] = useState(null)
  const [error, setError] = useState(null)
  async function ack(alert) {
    setBusy(alert.id)
    setError(null)
    try {
      await apiPost(`/api/cockpit/alertes/${alert.id}/`, {})
      reload()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(null)
    }
  }
  return { ack, busy, error }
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
    <details className="card fold">
      <summary>Simuler un capteur</summary>
      <form onSubmit={submit} className="stack">
        <div className="grid-2">
          <label className="field-label">
            Capteur
            <select className="field" value={kind} onChange={(e) => setKind(e.target.value)}>
              {KINDS.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
            </select>
          </label>
          <label className="field-label">
            Valeur
            <input className="field num" value={value} onChange={(e) => setValue(e.target.value)} inputMode="decimal" />
          </label>
        </div>
        <button type="submit" className="btn btn-primary btn-block">Envoyer la mesure</button>
        {error && <p className="tone-text-danger" role="alert">▲ {error}</p>}
        {result && (
          <p role="status" className="row">
            <span>{result.reading.label} {num(result.reading.value)} {result.reading.unit}</span>
            <StatusBadge status={result.reading.status} />
            {result.new_alerts.length > 0 && (
              <strong className="tone-text-danger">{plural(result.new_alerts.length, 'nouvelle alerte', 'nouvelles alertes')}</strong>
            )}
          </p>
        )}
      </form>
    </details>
  )
}

function NextWaypoint({ data, route }) {
  const next = data.next_waypoint
  if (!next) {
    return (
      <section className="card">
        <h2 className="card-title">Itinéraire</h2>
        <p><span aria-hidden="true">✔</span> Toutes les étapes sont atteintes ({data.waypoints_total}).</p>
      </section>
    )
  }
  const reached = (route || []).filter((w) => w.reached && w.order < next.order)
  const from = reached[reached.length - 1]
  const km = from ? haversineKm(from, next) : null
  return (
    <section className="card">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <h2 className="card-title">Prochaine étape</h2>
        <span className="small muted num">{data.waypoints_reached}/{data.waypoints_total} atteintes</span>
      </div>
      <p style={{ fontSize: 'var(--fs-20)', fontWeight: 800 }}>
        <span aria-hidden="true">○ </span>{next.order}. {next.name}
      </p>
      <p className="row">
        <span className="gauge-value">{km == null ? '--' : km.toFixed(1)}<small>km</small></span>
        {from && <span className="small muted">depuis {from.name}</span>}
      </p>
      <NavLink to="/cockpit/itineraire" className="link-row">Voir la carte <span aria-hidden="true">›</span></NavLink>
    </section>
  )
}

function Forecast({ days }) {
  return (
    <section className="section" aria-labelledby="meteo">
      <h2 id="meteo" className="section-title">Météo 3 jours</h2>
      <div className="grid-3">
        {days.map((f) => {
          const hot = f.t_max >= 50 ? 'danger' : f.t_max >= 45 ? 'warning' : 'ok'
          return (
            <div key={f.day} className="card" style={{ padding: 'var(--sp-3)', gap: 'var(--sp-1)' }}>
              <span className="small muted">{weekday(f.day)} {ddmm(f.day)}</span>
              <span className="num" style={{ fontSize: 'var(--fs-20)', fontWeight: 800 }}>{num(f.t_max)}°</span>
              <span className="small muted num">min {num(f.t_min)}°</span>
              <StatusBadge status={hot} />
              <span className="small muted num">{num(f.wind_kmh)} km/h</span>
              <span className="small">{f.summary}</span>
            </div>
          )
        })}
      </div>
    </section>
  )
}

function Dashboard() {
  const poll = usePolling('/api/cockpit/', 5000)
  const route = usePolling('/api/cockpit/itineraire/', 5000)
  const { ack, busy, error: ackError } = useAck(poll.reload)
  const d = poll.data
  const temp = d?.readings.find((r) => r.kind === 'temperature')
  const n = d?.alerts_active.length ?? 0
  return (
    <>
      <PageHeader
        kicker="Cockpit"
        title={temp ? `${num(temp.value)} °C` : 'Relevé'}
        summary={d ? `${n ? plural(n, 'alerte active', 'alertes actives') : 'Aucune alerte active'} · relevé à ${hhmm(d.updated_at)}` : 'Capteurs, alertes et météo'}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <Tabs className="fatigue-hide" />
      <LiveGate poll={poll} heights={[150, 180, 180]}>
        {(data) => {
          const readings = [...data.readings].sort((a, b) => SENSOR_ORDER.indexOf(a.kind) - SENSOR_ORDER.indexOf(b.kind))
          const alerts = [...data.alerts_active].sort(byDanger)
          return (
            <div className="cockpit-cols">
              <div>
                <section className="section" aria-labelledby="alertes">
                  <h2 id="alertes" className="section-title">
                    Alertes actives <span className="muted num">{alerts.length}</span>
                  </h2>
                  {alerts.length === 0 && (
                    <p className="card"><span><span className="tone-text-ok" aria-hidden="true">● </span>Aucune alerte active.</span></p>
                  )}
                  {alerts.map((a) => <AlertCard key={a.id} alert={a} onAck={ack} busy={busy === a.id} />)}
                  {ackError && <p className="tone-text-danger" role="alert">▲ {ackError}</p>}
                </section>
                <div className="fatigue-hide"><NextWaypoint data={data} route={route.data} /></div>
              </div>
              <div>
                <section className="section" aria-labelledby="capteurs">
                  <h2 id="capteurs" className="section-title">Capteurs</h2>
                  <div className="grid-2 gauges">
                    {readings.map((r) => <Gauge key={r.kind} reading={r} />)}
                  </div>
                </section>
                <div className="fatigue-hide cockpit-extra">
                  <Forecast days={data.forecast} />
                  <SensorForm onDone={poll.reload} />
                </div>
              </div>
            </div>
          )
        }}
      </LiveGate>
      <Command command={`curl -sL ${origin()}/cockpit`} className="fatigue-hide" />
    </>
  )
}

function Alerts() {
  const poll = usePolling('/api/cockpit/alertes/', 5000)
  const { ack, busy, error: ackError } = useAck(poll.reload)
  const d = poll.data
  const active = d ? d.filter((a) => !a.acknowledged).length : 0
  return (
    <>
      <PageHeader
        kicker="Cockpit"
        title="Journal des alertes"
        summary={d ? `${active} active${active > 1 ? 's' : ''} sur ${d.length}` : 'Toutes les alertes, la plus récente en premier'}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <Tabs />
      <LiveGate poll={poll} heights={[140, 140, 140]}>
        {(data) => {
          const open = data.filter((a) => !a.acknowledged).sort(byDanger)
          const done = data.filter((a) => a.acknowledged)
          return (
            <div className="stack alerts-log">
              {data.length === 0 && <p className="card">Aucune alerte enregistrée.</p>}
              {open.map((a) => <AlertCard key={a.id} alert={a} onAck={ack} busy={busy === a.id} />)}
              {ackError && <p className="tone-text-danger" role="alert">▲ {ackError}</p>}
              {done.length > 0 && <h2 className="section-title">Acquittées <span className="muted num">{done.length}</span></h2>}
              {done.map((a) => <AlertCard key={a.id} alert={a} />)}
            </div>
          )
        }}
      </LiveGate>
      <Command command={`curl -d "ack=1" ${origin()}/cockpit/alertes/${d?.find((a) => !a.acknowledged)?.id ?? d?.[0]?.id ?? 1}`} />
    </>
  )
}

function MapSvg({ waypoints }) {
  if (!waypoints.length) return null
  const W = 360
  const H = 240
  const pad = 36
  const lats = waypoints.map((w) => w.lat)
  const cos = Math.cos((lats.reduce((a, b) => a + b, 0) / lats.length) * (Math.PI / 180))
  const xs = waypoints.map((w) => w.lon * cos)
  const minX = Math.min(...xs)
  const maxLat = Math.max(...lats)
  const spanX = Math.max(...xs) - minX || 1
  const spanY = maxLat - Math.min(...lats) || 1
  const k = Math.min((W - 2 * pad) / spanX, (H - 2 * pad) / spanY)
  const offX = (W - spanX * k) / 2
  const offY = (H - spanY * k) / 2
  const pts = waypoints.map((w, i) => ({ ...w, x: offX + (xs[i] - minX) * k, y: offY + (maxLat - w.lat) * k }))
  const next = pts.find((p) => !p.reached)
  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Carte : ${pts.filter((p) => p.reached).length} étapes atteintes sur ${pts.length}`}>
      {pts.slice(1).map((p, i) => (
        <line key={p.order} x1={pts[i].x} y1={pts[i].y} x2={p.x} y2={p.y}
          stroke={p.reached ? 'var(--text)' : 'var(--muted)'} strokeWidth="3" strokeLinecap="round"
          strokeDasharray={p.reached ? undefined : '2 8'} />
      ))}
      {pts.map((p, i) => (
        <g key={p.order}>
          {i === 0 ? (
            <polygon points={`${p.x},${p.y - 12} ${p.x - 11},${p.y + 8} ${p.x + 11},${p.y + 8}`} fill="var(--accent)" />
          ) : p.reached ? (
            <circle cx={p.x} cy={p.y} r="8" fill="var(--text)" />
          ) : (
            <circle cx={p.x} cy={p.y} r="8" fill="var(--surface)" stroke={p === next ? 'var(--accent)' : 'var(--muted)'} strokeWidth="3" />
          )}
          <text x={p.x} y={p.y + 28} textAnchor="middle" fill="var(--text)" fontSize="15" fontWeight="700"
            fontFamily="var(--font-mono)">{p.order}</text>
        </g>
      ))}
      <g aria-hidden="true">
        <path d="M18 34 L24 14 L30 34 L24 29 Z" fill="var(--muted)" />
        <text x="24" y="50" textAnchor="middle" fill="var(--muted)" fontSize="13" fontWeight="700">N</text>
      </g>
    </svg>
  )
}

function Itinerary() {
  const poll = usePolling('/api/cockpit/itineraire/', 5000)
  const d = poll.data
  const reached = d ? d.filter((w) => w.reached).length : 0
  return (
    <>
      <PageHeader
        kicker="Cockpit"
        title="Itinéraire"
        summary={d ? `${reached}/${d.length} étapes atteintes · désert du Namib` : 'Étapes de la traversée'}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <Tabs />
      <LiveGate poll={poll} heights={[240, 200]}>
        {(data) => {
          const next = data.find((w) => !w.reached)
          return (
            <div className="itin-cols">
              <section className="card map" aria-label="Carte">
                <MapSvg waypoints={data} />
                <ul className="legend">
                  <li><span aria-hidden="true" style={{ color: 'var(--accent)' }}>▲</span> Camp</li>
                  <li><span aria-hidden="true">●</span> Atteinte</li>
                  <li><span aria-hidden="true">○</span> À venir</li>
                  <li><span aria-hidden="true">━</span> Parcouru</li>
                  <li><span aria-hidden="true">┅</span> Restant</li>
                </ul>
              </section>
              <ol className="list">
                {data.map((w, i) => {
                  const prev = data[i - 1]
                  return (
                    <li key={w.order} className="card" style={{ flexDirection: 'row', alignItems: 'center', gap: 'var(--sp-3)' }}>
                      <span className="num" style={{ fontSize: 'var(--fs-20)', fontWeight: 800 }} aria-hidden="true">
                        {i === 0 ? '▲' : w.reached ? '●' : '○'}
                      </span>
                      <span style={{ flex: 1, minWidth: 0 }}>
                        <strong>{w.order}. {w.name}</strong><br />
                        <span className="small muted num">
                          {prev ? `${haversineKm(prev, w).toFixed(1)} km depuis l'étape ${prev.order}` : 'Départ'}
                        </span>
                      </span>
                      <span className={`small ${w === next ? 'tone-text-warn' : 'muted'}`} style={{ fontWeight: 700 }}>
                        {w.reached ? '✔ atteinte' : w === next ? 'prochaine' : 'à venir'}
                      </span>
                    </li>
                  )
                })}
              </ol>
            </div>
          )
        }}
      </LiveGate>
      <Command command={`curl -sL ${origin()}/cockpit/itineraire`} />
    </>
  )
}

const TABS = [
  ['/cockpit', 'Relevé'],
  ['/cockpit/alertes', 'Alertes'],
  ['/cockpit/itineraire', 'Itinéraire'],
]

function Tabs({ className = '' }) {
  return (
    <nav className={`segmented ${className}`.trim()} aria-label="Sections du cockpit">
      {TABS.map(([to, label]) => <NavLink key={to} to={to} end>{label}</NavLink>)}
    </nav>
  )
}

export default function Cockpit() {
  const { pathname } = useLocation()
  const path = pathname.replace(/\/+$/, '')
  if (path === '/cockpit/alertes') return <Alerts />
  if (path === '/cockpit/itineraire') return <Itinerary />
  return <Dashboard />
}
