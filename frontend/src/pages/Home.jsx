// Owner: Person C (docs/roles/ROLE-front-flair.md, task 2).
// Purpose, 3 live module cards, "Essayez dans votre terminal : curl -sL <site>" box.
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { usePolling } from '../app/usePolling.js'

const TONE = { ok: 'var(--ok)', warning: 'var(--warn)', fatigue: 'var(--warn)', danger: 'var(--danger)' }

function ModuleCard({ to, title, pillar, status, children }) {
  const color = TONE[status] || 'var(--sand)'
  return (
    <Link to={to} className="card" style={{ textDecoration: 'none', color: 'var(--text)', borderTop: `4px solid ${color}` }}>
      <div className="muted">{pillar}</div>
      <h2 style={{ margin: '0.2rem 0 0.6rem', color: 'var(--orange)' }}>{title}</h2>
      {children}
    </Link>
  )
}

function TerminalBox() {
  const command = `curl -sL ${window.location.origin}`
  const [copied, setCopied] = useState(false)
  const copy = () => {
    navigator.clipboard?.writeText(command).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    })
  }
  return (
    <div>
      <p style={{ margin: '0 0 0.4rem' }}><strong>Essayez dans votre terminal :</strong></p>
      <div className="terminal">
        <span style={{ color: 'var(--sand)' }}>$</span>
        <code>{command}</code>
        <button type="button" onClick={copy}>{copied ? 'Copié' : 'Copier'}</button>
      </div>
      <p className="muted">
        Chaque page de ce site existe aussi en texte, en 80 colonnes. Ce que vous faites
        dans le terminal apparaît ici en moins de 5 secondes, avec le badge{' '}
        <span className="badge-terminal">via terminal</span>.
      </p>
    </div>
  )
}

export default function Home() {
  const { data, error } = usePolling('/api/summary/', 10000)
  const c = data?.cockpit
  const m = data?.missions
  const v = data?.vigilance
  const missionsStatus = m && (m.tasks_done === m.tasks_total && m.pack_ready ? 'ok' : 'warning')

  return (
    <section>
      <h1 style={{ marginBottom: '0.3rem' }}>Namib Cockpit</h1>
      <div style={{ fontSize: '1.05rem', marginBottom: '1rem' }}>
        <div>Assistant numérique d'un explorateur seul 121 jours dans le désert du Namib.</div>
        <div>Capteurs, météo, alertes, tâches, paquetage et test de vigilance.</div>
        <div>Tout fonctionne aussi depuis un terminal, via une simple liaison texte.</div>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="cards">
        <ModuleCard to="/cockpit" title="Cockpit" pillar="Cockpit numérique portable" status={c?.status}>
          {c ? (
            <>
              <div style={{ fontSize: '2rem', fontWeight: 900, fontFamily: 'var(--mono)' }}>
                {c.temperature == null ? '--' : c.temperature.toFixed(1)} °C
              </div>
              <div>{c.active_alerts} alerte(s) active(s){c.danger_alerts ? `, dont ${c.danger_alerts} danger` : ''}</div>
            </>
          ) : <div className="muted">Chargement…</div>}
        </ModuleCard>

        <ModuleCard to="/missions" title="Missions" pillar="Check-list, planification, suivi" status={missionsStatus}>
          {m ? (
            <>
              <div style={{ fontSize: '2rem', fontWeight: 900, fontFamily: 'var(--mono)' }}>
                {m.tasks_done}/{m.tasks_total}
              </div>
              <div>tâches du jour</div>
              <div style={{ color: m.pack_ready ? 'var(--ok)' : 'var(--danger)', fontWeight: 'bold' }}>
                {m.pack_ready ? '✔ Paquetage prêt' : '✘ Paquetage incomplet'}
              </div>
            </>
          ) : <div className="muted">Chargement…</div>}
        </ModuleCard>

        <ModuleCard to="/vigilance" title="Vigilance" pillar="Télé-assistance vie" status={v?.status}>
          {v ? (
            v.status === 'inconnu' ? (
              <div>Aucun test aujourd'hui. Faites le test !</div>
            ) : (
              <>
                <div style={{ fontSize: '2rem', fontWeight: 900, fontFamily: 'var(--mono)' }}>
                  {v.last_score}/{v.last_total}
                </div>
                <div>dernier test · {v.tests_today} aujourd'hui</div>
              </>
            )
          ) : <div className="muted">Chargement…</div>}
        </ModuleCard>
      </div>

      <TerminalBox />
    </section>
  )
}
