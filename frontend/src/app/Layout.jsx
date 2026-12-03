// Owner: Person C (docs/roles/ROLE-front-flair.md, task 2): nav + status strip + theme.
import { NavLink, Outlet } from 'react-router-dom'
import { usePolling } from './usePolling.js'

const LINKS = [
  ['/', 'Accueil'],
  ['/cockpit', 'Cockpit'],
  ['/missions', 'Missions'],
  ['/sortie', 'Sortie'],
  ['/vigilance', 'Vigilance'],
  ['/qg', 'QG'],
]

const LEVEL = {
  ok: ['ok', 'OK'],
  warning: ['warn', 'Attention'],
  fatigue: ['warn', 'Fatigue'],
  danger: ['danger', 'Danger'],
  inconnu: ['muted', 'Inconnu'],
}

function Pill({ to, status, children }) {
  const [tone] = LEVEL[status] || LEVEL.inconnu
  return (
    <NavLink to={to} className={`pill pill-${tone}`}>
      {children}
    </NavLink>
  )
}

function StatusStrip() {
  const { data } = usePolling('/api/summary/', 10000)
  if (!data) return <div className="strip" aria-hidden="true" />
  const { cockpit: c, missions: m, vigilance: v } = data
  const tasksDone = m.tasks_total > 0 && m.tasks_done === m.tasks_total
  return (
    <div className="strip" aria-label="État général">
      <Pill to="/cockpit" status={c.status}>
        {c.temperature == null ? '--' : `${c.temperature.toFixed(1)} °C`}
      </Pill>
      <Pill to="/cockpit/alertes" status={c.danger_alerts ? 'danger' : c.active_alerts ? 'warning' : 'ok'}>
        {c.active_alerts} alerte{c.active_alerts > 1 ? 's' : ''}
      </Pill>
      <Pill to="/missions" status={tasksDone ? 'ok' : 'warning'}>
        Tâches {m.tasks_done}/{m.tasks_total}
      </Pill>
      <Pill to="/sortie" status={m.pack_ready ? 'ok' : 'danger'}>
        {m.pack_ready ? 'Paquetage prêt' : 'Paquetage incomplet'}
      </Pill>
      <Pill to="/vigilance" status={v.status}>
        Vigilance : {(LEVEL[v.status] || LEVEL.inconnu)[1]}
      </Pill>
    </div>
  )
}

export default function Layout() {
  return (
    <div className="layout">
      <header>
        <nav className="nav">
          <strong className="brand">NAMIB COCKPIT</strong>
          {LINKS.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>
          ))}
        </nav>
        <StatusStrip />
      </header>
      <main>
        <Outlet />
      </main>
      <footer className="site-footer">
        Version terminal : <code>curl -sL {window.location.origin}</code> · Nuit de l'Info 2026
      </footer>
    </div>
  )
}
