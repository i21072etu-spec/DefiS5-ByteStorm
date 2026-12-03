// Owner: Person C (docs/roles/ROLE-front-flair.md, task 2): nav + status strip + theme.
import { NavLink, Outlet } from 'react-router-dom'

const LINKS = [
  ['/', 'Accueil'],
  ['/cockpit', 'Cockpit'],
  ['/missions', 'Missions'],
  ['/sortie', 'Sortie'],
  ['/vigilance', 'Vigilance'],
  ['/qg', 'QG'],
]

export default function Layout() {
  return (
    <div className="layout">
      <nav className="nav">
        <strong>NAMIB COCKPIT</strong>
        {LINKS.map(([to, label]) => (
          <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>
        ))}
      </nav>
      <main>
        <Outlet />
      </main>
    </div>
  )
}
