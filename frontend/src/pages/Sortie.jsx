// /sortie: pack checklist, charge input, verdict as a line. Refresh every 5 s.
import { useState } from 'react'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import { ViaTerminal } from './Missions.jsx'
import Command from '../app/Command.jsx'

const CATEGORIES = [
  ['communication', 'Communication'],
  ['eau', 'Eau'],
  ['vivres', 'Vivres'],
  ['securite', 'Sécurité'],
  ['technique', 'Technique'],
]

function ChargeInput({ item, onSave }) {
  const [value, setValue] = useState(null)
  if (item.charge_pct === null) return null
  const shown = value ?? String(item.charge_pct)
  const save = () => {
    if (value !== null && value !== String(item.charge_pct)) onSave(item, { charge: Number(value) })
    setValue(null)
  }
  return (
    <input
      type="number"
      min="0"
      max="100"
      className="field"
      style={{ width: '4.5rem' }}
      value={shown}
      aria-label={`Charge de ${item.name}`}
      onChange={(e) => setValue(e.target.value)}
      onBlur={save}
      onKeyDown={(e) => e.key === 'Enter' && e.currentTarget.blur()}
    />
  )
}

function ItemRow({ item, onSave }) {
  const bad = item.required && !item.ok
  return (
    <li className={bad ? 'hot' : undefined}>
      <label
        className="check"
        onClick={(e) => {
          e.preventDefault()
          onSave(item, { present: !item.present })
        }}
      >
        <input
          type="checkbox"
          checked={item.present}
          onChange={() => {}}
          aria-label={`${item.name}, ${item.present ? 'présent' : 'manquant'}`}
        />
        <span>
          {item.present ? '[x]' : '[ ]'} {item.name}
          {!item.required && <span className="muted"> (facultatif)</span>}
        </span>
      </label>
      <span>
        <ChargeInput item={item} onSave={onSave} />
        {item.min_charge_pct !== null && <span className="muted"> min {item.min_charge_pct} %</span>}
        {' '}
        <ViaTerminal source={item.updated_source} />
      </span>
    </li>
  )
}

export default function Sortie() {
  const { data, error, reload } = usePolling('/api/sortie/', 5000)
  const [actionError, setActionError] = useState(null)

  async function save(item, changes) {
    setActionError(null)
    try {
      await apiPost('/api/sortie/', { item: item.slug, ...changes })
      reload()
    } catch (e) {
      setActionError(e.message)
    }
  }

  const command = `curl -d "item=telephone&charge=95" ${window.location.origin}/sortie`

  return (
    <section>
      <p className="kicker">Paquetage</p>
      <h1>Sortie</h1>
      {error && <p className="error">{error}</p>}
      {actionError && <p className="error">{actionError}</p>}
      {data && (
        <>
          <p className={data.ready ? undefined : 'hot'} style={{ fontSize: '1.35rem', scrollMarginTop: '6.5rem' }}>
            {data.ready ? 'Prêt pour la sortie' : 'Sortie déconseillée'}
          </p>
          {data.missing.length > 0 && <p className="hot">Manquant : {data.missing.join(', ')}</p>}
          {data.low_charge.length > 0 && <p className="hot">Charge insuffisante : {data.low_charge.join(', ')}</p>}
          {CATEGORIES.map(([cat, label]) => {
            const group = data.items.filter((i) => i.category === cat)
            if (!group.length) return null
            return (
              <section key={cat}>
                <h2>{label}</h2>
                <ul className="log">
                  {group.map((i) => <ItemRow key={i.slug} item={i} onSave={save} />)}
                </ul>
              </section>
            )
          })}
          <Command command={command} />
          <p className="muted">Mise à jour automatique toutes les 5 secondes.</p>
        </>
      )}
    </section>
  )
}
