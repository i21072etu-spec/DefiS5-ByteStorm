// /sortie: verdict, pack items (problems first), present switch, charge stepper.
// Refresh every 5 s. "via terminal" marks changes made with curl.
import { useState } from 'react'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'
import PageHeader from '../app/ui/PageHeader.jsx'
import ViaTerminal from '../app/ui/ViaTerminal.jsx'
import LiveGate from '../app/ui/LiveGate.jsx'
import { hhmm, origin } from '../app/ui/format.js'

const CATEGORY_LABEL = {
  communication: 'Communication', eau: 'Eau', vivres: 'Vivres', securite: 'Sécurité', technique: 'Technique',
}

function problem(item) {
  if (!item.present) return 'Manquant'
  if (item.charge_pct != null && item.min_charge_pct != null && item.charge_pct < item.min_charge_pct) return 'Charge insuffisante'
  return null
}

function Stepper({ item, onSave, busy }) {
  const set = (v) => onSave(item, { charge: Math.min(100, Math.max(0, v)) })
  const v = item.charge_pct
  const low = item.min_charge_pct != null && v < item.min_charge_pct
  return (
    <div className="stack" style={{ gap: 'var(--sp-2)' }}>
      <div className="gauge-bar" aria-hidden="true">
        <div className={`gauge-fill tone-${low ? 'danger' : 'ok'}`} style={{ width: `${v}%` }} />
        {item.min_charge_pct != null && <span className="gauge-tick" style={{ left: `calc(${item.min_charge_pct}% - 1px)` }} />}
      </div>
      <div className="stepper" role="group" aria-label={`Charge de ${item.name}`}>
        <button type="button" className="btn" onClick={() => set(v - 10)} disabled={busy || v <= 0}
          aria-label={`Baisser la charge de ${item.name} de 10 %`}>−10</button>
        <span className="val" aria-live="polite">
          {v} %
          {item.min_charge_pct != null && <span className="small muted" style={{ display: 'block', fontWeight: 600 }}>min {item.min_charge_pct} %</span>}
        </span>
        <button type="button" className="btn" onClick={() => set(v + 10)} disabled={busy || v >= 100}
          aria-label={`Augmenter la charge de ${item.name} de 10 %`}>+10</button>
      </div>
    </div>
  )
}

function ItemCard({ item, onSave, busy }) {
  const why = item.required ? problem(item) : null
  return (
    <li className={`card item-card${why ? ' tone-danger' : ''}`}>
      <div className="item-head">
        <span>
          <span className="item-name">{item.name}</span><br />
          <span className="small muted">
            {CATEGORY_LABEL[item.category] || item.category}{!item.required && ' · facultatif'}
          </span>
        </span>
        {why
          ? <span className="badge tone-text-danger"><span aria-hidden="true">✘</span> {why}</span>
          : <span className="badge tone-text-ok"><span aria-hidden="true">✔</span> OK</span>}
      </div>
      <button type="button" role="switch" aria-checked={item.present} className="switch"
        onClick={() => onSave(item, { present: !item.present })} disabled={busy}
        aria-label={`${item.name} présent dans le sac`}>
        <span className="track" aria-hidden="true" />
        <span>{item.present ? 'Dans le sac' : 'Pas dans le sac'}</span>
      </button>
      {item.charge_pct != null && <Stepper item={item} onSave={onSave} busy={busy} />}
      <p className="small muted row">
        <span>Modifié à <span className="num">{hhmm(item.updated_at)}</span></span>
        <ViaTerminal source={item.updated_source} />
      </p>
    </li>
  )
}

export default function Sortie() {
  const poll = usePolling('/api/sortie/', 5000)
  const [busy, setBusy] = useState(null)
  const [actionError, setActionError] = useState(null)
  const d = poll.data

  async function save(item, changes) {
    setBusy(item.slug)
    setActionError(null)
    try {
      await apiPost('/api/sortie/', { item: item.slug, ...changes })
      poll.reload()
    } catch (e) {
      setActionError(e.message)
    } finally {
      setBusy(null)
    }
  }

  const problems = d ? d.missing.length + d.low_charge.length : 0
  return (
    <>
      <PageHeader
        kicker="Paquetage"
        title="Sortie"
        summary={d ? (d.ready ? 'Tout le matériel obligatoire est prêt.' : `${problems} problème${problems > 1 ? 's' : ''} à régler avant de partir.`) : 'Matériel obligatoire avant de quitter le camp'}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      {actionError && <p className="tone-text-danger" role="alert">▲ {actionError}</p>}
      <LiveGate poll={poll} heights={[110, 170, 170]}>
        {(data) => {
          const items = [...data.items].sort((a, b) => Number(!(a.required && !a.ok)) - Number(!(b.required && !b.ok)))
          return (
            <div className="sortie-cols">
              <section className={`card hero ${data.ready ? 'tone-ok' : 'tone-danger'}`} aria-live="polite">
                <p className={data.ready ? 'tone-text-ok' : 'tone-text-danger'} style={{ fontSize: 'var(--fs-28)', fontWeight: 800, lineHeight: 1.15 }}>
                  <span aria-hidden="true">{data.ready ? '✔' : '✘'}</span> {data.ready ? 'Prêt pour la sortie' : 'Sortie déconseillée'}
                </p>
                {data.missing.length > 0 && <p><strong>Manquant :</strong> {data.missing.join(', ')}</p>}
                {data.low_charge.length > 0 && <p><strong>Charge insuffisante :</strong> {data.low_charge.join(', ')}</p>}
              </section>
              <ul className="list sortie-items" style={{ gap: 'var(--sp-3)' }}>
                {items.map((i) => <ItemCard key={i.slug} item={i} onSave={save} busy={busy === i.slug} />)}
              </ul>
            </div>
          )
        }}
      </LiveGate>
      <Command command={`curl -d "item=telephone&charge=95" ${origin()}/sortie`} />
    </>
  )
}
