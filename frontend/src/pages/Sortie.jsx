// Owner: Mohamed (docs/roles/ROLE-database.md, task 8).
// TODO: pack items, present toggle, charge input, READY / NOT READY verdict.
import { usePolling } from '../app/usePolling.js'

export default function Sortie() {
  const { data, error } = usePolling('/api/sortie/', 5000)
  return (
    <section>
      <h1>Paquetage de sortie</h1>
      {error && <p className="error">{error}</p>}
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </section>
  )
}
