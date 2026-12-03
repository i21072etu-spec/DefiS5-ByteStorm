// Owner: Person C (docs/roles/ROLE-front-flair.md, task 2): nav + status line + theme.
import { useEffect } from 'react'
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
  ok: 'OK',
  warning: 'Attention',
  fatigue: 'Fatigue',
  danger: 'Danger',
  inconnu: 'Inconnu',
}

function namibPhase(date = new Date()) {
  const hour = Number(new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Africa/Windhoek',
    hour: 'numeric',
    hourCycle: 'h23',
  }).format(date))
  return hour >= 6 && hour < 19 ? 'day' : 'night'
}

function StatusLine() {
  const { data } = usePolling('/api/summary/', 10000)
  if (!data) return <p className="strip" aria-hidden="true" />
  const { cockpit: c, missions: m, vigilance: v } = data
  const temp = c.temperature == null ? '--' : `${c.temperature.toFixed(1)} °C`
  return (
    <p className="strip">
      <NavLink to="/cockpit" className={c.status === 'danger' ? 'hot' : undefined}>{temp}</NavLink>
      {' · '}
      <span className={c.status === 'danger' ? 'hot' : undefined}>{LEVEL[c.status] || LEVEL.inconnu}</span>
      {' · tâches '}
      <NavLink to="/missions">{m.tasks_done}/{m.tasks_total}</NavLink>
      {' · '}
      <NavLink to="/sortie" className={m.pack_ready ? undefined : 'hot'}>
        {m.pack_ready ? 'paquetage prêt' : 'paquetage incomplet'}
      </NavLink>
      {' · vigilance '}
      <NavLink to="/vigilance">{LEVEL[v.status] || LEVEL.inconnu}</NavLink>
    </p>
  )
}

export default function Layout() {
  useEffect(() => {
    const apply = () => { document.documentElement.dataset.phase = namibPhase() }
    apply()
    const id = setInterval(apply, 60_000)
    return () => clearInterval(id)
  }, [])

  return (
    <div className="layout">
      <header>
        <nav className="nav">
          <strong className="brand">NAMIB</strong>
          {LINKS.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>
          ))}
        </nav>
        <StatusLine />
      </header>
      <main>
        <Outlet />
      </main>
      <footer className="site-footer">
        curl -sL {window.location.origin}
      </footer>
    </div>
  )
}
