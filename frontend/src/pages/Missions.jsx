// Owner: Mohamed (docs/roles/ROLE-database.md, task 8).
// /missions: tasks of a day, toggle done (POST), progress bar, "via terminal",
// refresh every 5 s. /missions/:id: task detail with notes.
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'
import PageHeader from '../app/ui/PageHeader.jsx'
import ViaTerminal from '../app/ui/ViaTerminal.jsx'
import LiveGate from '../app/ui/LiveGate.jsx'
import DayStepper, { dayLabel, windhoekToday } from '../app/ui/DayStepper.jsx'
import { ddmm, ddmmyyyy, hhmm, origin } from '../app/ui/format.js'

const CATEGORY_LABEL = { sante: 'Santé', maintenance: 'Maintenance', securite: 'Sécurité', camp: 'Camp' }
const RECURRENCE = { once: 'une fois', daily: 'chaque jour' }

function useToggle(reload) {
  const [busy, setBusy] = useState(null)
  const [error, setError] = useState(null)
  async function toggle(task) {
    setBusy(task.id)
    setError(null)
    try {
      await apiPost(`/api/missions/${task.id}/`, { fait: !task.done })
      reload()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(null)
    }
  }
  return { toggle, busy, error }
}

function TaskRow({ task, onToggle, busy }) {
  return (
    <li className={`task-row${task.done ? ' done' : ''}`}>
      <button
        type="button"
        role="checkbox"
        aria-checked={task.done}
        aria-label={`${task.title} : ${task.done ? 'faite' : 'à faire'}`}
        className="task-check"
        onClick={() => onToggle(task)}
        disabled={busy}
      >
        <span className="box" aria-hidden="true">{task.done ? '✔' : ''}</span>
      </button>
      <Link to={`/missions/${task.id}`} className="task-link">
        <span className="t-main">
          <span className="t-title">{task.title}</span>
          <span className="t-meta">
            <span>{CATEGORY_LABEL[task.category] || task.category}</span>
            {task.done && <span className="num">✔ {hhmm(task.done_at)}</span>}
            <ViaTerminal source={task.done_source} />
          </span>
        </span>
        <span className="chev" aria-hidden="true">›</span>
      </Link>
    </li>
  )
}

function TaskList() {
  // '' = no day param, the API's default list (today).
  const [day, setDay] = useState('')
  const [apiToday, setApiToday] = useState(null)
  const poll = usePolling(day ? `/api/missions/?day=${day}` : '/api/missions/', 5000)
  const { toggle, busy, error: actionError } = useToggle(poll.reload)
  const d = poll.data
  // Remember the day the API calls "today" (default list); fall back to Windhoek.
  if (!day && d?.day && d.day !== apiToday) setApiToday(d.day)
  const today = apiToday || windhoekToday()
  const shownDay = day || d?.day || today
  const pickDay = (next) => setDay(next === today ? '' : next)
  const firstTodo = d?.tasks.find((t) => !t.done)
  return (
    <>
      <PageHeader
        kicker="Missions"
        title={`Missions du ${dayLabel(shownDay)}`}
        summary={d ? `${d.done}/${d.total} faites · touchez la case pour valider` : 'Tâches de santé, maintenance et sécurité'}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <div className="progress fatigue-hide" role="progressbar" aria-label="Tâches faites"
        aria-valuemin={0} aria-valuemax={d?.total || 0} aria-valuenow={d?.done || 0}>
        <div style={{ width: d?.total ? `${(d.done / d.total) * 100}%` : 0 }} />
      </div>
      <div className="fatigue-hide"><DayStepper day={shownDay} today={today} onChange={pickDay} /></div>
      {actionError && <p className="tone-text-danger" role="alert">▲ {actionError}</p>}
      <LiveGate poll={poll} heights={[60, 60, 60, 60, 60]}>
        {(data) => {
          const todo = data.tasks.filter((t) => !t.done)
          const done = data.tasks.filter((t) => t.done)
          return (
            <div className="missions-cols">
              {data.tasks.length === 0 && <p className="card">Aucune tâche prévue ce jour-là.</p>}
              {data.tasks.length > 0 && todo.length === 0 && (
                <p className="card fatigue-only"><span><span className="tone-text-ok" aria-hidden="true">✔ </span>Toutes les tâches sont faites.</span></p>
              )}
              {todo.length > 0 && (
                <section className="section" aria-labelledby="todo">
                  <h2 id="todo" className="section-title">À faire <span className="muted num">{todo.length}</span></h2>
                  <ul className="list">{todo.map((t) => <TaskRow key={t.id} task={t} onToggle={toggle} busy={busy === t.id} />)}</ul>
                </section>
              )}
              {done.length > 0 && (
                <section className="section fatigue-hide" aria-labelledby="done">
                  <h2 id="done" className="section-title">Faites <span className="muted num">{done.length}</span></h2>
                  <ul className="list">{done.map((t) => <TaskRow key={t.id} task={t} onToggle={toggle} busy={busy === t.id} />)}</ul>
                </section>
              )}
            </div>
          )
        }}
      </LiveGate>
      <Command command={`curl -d "fait=1" ${origin()}/missions/${firstTodo?.id ?? d?.tasks[0]?.id ?? 1}`} className="fatigue-hide" />
    </>
  )
}

function TaskDetail({ id }) {
  const poll = usePolling(`/api/missions/${id}/`, 5000)
  const { toggle, busy, error: actionError } = useToggle(poll.reload)
  const task = poll.data
  return (
    <div className="focus-col task-detail">
      <Link to="/missions" className="link-row" style={{ justifyContent: 'flex-start', gap: 'var(--sp-2)' }}>
        <span aria-hidden="true">‹</span> Toutes les tâches
      </Link>
      <PageHeader
        kicker={`Tâche n°${id}`}
        title={task ? task.title : 'Tâche'}
        summary={task ? `${CATEGORY_LABEL[task.category] || task.category} · prévue le ${ddmmyyyy(task.scheduled_for)} (${RECURRENCE[task.recurrence] || task.recurrence})` : 'Chargement de la tâche'}
        updatedAt={poll.updatedAt}
        error={poll.error}
      />
      <LiveGate poll={poll} heights={[64, 56, 120]}>
        {(t) => (
          <>
            <section className={`card ${t.done ? 'tone-ok' : 'tone-warn'}`}>
              <p className="row" style={{ fontWeight: 800, fontSize: 'var(--fs-20)' }}>
                {t.done
                  ? <span className="tone-text-ok">✔ Faite le {ddmm(t.done_at)} à <span className="num">{hhmm(t.done_at)}</span></span>
                  : <span className="tone-text-warn">○ À faire</span>}
                <ViaTerminal source={t.done_source} />
              </p>
            </section>
            <button type="button" className={`btn btn-lg btn-block ${t.done ? '' : 'btn-primary'}`}
              onClick={() => toggle(t)} disabled={busy === t.id}>
              {t.done ? '↺ Rouvrir la tâche' : '✔ Marquer comme faite'}
            </button>
            {actionError && <p className="tone-text-danger" role="alert">▲ {actionError}</p>}
            {t.notes && (
              <section className="card">
                <h2 className="card-title">Consignes</h2>
                <p>{t.notes}</p>
              </section>
            )}
          </>
        )}
      </LiveGate>
      <Command command={`curl -d "fait=1" ${origin()}/missions/${id}`} />
    </div>
  )
}

export default function Missions() {
  const { id } = useParams()
  return id ? <TaskDetail id={id} /> : <TaskList />
}
