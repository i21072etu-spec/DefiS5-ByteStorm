// Owner: Person C (docs/roles/ROLE-front-flair.md, task 7).
// Intro, then one question per screen, reaction time per answer (UI only),
// POST {test_id, reponses}, result with status and a link to the QG.
import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { apiGet, apiPost } from '../app/api.js'
import { usePolling } from '../app/usePolling.js'
import Command from '../app/Command.jsx'
import PageHeader from '../app/ui/PageHeader.jsx'
import StatusBadge from '../app/ui/StatusBadge.jsx'
import ErrorState from '../app/ui/ErrorState.jsx'
import { origin } from '../app/ui/format.js'

const KIND_LABEL = { attention: 'Attention', calcul: 'Calcul', logique: 'Logique' }
const VERDICT = {
  ok: 'Vigilance normale. Bonne route.',
  fatigue: 'Fatigue détectée : reposez-vous à l\'ombre et buvez.',
  danger: 'Vigilance en danger : arrêtez toute activité, alerte envoyée.',
}
const sec = (ms) => `${(ms / 1000).toFixed(1)} s`

function Intro({ onStart, busy, error }) {
  const { data } = usePolling('/api/summary/', 5000)
  const v = data?.vigilance
  return (
    <>
      <section className="card">
        <h2 className="card-title">Dernier résultat</h2>
        <p className="row" style={{ minHeight: 32 }}>
          {v ? (
            <>
              <span className="num" style={{ fontSize: 'var(--fs-20)', fontWeight: 800 }}>
                {v.last_total ? `${v.last_score}/${v.last_total}` : '--'}
              </span>
              <StatusBadge status={v.status} />
              <span className="small muted">{v.tests_today} test{v.tests_today > 1 ? 's' : ''} aujourd'hui</span>
            </>
          ) : <span className="muted">…</span>}
        </p>
      </section>
      <button type="button" className="btn btn-primary btn-lg btn-block" onClick={onStart} disabled={busy}>
        {busy ? 'Chargement…' : 'Commencer le test'}
      </button>
      {error && <ErrorState message={error} onRetry={onStart} />}
      <p className="muted">
        Une question par écran : attention, calcul, logique. Répondez vite, le temps de réaction
        est mesuré. Le résultat part au QG.
      </p>
    </>
  )
}

function Question({ test, index, onAnswer }) {
  const q = test.questions[index]
  return (
    <section className="stack" aria-labelledby="question">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <span className="kicker">{KIND_LABEL[q.kind] || q.kind}</span>
        <span className="num" style={{ fontWeight: 800 }}>{index + 1}/{test.total}</span>
      </div>
      <div className="progress" role="progressbar" aria-label="Progression du test"
        aria-valuemin={0} aria-valuemax={test.total} aria-valuenow={index + 1}>
        <div style={{ width: `${((index + 1) / test.total) * 100}%` }} />
      </div>
      <h2 id="question" style={{ fontSize: 'var(--fs-20)', fontWeight: 800, lineHeight: 1.3 }}>{q.text}</h2>
      <div className="stack">
        {q.choices.map((c) => (
          <button key={c.letter} type="button" className="choice" onClick={() => onAnswer(c.letter)}>
            <span className="letter" aria-hidden="true">{c.letter}</span>{c.text}
          </button>
        ))}
      </div>
    </section>
  )
}

function Result({ result, times, onRestart }) {
  const avg = times.length ? times.reduce((a, b) => a + b, 0) / times.length : 0
  const tone = result.level === 'ok' ? 'tone-ok' : result.level === 'fatigue' ? 'tone-warn' : 'tone-danger'
  return (
    <>
      <section className={`card hero ${tone}`} aria-live="polite">
        <div className="hero-line">
          <p className="hero-figure">{result.score}<small>/{result.total}</small></p>
          <StatusBadge status={result.level} size="lg" />
        </div>
        <p>{VERDICT[result.level] || VERDICT.danger}</p>
      </section>
      <Link to="/qg" className="btn btn-primary btn-lg btn-block">Voir le rapport du QG <span aria-hidden="true">›</span></Link>
      <ul className="list">
        {result.details.map((d, i) => (
          <li key={d.n} className="card" style={{ flexDirection: 'row', alignItems: 'center', gap: 'var(--sp-3)' }}>
            <span className={d.ok ? 'tone-text-ok' : 'tone-text-danger'} style={{ fontWeight: 800 }}>
              <span aria-hidden="true">{d.ok ? '✔' : '✘'}</span> {d.ok ? 'Juste' : 'Faux'}
            </span>
            <span style={{ flex: 1 }}>
              Question {d.n} : <span className="num">{d.given}</span>
              {!d.ok && <span className="muted"> (réponse : <span className="num">{d.correct}</span>)</span>}
            </span>
            {times[i] != null && <span className="num small muted">{sec(times[i])}</span>}
          </li>
        ))}
      </ul>
      <p className="muted">Temps de réaction moyen : <span className="num">{sec(avg)}</span>
        {result.sent_to_hq && ' · rapport transmis au QG'}</p>
      {result.alert && <p className="tone-text-danger"><span aria-hidden="true">▲</span> Alerte envoyée au cockpit : {result.alert.message}</p>}
      <button type="button" className="btn btn-block" onClick={onRestart}>Refaire le test</button>
    </>
  )
}

export default function Vigilance() {
  const [test, setTest] = useState(null)
  const [answers, setAnswers] = useState([])
  const [times, setTimes] = useState([])
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)
  const shownAt = useRef(0)

  async function start() {
    setBusy(true)
    setError(null)
    try {
      const t = await apiGet('/api/vigilance/')
      setTest(t)
      setAnswers([])
      setTimes([])
      setResult(null)
      shownAt.current = performance.now()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  async function answer(letter) {
    const nextAnswers = [...answers, letter]
    setTimes([...times, performance.now() - shownAt.current])
    shownAt.current = performance.now()
    setAnswers(nextAnswers)
    if (nextAnswers.length < test.total) return
    setBusy(true)
    try {
      setResult(await apiPost('/api/vigilance/', { test_id: test.test_id, reponses: nextAnswers.join(',') }))
    } catch (e) {
      setError(e.message)
      setTest(null)
    } finally {
      setBusy(false)
    }
  }

  const inTest = test && !result
  return (
    <div className="focus-col">
      <PageHeader
        kicker="Vigilance"
        title={result ? 'Résultat du test' : 'Test de vigilance'}
        summary={result ? `${result.score}/${result.total} bonnes réponses` : '3 questions, moins d\'une minute.'}
      />
      {result ? (
        <Result result={result} times={times} onRestart={start} />
      ) : inTest && answers.length < test.total ? (
        <Question key={answers.length} test={test} index={answers.length} onAnswer={answer} />
      ) : inTest ? (
        <p className="card muted" role="status">Envoi au QG…</p>
      ) : (
        <Intro onStart={start} busy={busy} error={error} />
      )}
      {!inTest && <Command command={`curl -sL ${origin()}/vigilance`} />}
    </div>
  )
}
