// Owner: Mohamed (docs/roles/ROLE-database.md, task 8).
// /sortie: pack items, present toggle, charge input, missing/low items in red,
// big READY / NOT READY verdict, refresh every 5 s.
import { useState } from 'react'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import { ViaTerminal } from './Missions.jsx'

const CATEGORIES = [
  ['communication', 'Communication'],
  ['eau', 'Eau'],
  ['vivres', 'Vivres'],
  ['securite', 'Sécurité'],
  ['technique', 'Technique'],
]

const s = {
  verdict: (ready) => ({
    background: ready ? 'var(--ok)' : 'var(--danger)',
    color: '#14110f',
    borderRadius: 8,
    padding: '1rem',
    textAlign: 'center',
    fontSize: '1.6rem',
    fontWeight: 900,
    letterSpacing: 2,
    margin: '1rem 0',
  }),
  table: { width: '100%', borderCollapse: 'collapse', background: 'var(--panel)', borderRadius: 8 },
  th: { textAlign: 'left', padding: '0.5rem', color: 'var(--sand)', borderBottom: '1px solid #3a312a' },
  td: { padding: '0.5rem', borderBottom: '1px solid #2d2620', verticalAlign: 'middle' },
  cat: { padding: '0.6rem 0.5rem 0.2rem', color: 'var(--orange)', fontWeight: 'bold', letterSpacing: 1 },
  barOuter: { display: 'inline-block', width: 90, height: 10, background: '#3a312a', borderRadius: 5, overflow: 'hidden', verticalAlign: 'middle', marginRight: 8 },
  input: { width: 64, background: '#14110f', color: 'var(--text)', border: '1px solid #3a312a', borderRadius: 4, padding: '0.2rem 0.4rem' },
  muted: { color: 'var(--sand)', opacity: 0.7, fontSize: '0.85rem' },
  code: { fontFamily: 'monospace', color: 'var(--orange)', wordBreak: 'break-all' },
  problems: { color: 'var(--danger)', fontWeight: 'bold' },
}

function ChargeBar({ item }) {
  if (item.charge_pct === null) return <span style={s.muted}>—</span>
  const low = item.min_charge_pct !== null && item.charge_pct < item.min_charge_pct
  return (
    <span style={{ whiteSpace: 'nowrap' }}>
      <span style={s.barOuter}>
        <span style={{ display: 'block', width: `${item.charge_pct}%`, height: '100%', background: low ? 'var(--danger)' : 'var(--ok)' }} />
      </span>
      {item.charge_pct} %
    </span>
  )
}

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
      style={s.input}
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
    <tr style={{ color: bad ? 'var(--danger)' : item.required ? 'var(--text)' : 'var(--sand)' }}>
      <td style={s.td}>
        <strong>{item.name}</strong>
        {!item.required && <span style={s.muted}> (facultatif)</span>}
        <div style={{ ...s.muted, fontFamily: 'monospace' }}>{item.slug}</div>
      </td>
      <td style={s.td}>
        <label style={{ cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={item.present}
            onChange={() => onSave(item, { present: !item.present })}
            style={{ accentColor: 'var(--ok)', width: 18, height: 18, verticalAlign: 'middle' }}
          />{' '}
          {item.present ? '✔' : '✘ manquant'}
        </label>
      </td>
      <td style={s.td}><ChargeBar item={item} /></td>
      <td style={s.td}><ChargeInput item={item} onSave={onSave} /></td>
      <td style={s.td}>{item.min_charge_pct !== null ? `${item.min_charge_pct} %` : ''}</td>
      <td style={s.td}><ViaTerminal source={item.updated_source} /></td>
    </tr>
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

  return (
    <section>
      <h1>Paquetage de sortie</h1>
      {error && <p className="error">{error}</p>}
      {actionError && <p className="error">{actionError}</p>}
      {data && (
        <>
          <div style={s.verdict(data.ready)}>
            {data.ready ? '✔ PRÊT POUR LA SORTIE' : '✘ SORTIE DÉCONSEILLÉE'}
          </div>
          {data.missing.length > 0 && <p style={s.problems}>Manquant : {data.missing.join(', ')}</p>}
          {data.low_charge.length > 0 && <p style={s.problems}>Charge insuffisante : {data.low_charge.join(', ')}</p>}
          <div style={{ overflowX: 'auto' }}>
          <table style={s.table}>
            <thead>
              <tr>
                <th style={s.th}>Objet</th>
                <th style={s.th}>Présent</th>
                <th style={s.th}>Charge</th>
                <th style={s.th}>Modifier</th>
                <th style={s.th}>Minimum</th>
                <th style={s.th} />
              </tr>
            </thead>
            <tbody>
              {CATEGORIES.map(([cat, label]) => {
                const group = data.items.filter((i) => i.category === cat)
                if (!group.length) return null
                return [
                  <tr key={cat}><td colSpan={6} style={s.cat}>{label.toUpperCase()}</td></tr>,
                  ...group.map((i) => <ItemRow key={i.slug} item={i} onSave={save} />),
                ]
              })}
            </tbody>
          </table>
          </div>
          <p style={s.muted}>
            Dans votre terminal :{' '}
            <code style={s.code}>curl -d "item=telephone&charge=95" {window.location.origin}/sortie</code>
          </p>
          <p style={s.muted}>Mise à jour automatique toutes les 5 secondes.</p>
        </>
      )}
    </section>
  )
}
