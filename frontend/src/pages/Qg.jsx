// /qg: Star Command report. Explorer, day bar, status, module summaries,
// test history. Refresh every 5 s.
import { Link } from 'react-router-dom'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'
import PageHeader from '../app/ui/PageHeader.jsx'
import StatusBadge from '../app/ui/StatusBadge.jsx'
import ViaTerminal from '../app/ui/ViaTerminal.jsx'
import LiveGate from '../app/ui/LiveGate.jsx'
import { ddmm, hhmm, num, origin } from '../app/ui/format.js'

function Report({ r }) {
  const { explorer: e, cockpit: c, missions: m } = r
  return (
    <div className="qg-cols">
      <div className="qg-main">
        <section className="card">
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <span>
              <strong style={{ fontSize: 'var(--fs-20)' }}>{e.name}</strong><br />
              <span className="small muted">{e.mission}</span>
            </span>
            <StatusBadge status={r.status} size="lg" label="Vigilance" />
          </div>
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <span className="small muted">Jour de mission</span>
            <span className="num" style={{ fontWeight: 800 }}>{e.day}/{e.days_total}</span>
          </div>
          <div className="progress" role="progressbar" aria-label="Jours de mission écoulés"
            aria-valuemin={0} aria-valuemax={e.days_total} aria-valuenow={e.day}>
            <div style={{ width: `${(e.day / e.days_total) * 100}%`, background: 'var(--accent)' }} />
          </div>
          <span className="small muted">{e.days_total - e.day} jours restants</span>
        </section>

        <section className="grid-3" aria-label="Modules">
          <Link to="/cockpit" className="tile">
            <span className="tile-label">Cockpit</span>
            <span className="tile-value">{num(c.temperature)}°</span>
            <StatusBadge status={c.status} />
          </Link>
          <Link to="/missions" className="tile">
            <span className="tile-label">Missions</span>
            <span className="tile-value">{m.tasks_done}/{m.tasks_total}</span>
            <span className="small muted">{m.pack_ready ? '✔ sac prêt' : '✘ sac incomplet'}</span>
          </Link>
          <Link to="/vigilance" className="tile">
            <span className="tile-label">Vigilance</span>
            <span className="tile-value">{r.last_test ? `${r.last_test.score}/${r.last_test.total}` : '--'}</span>
            <span className="small muted">{r.last_test ? hhmm(r.last_test.created_at) : 'aucun test'}</span>
          </Link>
        </section>
      </div>

      <section className="section" aria-labelledby="historique">
        <h2 id="historique" className="section-title">Historique des tests</h2>
        {r.history.length === 0 ? (
          <p className="card muted">Aucun test pour l'instant.</p>
        ) : (
          <div className="card" style={{ padding: 'var(--sp-2) var(--sp-3)' }}>
            <table className="table">
              <thead>
                <tr><th scope="col">Quand</th><th scope="col">Score</th><th scope="col">État</th></tr>
              </thead>
              <tbody>
                {r.history.map((h) => (
                  <tr key={h.created_at + h.source + h.score}>
                    <td className="num">{ddmm(h.created_at)} {hhmm(h.created_at)}</td>
                    <td className="num"><strong>{h.score}/{h.total}</strong></td>
                    <td>
                      <span className="row" style={{ gap: 'var(--sp-1)' }}>
                        <StatusBadge status={h.level} />
                        <ViaTerminal source={h.source} />
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}

export default function Qg() {
  const poll = usePolling('/api/qg/', 5000)
  const r = poll.data
  return (
    <>
      <PageHeader
        kicker="Star Command"
        title="Rapport du QG"
        summary={r ? `${r.explorer.name} · jour ${r.explorer.day} sur ${r.explorer.days_total}` : "Ce que voit l'équipe au QG"}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <LiveGate poll={poll} heights={[150, 96, 200]}>
        {(data) => <Report r={data} />}
      </LiveGate>
      <Command command={`curl -sL ${origin()}/qg`} />
    </>
  )
}
