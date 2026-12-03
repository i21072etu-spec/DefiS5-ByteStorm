// Accueil: the temperature is the title. One copyable command.
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'

const LEVEL = {
  ok: 'OK',
  warning: 'Attention',
  fatigue: 'Fatigue',
  danger: 'Danger',
  inconnu: 'Inconnu',
}

export default function Home() {
  const { data, error } = usePolling('/api/summary/', 10000)
  const c = data?.cockpit
  const m = data?.missions
  const v = data?.vigilance
  const temp = c?.temperature == null ? '--' : c.temperature.toFixed(1)
  const command = `curl -sL ${window.location.origin}`

  return (
    <section>
      <p className="kicker">Carnet de bord</p>
      <h1 className={c?.status === 'danger' ? 'figure hot' : 'figure'}>{temp} °C</h1>
      {error && <p className="error">{error}</p>}
      {data && (
        <ul className="log">
          <li>
            <span>{c.active_alerts} alerte{c.active_alerts > 1 ? 's' : ''}{c.danger_alerts ? `, dont ${c.danger_alerts} danger` : ''}</span>
          </li>
          <li>
            <span>Tâches {m.tasks_done}/{m.tasks_total}</span>
          </li>
          <li>
            <span className={m.pack_ready ? undefined : 'hot'}>
              {m.pack_ready ? 'Paquetage prêt' : 'Paquetage incomplet'}
            </span>
          </li>
          <li>
            <span>
              Vigilance {v.status === 'inconnu' ? 'aucun test' : `${v.last_score}/${v.last_total}`}
              {' · '}{LEVEL[v.status] || LEVEL.inconnu}
            </span>
          </li>
        </ul>
      )}
      <Command command={command} />
    </section>
  )
}
