// Owner: Person C (docs/roles/ROLE-front-flair.md, task 7).
// One question at a time, big buttons, reaction time (UI only), POST {test_id, reponses}, result.
import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { apiGet, apiPost } from '../app/api.js'

const KIND_LABEL = { attention: 'Attention', calcul: 'Calcul', logique: 'Logique' }
const VERDICT = {
  ok: ['verdict-ok', '✔ VIGILANCE OK'],
  fatigue: ['verdict-bad', '▲ FATIGUE'],
  danger: ['verdict-bad', '✘ DANGER'],
}

const s = {
  choices: { display: 'grid', gap: '0.75rem', marginTop: '1.25rem' },
  choice: { textAlign: 'left', fontSize: '1.2rem', padding: '1rem 1.25rem' },
  letter: { fontFamily: 'var(--mono)', marginRight: '0.75rem', opacity: 0.7 },
  dots: { display: 'flex', gap: '0.4rem', margin: '0.5rem 0 1rem' },
  dot: (state) => ({
    width: 14, height: 14, borderRadius: 7,
    background: state === 'done' ? 'var(--orange)' : state === 'now' ? 'var(--sand)' : 'var(--line)',
  }),
}

function Intro({ onStart, busy, error }) {
  return (
    <div className="card">
      <p style={{ marginTop: 0 }}>
        Trois questions rapides (attention, calcul, logique) pour vérifier que l'explorateur
        reste lucide malgré la chaleur et la fatigue. Le résultat est envoyé au QG.
      </p>
      <p className="muted">Répondez vite : le temps de réaction de chaque réponse est mesuré.</p>
      {error && <p className="error">{error}</p>}
      <button type="button" className="big-button" onClick={onStart} disabled={busy}>
        {busy ? 'Chargement…' : 'Commencer le test'}
      </button>
      <p className="muted" style={{ marginBottom: 0 }}>
        Dans votre terminal : <code style={{ color: 'var(--orange)' }}>curl -sL {window.location.origin}/vigilance</code>
      </p>
    </div>
  )
}

function Question({ test, index, onAnswer }) {
  const q = test.questions[index]
  return (
    <div className="card">
      <div style={s.dots} aria-hidden="true">
        {test.questions.map((_, i) => (
          <span key={i} style={s.dot(i < index ? 'done' : i === index ? 'now' : 'todo')} />
        ))}
      </div>
      <div className="muted">Question {q.n}/{test.total} · {KIND_LABEL[q.kind] || q.kind}</div>
      <h2 style={{ margin: '0.4rem 0 0', lineHeight: 1.3 }}>{q.text}</h2>
      <div style={s.choices}>
        {q.choices.map((c) => (
          <button key={c.letter} type="button" className="big-button" style={s.choice} onClick={() => onAnswer(c.letter)}>
            <span style={s.letter}>{c.letter})</span>{c.text}
          </button>
        ))}
      </div>
    </div>
  )
}

function Result({ result, times, onRestart }) {
  const [cls, label] = VERDICT[result.level] || VERDICT.danger
  const avg = times.length ? times.reduce((a, b) => a + b, 0) / times.length : 0
  return (
    <div>
      <div className={cls} style={result.level === 'fatigue' ? { background: 'var(--warn)' } : undefined}>
        {label}
      </div>
      <div className="card" style={{ marginTop: '1rem' }}>
        <h2 style={{ marginTop: 0 }}>Score : {result.score}/{result.total}</h2>
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {result.details.map((d, i) => (
            <li key={d.n} style={{ padding: '0.3rem 0' }}>
              <strong style={{ color: d.ok ? 'var(--ok)' : 'var(--danger)' }}>{d.ok ? '✔' : '✘'}</strong>{' '}
              Question {d.n} : {d.given}
              {!d.ok && <span className="muted"> (bonne réponse : {d.correct})</span>}
              {times[i] != null && <span className="muted"> · {(times[i] / 1000).toFixed(1)} s</span>}
            </li>
          ))}
        </ul>
        <p className="muted">Temps de réaction moyen : {(avg / 1000).toFixed(1)} s</p>
        {result.sent_to_hq && <p style={{ color: 'var(--ok)' }}>● Rapport transmis au QG (Star Command).</p>}
        {result.alert && (
          <p style={{ color: result.alert.level === 'danger' ? 'var(--danger)' : 'var(--warn)', fontWeight: 'bold' }}>
            ▲ Alerte envoyée au cockpit : {result.alert.message}
          </p>
        )}
        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
          <Link to="/qg" className="big-button" style={{ textDecoration: 'none' }}>Voir le rapport du QG</Link>
          <button type="button" className="big-button" style={{ background: 'var(--line)', color: 'var(--text)' }} onClick={onRestart}>
            Refaire le test
          </button>
        </div>
      </div>
    </div>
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

  return (
    <section>
      <h1>Test de vigilance</h1>
      {result ? (
        <Result result={result} times={times} onRestart={start} />
      ) : test && answers.length < test.total ? (
        <Question key={answers.length} test={test} index={answers.length} onAnswer={answer} />
      ) : test ? (
        <p className="muted">Envoi au QG…</p>
      ) : (
        <Intro onStart={start} busy={busy} error={error} />
      )}
    </section>
  )
}
