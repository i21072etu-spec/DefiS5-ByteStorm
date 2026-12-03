// Owner: Person C (docs/roles/ROLE-front-flair.md, task 7).
// Star Command dashboard, history with "via terminal" badge, module summaries. Refresh every 5 s.
import { Link } from 'react-router-dom'
import { usePolling } from '../app/usePolling.js'

const LEVEL = {
  ok: ['var(--ok)', 'OK'],
  warning: ['var(--warn)', 'Attention'],
  fatigue: ['var(--warn)', 'Fatigue'],
  danger: ['var(--danger)', 'Danger'],
  inconnu: ['var(--sand)', 'Inconnu'],
}
const SOURCE = { web: 'site web', seed: 'historique' }

const s = {
  grid: { display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 260px), 1fr))', gap: '1rem', margin: '1rem 0' },
  big: { fontSize: '1.8rem', fontWeight: 900, fontFamily: 'var(--mono)' },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { textAlign: 'left', padding: '0.45rem', color: 'var(--sand)', borderBottom: '1px solid var(--line)' },
  td: { padding: '0.45rem', borderBottom: '1px solid #2d2620' },
}

const when = (iso) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)} ${iso.slice(11, 16)}` : '')

function Level({ status }) {
  const [color, label] = LEVEL[status] || LEVEL.inconnu
  return <strong style={{ color }}>{label}</strong>
}

export default function Qg() {
  const { data: r, error } = usePolling('/api/qg/', 5000)
  return (
    <section>
      <h1 style={{ marginBottom: 0 }}>Star Command</h1>
      <p className="muted" style={{ marginTop: '0.2rem' }}>Rapport transmis au QG par l'assistant de l'explorateur.</p>
      {error && <p className="error">{error}</p>}
      {r && (
        <>
          <div style={s.grid}>
            <div className="card" style={{ borderTop: `4px solid ${(LEVEL[r.status] || LEVEL.inconnu)[0]}` }}>
              <div className="muted">Explorateur</div>
              <h2 style={{ margin: '0.2rem 0' }}>{r.explorer.name}</h2>
              <div>{r.explorer.mission}</div>
              <div className="progress" style={{ margin: '0.75rem 0 0.3rem' }}>
                <div style={{ width: `${(100 * r.explorer.day) / r.explorer.days_total}%`, background: 'var(--orange)' }} />
              </div>
              <div className="muted">Jour {r.explorer.day} sur {r.explorer.days_total}</div>
              <p style={{ marginBottom: 0 }}>Vigilance : <Level status={r.status} /></p>
            </div>

            <Link to="/cockpit" className="card" style={{ color: 'var(--text)', textDecoration: 'none' }}>
              <div className="muted">Cockpit</div>
              <div style={s.big}>{r.cockpit.temperature == null ? '--' : r.cockpit.temperature.toFixed(1)} °C</div>
              <div>{r.cockpit.active_alerts} alerte(s) active(s), dont {r.cockpit.danger_alerts} danger</div>
              <p style={{ marginBottom: 0 }}>État : <Level status={r.cockpit.status} /></p>
            </Link>

            <Link to="/missions" className="card" style={{ color: 'var(--text)', textDecoration: 'none' }}>
              <div className="muted">Missions</div>
              <div style={s.big}>{r.missions.tasks_done}/{r.missions.tasks_total}</div>
              <div>tâches du jour</div>
              <p style={{ marginBottom: 0, color: r.missions.pack_ready ? 'var(--ok)' : 'var(--danger)', fontWeight: 'bold' }}>
                {r.missions.pack_ready ? '✔ Paquetage prêt' : '✘ Paquetage incomplet'}
              </p>
            </Link>
          </div>

          <div className="card">
            <h2 style={{ marginTop: 0 }}>Historique des tests de vigilance</h2>
            {r.history.length === 0 ? (
              <p className="muted">Aucun test pour l'instant. <Link to="/vigilance">Faire le test</Link></p>
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table style={s.table}>
                  <thead>
                    <tr><th style={s.th}>Date</th><th style={s.th}>Score</th><th style={s.th}>Niveau</th><th style={s.th}>Source</th></tr>
                  </thead>
                  <tbody>
                    {r.history.map((h) => (
                      <tr key={h.created_at + h.source + h.score}>
                        <td style={{ ...s.td, fontFamily: 'var(--mono)' }}>{when(h.created_at)}</td>
                        <td style={{ ...s.td, fontFamily: 'var(--mono)' }}>{h.score}/{h.total}</td>
                        <td style={s.td}><Level status={h.level} /></td>
                        <td style={s.td}>
                          {h.source === 'terminal'
                            ? <span className="badge-terminal">via terminal</span>
                            : <span className="muted">{SOURCE[h.source] || h.source}</span>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
          <p className="muted">
            Dans votre terminal : <code style={{ color: 'var(--orange)' }}>curl -d "reponses=b,a,c" {window.location.origin}/vigilance</code>
            {' '}· Mise à jour automatique toutes les 5 secondes.
          </p>
        </>
      )}
    </section>
  )
}
