// Owner: Person C (docs/roles/ROLE-front-flair.md, task 2).
// TODO: purpose, 3 module cards, "Essayez dans votre terminal : curl -sL <site>" box.
import { usePolling } from '../app/usePolling.js'

export default function Home() {
  const { data, error } = usePolling('/api/summary/', 10000)
  return (
    <section>
      <h1>Namib Cockpit</h1>
      <p>Essayez dans votre terminal : <code>curl -sL {window.location.origin}</code></p>
      {error && <p className="error">{error}</p>}
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </section>
  )
}
