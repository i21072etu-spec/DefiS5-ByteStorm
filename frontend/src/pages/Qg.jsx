// Star Command as a radio log. Refresh every 5 s.
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'

const LEVEL = {
  ok: 'OK',
  warning: 'Attention',
  fatigue: 'Fatigue',
  danger: 'Danger',
  inconnu: 'Inconnu',
}

const clock = (iso) => (iso ? iso.slice(11, 16) : '--:--')

export default function Qg() {
  const { data: r, error } = usePolling('/api/qg/', 5000)
  const command = `curl -sL ${window.location.origin}/qg`
  return (
    <section>
      <p className="kicker">Star Command</p>
      {error && <p className="error">{error}</p>}
      {r && (
        <>
          <h1 className="figure" style={{ fontSize: '2rem' }}>{r.explorer.name}</h1>
          <p>
            {r.explorer.mission} · jour {r.explorer.day} sur {r.explorer.days_total}
          </p>
          <p className={r.status === 'danger' || r.cockpit.status === 'danger' ? 'hot' : undefined}>
            Vigilance {LEVEL[r.status] || LEVEL.inconnu}
            {' · '}
            {r.cockpit.temperature == null ? '--' : r.cockpit.temperature.toFixed(1)} °C
            {' · tâches '}{r.missions.tasks_done}/{r.missions.tasks_total}
            {' · '}
            {r.missions.pack_ready ? 'paquetage prêt' : 'paquetage incomplet'}
          </p>
          <h2>Journal radio</h2>
          {r.history.length === 0 ? (
            <p className="muted">Aucun test pour l'instant.</p>
          ) : (
            <ul className="log">
              {r.history.map((h) => {
                const who = h.source === 'terminal' ? 'EXP' : 'QG'
                const via = h.source === 'terminal' ? ' via terminal' : ' site web'
                return (
                  <li key={h.created_at + h.source + h.score}>
                    <span>
                      [{clock(h.created_at)}] {who} &gt; {h.score}/{h.total} {LEVEL[h.level] || h.level}{via}
                    </span>
                  </li>
                )
              })}
            </ul>
          )}
          <Command command={command} />
          <p className="muted">Mise à jour automatique toutes les 5 secondes.</p>
        </>
      )}
    </section>
  )
}
