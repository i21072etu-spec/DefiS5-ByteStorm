// Owner: Person C (docs/roles/ROLE-front-flair.md, task 7).
// TODO: Star Command dashboard, history with "via terminal" badge, module summaries.
import { usePolling } from '../app/usePolling.js'

export default function Qg() {
  const { data, error } = usePolling('/api/qg/', 5000)
  return (
    <section>
      <h1>QG, Star Command</h1>
      {error && <p className="error">{error}</p>}
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </section>
  )
}
