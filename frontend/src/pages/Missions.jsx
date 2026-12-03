// Owner: Mohamed (docs/roles/ROLE-database.md, task 8).
// TODO: tasks by category, toggle done (apiPost), progress bar, "via terminal" badge.
// /missions/:id shows the task detail.
import { useParams } from 'react-router-dom'
import { usePolling } from '../app/usePolling.js'

export default function Missions() {
  const { id } = useParams()
  const { data, error } = usePolling(id ? `/api/missions/${id}/` : '/api/missions/', 5000)
  return (
    <section>
      <h1>Missions</h1>
      {error && <p className="error">{error}</p>}
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </section>
  )
}
