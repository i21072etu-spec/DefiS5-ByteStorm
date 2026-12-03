// Owner: Mohamed (docs/roles/ROLE-database.md, task 8).
// /missions: today's tasks by category, toggle done (POST), progress bar,
// "via terminal" badge, refresh every 5 s. /missions/:id: task detail.
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'

const CATEGORIES = [
  ['sante', 'Santé'],
  ['maintenance', 'Maintenance'],
  ['securite', 'Sécurité'],
  ['camp', 'Camp'],
]
const CATEGORY_LABEL = Object.fromEntries(CATEGORIES)
const RECURRENCE = { once: 'une fois', daily: 'quotidienne' }

const s = {
  badge: { color: 'var(--sand)', fontWeight: 700, fontStyle: 'italic' },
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

function TaskRow({ task, onToggle, busy }) {
  return (
    <li>
      <label
        className="check"
        onClick={(e) => {
          e.preventDefault()
          if (!busy) onToggle(task)
        }}
      >
        <input
          type="checkbox"
          checked={task.done}
          disabled={busy}
          onChange={() => {}}
          aria-label={`Marquer « ${task.title} » comme ${task.done ? 'à faire' : 'faite'}`}
        />
        <span>{task.done ? '[x]' : '[ ]'} n°{task.id} </span>
      </label>
      <Link
        to={`/missions/${task.id}`}
        style={{ color: 'inherit', flex: 1, textDecoration: task.done ? 'line-through' : 'none' }}
      >
        {task.title}
      </Link>
      {task.done && <span className="muted">{frTime(task.done_at)}</span>}
      <ViaTerminal source={task.done_source} />
    </li>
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
      <h1 className="figure" style={{ fontSize: '2.4rem' }}>{data ? `${data.done}/${data.total}` : '…'}</h1>
      <p className="kicker">Missions du {data ? frDate(data.day) : '…'}</p>
      <label className="muted">
        Jour :{' '}
        <input className="field" type="date" value={day || data?.day || ''} onChange={(e) => setDay(e.target.value)} />
      </label>
      {error && <p className="error">{error}</p>}
      {actionError && <p className="error">{actionError}</p>}
      {data && (
        <>
          {data.tasks.length === 0 && <p className="muted">Aucune tâche prévue ce jour-là.</p>}
          {CATEGORIES.map(([cat, label]) => {
            const group = data.tasks.filter((t) => t.category === cat)
            if (!group.length) return null
            return (
              <section key={cat}>
                <h2>
                  {label} {group.filter((t) => t.done).length}/{group.length}
                </h2>
                <ul className="log">
                  {group.map((t) => <TaskRow key={t.id} task={t} onToggle={toggle} busy={busy === t.id} />)}
                </ul>
              </section>
            )
          })}
          {firstTodo && (
            <Command command={`curl -d "fait=1" ${window.location.origin}/missions/${firstTodo.id}`} />
          )}
          <p className="muted">Mise à jour automatique toutes les 5 secondes.</p>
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
      <p><Link to="/missions">← Toutes les tâches</Link></p>
      {error && <p className="error">{error}</p>}
      {task && (
        <>
          <p className="kicker">Tâche n°{task.id}</p>
          <h1 style={{ marginTop: 0 }}>{task.title}</h1>
          <p>Catégorie : <strong>{CATEGORY_LABEL[task.category] || task.category}</strong></p>
          <p>Prévue le : {frDate(task.scheduled_for)} ({RECURRENCE[task.recurrence] || task.recurrence})</p>
          <p>
            {task.done
              ? <strong>[x] Faite le {frDate(task.done_at)} à {frTime(task.done_at)}</strong>
              : <strong className="hot">[ ] À faire</strong>}{' '}
            <ViaTerminal source={task.done_source} />
          </p>
          {task.notes && (
            <>
              <h2>Consignes</h2>
              <p>{task.notes}</p>
            </>
          )}
          <button type="button" className="big-button" onClick={toggle}>
            {task.done ? 'Rouvrir la tâche' : 'Marquer comme faite'}
          </button>
          {actionError && <p className="error">{actionError}</p>}
          <Command command={`curl -d "fait=${task.done ? 0 : 1}" ${window.location.origin}/missions/${task.id}`} />
        </>
      )}
    </section>
  )
}

export default function Missions() {
  const { id } = useParams()
  return id ? <TaskDetail id={id} /> : <TaskList />
}
