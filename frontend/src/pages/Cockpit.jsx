// Owner: Person B (docs/roles/ROLE-backend.md, task 8).
// TODO: reading gauges, forecast, alerts with "Acquitter", itinerary, sensor form,
// "via terminal" badges. Covers /cockpit, /cockpit/alertes, /cockpit/itineraire.
import { usePolling } from '../app/usePolling.js'

export default function Cockpit() {
  const { data, error } = usePolling('/api/cockpit/', 5000)
  return (
    <section>
      <h1>Cockpit</h1>
      {error && <p className="error">{error}</p>}
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </section>
  )
}
