// Owner: Mohamed (docs/roles/ROLE-database.md, task 8).
// /missions: today's tasks by category, toggle done (POST), progress bar,
// "via terminal" badge, refresh every 5 s. /missions/:id: task detail.
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'

const CATEGORIES = [
  ['sante', 'Santé'],
  ['maintenance', 'Maintenance'],
  ['securite', 'Sécurité'],
  ['camp', 'Camp'],
]
const CATEGORY_LABEL = Object.fromEntries(CATEGORIES)
const RECURRENCE = { once: 'une fois', daily: 'quotidienne' }

const s = {
  panel: { background: 'var(--panel)', borderRadius: 8, padding: '1rem 1.25rem', marginBottom: '1rem' },
  barOuter: { height: 14, background: '#3a312a', borderRadius: 7, overflow: 'hidden', flex: 1 },
  progress: { display: 'flex', alignItems: 'center', gap: '1rem', margin: '0.5rem 0 1.5rem' },
  category: { color: 'var(--orange)', margin: '0 0 0.5rem', fontSize: '1rem', letterSpacing: 1 },
  row: { display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '0.4rem 0', borderBottom: '1px solid #2d2620' },
  checkbox: { width: 20, height: 20, accentColor: 'var(--ok)', cursor: 'pointer' },
  id: { color: 'var(--sand)', opacity: 0.6, fontFamily: 'monospace', width: '2.5rem' },
  badge: { background: 'var(--warn)', color: '#14110f', borderRadius: 4, padding: '0 0.4rem', fontSize: '0.75rem', fontWeight: 'bold', whiteSpace: 'nowrap' },
  muted: { color: 'var(--sand)', opacity: 0.7, fontSize: '0.85rem' },
  code: { fontFamily: 'monospace', color: 'var(--orange)', wordBreak: 'break-all' },
  button: { background: 'var(--orange)', color: '#14110f', border: 0, borderRadius: 6, padding: '0.5rem 1rem', fontWeight: 'bold', cursor: 'pointer' },
}

function frDate(iso) {
  if (!iso) return ''
  const [y, m, d] = iso.slice(0, 10).split('-')
  return `${d}/${m}/${y}`
}

function frTime(iso) {
  return iso ? iso.slice(11, 16) : ''
}

export function ViaTerminal({ source }) {
  return source === 'terminal' ? <span style={s.badge} title="Modifié depuis curl">via terminal</span> : null
}

function ProgressBar({ done, total }) {
  const pct = total ? Math.round((100 * done) / total) : 0
  const color = total && done === total ? 'var(--ok)' : 'var(--warn)'
  return (
    <div style={s.progress}>
      <div style={s.barOuter}>
        <div style={{ width: `${pct}%`, height: '100%', background: color, transition: 'width 0.4s' }} />
      </div>
      <strong>{done}/{total} tâches</strong>
      <span style={s.muted}>({pct} %)</span>
    </div>
  )
}

function TerminalHint({ command }) {
  return (
    <p style={s.muted}>
      Dans votre terminal : <code style={s.code}>{command}</code>
    </p>
  )
}

function TaskRow({ task, onToggle, busy }) {
  return (
    <div style={s.row}>
      <input
        type="checkbox"
        style={s.checkbox}
        checked={task.done}
        disabled={busy}
        onChange={() => onToggle(task)}
        aria-label={`Marquer « ${task.title} » comme ${task.done ? 'à faire' : 'faite'}`}
      />
      <span style={s.id}>n°{task.id}</span>
      <Link
        to={`/missions/${task.id}`}
        style={{ color: 'var(--text)', flex: 1, textDecoration: task.done ? 'line-through' : 'none', opacity: task.done ? 0.6 : 1 }}
      >
        {task.title}
      </Link>
      {task.done && <span style={s.muted}>{frTime(task.done_at)}</span>}
      <ViaTerminal source={task.done_source} />
    </div>
  )
}

function TaskList() {
  const [day, setDay] = useState('')
  const { data, error, reload } = usePolling(day ? `/api/missions/?day=${day}` : '/api/missions/', 5000)
  const [busy, setBusy] = useState(null)
  const [actionError, setActionError] = useState(null)

  async function toggle(task) {
    setBusy(task.id)
    setActionError(null)
    try {
      await apiPost(`/api/missions/${task.id}/`, { fait: !task.done })
      reload()
    } catch (e) {
      setActionError(e.message)
    } finally {
      setBusy(null)
    }
  }

  const firstTodo = data?.tasks.find((t) => !t.done)
  return (
    <section>
      <h1>Missions du {data ? frDate(data.day) : '…'}</h1>
      <label style={s.muted}>
        Jour :{' '}
        <input type="date" value={day || data?.day || ''} onChange={(e) => setDay(e.target.value)} />
      </label>
      {error && <p className="error">{error}</p>}
      {actionError && <p className="error">{actionError}</p>}
      {data && (
        <>
          <ProgressBar done={data.done} total={data.total} />
          {data.tasks.length === 0 && <p style={s.muted}>Aucune tâche prévue ce jour-là.</p>}
          {CATEGORIES.map(([cat, label]) => {
            const group = data.tasks.filter((t) => t.category === cat)
            if (!group.length) return null
            return (
              <div key={cat} style={s.panel}>
                <h2 style={s.category}>
                  {label.toUpperCase()} <span style={s.muted}>{group.filter((t) => t.done).length}/{group.length}</span>
                </h2>
                {group.map((t) => <TaskRow key={t.id} task={t} onToggle={toggle} busy={busy === t.id} />)}
              </div>
            )
          })}
          {firstTodo && (
            <TerminalHint command={`curl -d "fait=1" ${window.location.origin}/missions/${firstTodo.id}`} />
          )}
          <p style={s.muted}>Mise à jour automatique toutes les 5 secondes.</p>
        </>
      )}
    </section>
  )
}

function TaskDetail({ id }) {
  const { data: task, error, reload } = usePolling(`/api/missions/${id}/`, 5000)
  const [actionError, setActionError] = useState(null)

  async function toggle() {
    setActionError(null)
    try {
      await apiPost(`/api/missions/${id}/`, { fait: !task.done })
      reload()
    } catch (e) {
      setActionError(e.message)
    }
  }

  return (
    <section>
      <p><Link to="/missions" style={{ color: 'var(--sand)' }}>← Toutes les tâches</Link></p>
      {error && <p className="error">{error}</p>}
      {task && (
        <div style={s.panel}>
          <p style={s.muted}>Tâche n°{task.id}</p>
          <h1 style={{ marginTop: 0 }}>{task.title}</h1>
          <p>Catégorie : <strong>{CATEGORY_LABEL[task.category] || task.category}</strong></p>
          <p>Prévue le : {frDate(task.scheduled_for)} ({RECURRENCE[task.recurrence] || task.recurrence})</p>
          <p>
            Statut :{' '}
            {task.done
              ? <strong style={{ color: 'var(--ok)' }}>✔ Faite le {frDate(task.done_at)} à {frTime(task.done_at)}</strong>
              : <strong style={{ color: 'var(--warn)' }}>○ À faire</strong>}{' '}
            <ViaTerminal source={task.done_source} />
          </p>
          {task.notes && (
            <>
              <h3>Consignes</h3>
              <p>{task.notes}</p>
            </>
          )}
          <button type="button" style={s.button} onClick={toggle}>
            {task.done ? 'Rouvrir la tâche' : 'Marquer comme faite'}
          </button>
          {actionError && <p className="error">{actionError}</p>}
          <TerminalHint
            command={`curl -d "fait=${task.done ? 0 : 1}" ${window.location.origin}/missions/${task.id}`}
          />
        </div>
      )}
    </section>
  )
}

export default function Missions() {
  const { id } = useParams()
  return id ? <TaskDetail id={id} /> : <TaskList />
}
