// Owner: Person C (docs/roles/ROLE-front-flair.md, task 7).
// TODO: one question at a time, big buttons, reaction time, POST {test_id, reponses}, result.
import { usePolling } from '../app/usePolling.js'

export default function Vigilance() {
  const { data, error } = usePolling('/api/vigilance/', 0)
  return (
    <section>
      <h1>Test de vigilance</h1>
      {error && <p className="error">{error}</p>}
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </section>
  )
}
