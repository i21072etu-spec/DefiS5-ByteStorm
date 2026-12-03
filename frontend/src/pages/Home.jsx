// Accueil: temperature hero, the next action (same rules as the terminal home),
// one tile per module, QG link, and the curl command. Refresh every 5 s.
import { Link } from 'react-router-dom'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'
import PageHeader from '../app/ui/PageHeader.jsx'
import StatusBadge from '../app/ui/StatusBadge.jsx'
import LiveGate from '../app/ui/LiveGate.jsx'
import { num, origin, plural } from '../app/ui/format.js'

// First match wins. Same order as the terminal home screen.
function nextAction({ cockpit: c, missions: m, vigilance: v }) {
  if (c.danger_alerts > 0) return { title: "Acquitter l'alerte danger", to: '/cockpit/alertes', tone: 'urgent' }
  if (c.status === 'danger') return { title: "Se mettre à l'ombre et boire 50 cl", to: '/cockpit', tone: 'urgent' }
  if (v.status === 'danger' || v.status === 'fatigue') return { title: 'Refaire le test de vigilance', to: '/vigilance' }
  if (v.tests_today === 0) return { title: 'Passer le test de vigilance', to: '/vigilance' }
  if (!m.pack_ready) return { title: 'Compléter le paquetage', to: '/sortie' }
  if (m.tasks_done < m.tasks_total) {
    return { title: `Valider les tâches (${m.tasks_total - m.tasks_done} restantes)`, to: '/missions' }
  }
  return { title: "Rien d'urgent", to: '/cockpit', tone: 'calm' }
}

function reason(c) {
  if (c.danger_alerts > 0) return `${plural(c.danger_alerts, 'alerte danger active', 'alertes danger actives')}`
  if (c.status === 'danger') return 'Température critique (≥ 50 °C)'
  if (c.status === 'warning') {
    return c.temperature != null && c.temperature >= 45
      ? 'Chaleur forte (≥ 45 °C), buvez régulièrement'
      : plural(c.active_alerts, 'alerte active', 'alertes actives')
  }
  return c.active_alerts ? plural(c.active_alerts, 'alerte active', 'alertes actives') : 'Conditions normales'
}

function Dashboard({ data }) {
  const { cockpit: c, missions: m, vigilance: v } = data
  const action = nextAction(data)
  return (
    <>
      <div className="home-main">
        <section className="card hero" aria-label="Température">
          <div className="hero-line">
            <p className="hero-figure">{num(c.temperature)}<small>°C</small></p>
            <StatusBadge status={c.status} size="lg" />
          </div>
          <p className="muted">{reason(c)}</p>
        </section>

        <Link to={action.to} className={`next-action${action.tone ? ` ${action.tone}` : ''}`}>
          <span>
            <span className="na-kicker">Prochaine action</span><br />
            <span className="na-title">{action.title}</span>
          </span>
          <span className="na-arrow" aria-hidden="true">›</span>
        </Link>
      </div>

      <div className="home-side">
        <section className="grid-3 home-tiles" aria-label="Modules">
          <Link to="/cockpit" className="tile">
            <span className="tile-label">Cockpit</span>
            <span className="tile-value">{c.active_alerts}</span>
            <span className="small muted">{c.active_alerts > 1 ? 'alertes' : 'alerte'}</span>
          </Link>
          <Link to="/missions" className="tile fatigue-hide">
            <span className="tile-label">Missions</span>
            <span className="tile-value">{m.tasks_done}/{m.tasks_total}</span>
            <span className="small muted">{m.pack_ready ? '✔ sac prêt' : '✘ sac incomplet'}</span>
          </Link>
          <Link to="/vigilance" className="tile fatigue-hide">
            <span className="tile-label">Vigilance</span>
            <span className="tile-value">{v.last_total ? `${v.last_score}/${v.last_total}` : '--'}</span>
            <StatusBadge status={v.status} />
          </Link>
        </section>

        <Link to="/qg" className="card link-row fatigue-hide">
          <span>Rapport du QG (Star Command)</span>
          <span aria-hidden="true">›</span>
        </Link>
      </div>
    </>
  )
}

export default function Home() {
  const poll = usePolling('/api/summary/', 5000)
  return (
    <>
      <PageHeader
        kicker="Carnet de bord"
        title="Seul dans le Namib"
        summary="Chaleur, alertes, tâches et vigilance d'un coup d'œil."
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <div className="home-grid">
        <LiveGate poll={poll} heights={[112, 80, 96]}>
          {(data) => <Dashboard data={data} />}
        </LiveGate>
        <Command command={`curl -sL ${origin()}`} className="fatigue-hide" />
      </div>
    </>
  )
}
