// Owner: Person C. Used by every page: keep apiGet/apiPost signatures stable.
// Paths are the full API paths of docs/CONTRACT.md section 4, e.g. apiGet('/api/cockpit/').
import { mockGet, mockPost } from './mocks.js'

const USE_MOCKS = import.meta.env.VITE_USE_MOCKS === '1'

async function handle(res) {
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(body.error || `Erreur ${res.status}`)
  return body
}

export async function apiGet(path) {
  if (USE_MOCKS) return mockGet(path)
  return handle(await fetch(path))
}

export async function apiPost(path, body = {}) {
  if (USE_MOCKS) return mockPost(path, body)
  return handle(await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }))
}
