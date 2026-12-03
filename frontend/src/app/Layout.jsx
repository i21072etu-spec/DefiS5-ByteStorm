// Owner: Person C. App shell: top bar (phase + desktop nav), danger banner,
// bottom tab bar on phones. Sets data-phase="day"|"night" on <html>.
// Alert feedback (vibration, sound, banner pulse) and fatigue mode toggles live
// in the top bar (design system section 8). Fatigue sets data-fatigue="1".
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { usePolling } from './usePolling.js'
import { usePref } from './prefs.js'
import { useAlertFeedback } from './useAlertFeedback.js'
import Icon from './ui/Icon.jsx'

const TABS = [
  ['/', 'Accueil', 'home'],
  ['/cockpit', 'Cockpit', 'cockpit'],
  ['/missions', 'Missions', 'missions'],
  ['/sortie', 'Sortie', 'sortie'],
  ['/vigilance', 'Vigilance', 'vigilance'],
]
const DESKTOP = [...TABS, ['/qg', 'QG', 'qg']]

function windhoekHour(date) {
  return Number(new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Africa/Windhoek', hour: 'numeric', hourCycle: 'h23',
  }).format(date))
}

function windhoekClock(date) {
  return new Intl.DateTimeFormat('fr-FR', {
    timeZone: 'Africa/Windhoek', hour: '2-digit', minute: '2-digit',
  }).format(date)
}

function namibPhase(date = new Date()) {
  const hour = windhoekHour(date)
  return hour >= 6 && hour < 19 ? 'day' : 'night'
}

function usePhase() {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const apply = () => {
      const d = new Date()
      setNow(d)
      const phase = namibPhase(d)
      document.documentElement.dataset.phase = phase
      document.querySelector('meta[name="theme-color"]')
        ?.setAttribute('content', phase === 'day' ? '#f6efe2' : '#0c0a09')
    }
    apply()
    const id = setInterval(apply, 30_000)
    return () => clearInterval(id)
  }, [])
  return { phase: namibPhase(now), clock: windhoekClock(now) }
}

function DangerBanner({ cockpit: c, bannerRef }) {
  if (!c || c.status !== 'danger') return null
  const why = c.danger_alerts > 0
    ? `${c.danger_alerts} alerte${c.danger_alerts > 1 ? 's' : ''} danger`
    : 'Température critique'
  return (
    <Link to="/cockpit" className="danger-banner" ref={bannerRef}>
      <span className="danger-banner-inner">
        <span aria-hidden="true">▲</span>
        <span>Danger · {why}</span>
        <span style={{ marginLeft: 'auto' }}>Voir <span aria-hidden="true">›</span></span>
      </span>
    </Link>
  )
}

function Toggle({ on, onChange, icon, label }) {
  return (
    <button type="button" className="tool-toggle" aria-pressed={on} onClick={() => onChange(!on)}>
      <Icon name={icon} size={22} />
      <span className="tool-label">{label}</span>
    </button>
  )
}

export default function Layout() {
  const { phase, clock } = usePhase()
  const { pathname } = useLocation()
  const wide = pathname.startsWith('/cockpit')
  const { data } = usePolling('/api/summary/', 5000)
  const cockpit = data?.cockpit
  const bannerRef = useRef(null)
  const [soundOn, setSoundOn] = usePref('namib.alertSound', true)
  const [fatigue, setFatigue] = usePref('namib.fatigue', false)

  useAlertFeedback(cockpit, soundOn, bannerRef)
  useEffect(() => { window.scrollTo(0, 0) }, [pathname])
  useLayoutEffect(() => {
    const root = document.documentElement
    if (fatigue) root.dataset.fatigue = '1'
    else delete root.dataset.fatigue
  }, [fatigue])

  return (
    <>
      <a href="#contenu" className="skip-link">Aller au contenu</a>
      <header className="app-header">
        <div className="topbar">
          <Link to="/" className="brand" aria-label="Namib Cockpit, accueil">
            <Icon name="dune" />
            <span>NAMIB</span>
          </Link>
          <nav className="topnav" aria-label="Navigation principale">
            {DESKTOP.map(([to, label]) => (
              <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>
            ))}
          </nav>
          <span className="phase" title="Heure locale du désert (Windhoek)">
            <Icon name={phase === 'day' ? 'sun' : 'moon'} size={18} />
            <span><span className="phase-word">{phase === 'day' ? 'Jour' : 'Nuit'} · </span><span className="num">{clock}</span></span>
          </span>
          <div className="tools">
            <Toggle on={soundOn} onChange={setSoundOn} icon={soundOn ? 'sound' : 'sound-off'} label="Son des alertes" />
            <Toggle on={fatigue} onChange={setFatigue} icon="fatigue" label="Mode fatigue" />
          </div>
        </div>
        <DangerBanner cockpit={cockpit} bannerRef={bannerRef} />
      </header>
      <main id="contenu" className={wide ? 'wide' : undefined} tabIndex={-1}>
        {fatigue && (
          <div className="fatigue-banner" role="status">
            <span><span aria-hidden="true">● </span>Mode fatigue actif</span>
            <button type="button" className="btn" onClick={() => setFatigue(false)}>
              Revenir à l'affichage complet
            </button>
          </div>
        )}
        <Outlet />
      </main>
      <nav className="tabbar" aria-label="Navigation principale (mobile)">
        <ul>
          {TABS.map(([to, label, icon]) => (
            <li key={to}>
              <NavLink to={to} end={to === '/'}>
                <Icon name={icon} />
                <span>{label}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </>
  )
}
