// Owner: Person C. Shared hook: fetch a GET path now and every `ms` milliseconds.
// Pages showing data that curl can change use ms=5000 (CONTRACT section 7).
// Returns {data, error, reload} as before, plus:
//   updatedAt: ms timestamp of the last successful fetch (null before),
//   loading:   true until the first answer (data or error) for this path.
// Data fetched for a previous path is never returned for the new one.
import { useCallback, useEffect, useState } from 'react'
import { apiGet } from './api.js'

export function usePolling(path, ms = 5000) {
  const [state, setState] = useState({ path: null, data: null, error: null, updatedAt: null })

  const reload = useCallback(() => {
    apiGet(path)
      .then((d) => setState({ path, data: d, error: null, updatedAt: Date.now() }))
      .catch((e) => setState((s) => (
        s.path === path
          ? { ...s, error: e.message }
          : { path, data: null, error: e.message, updatedAt: null }
      )))
  }, [path])

  useEffect(() => {
    reload()
    if (!ms) return undefined
    const id = setInterval(reload, ms)
    return () => clearInterval(id)
  }, [reload, ms])

  const current = state.path === path
  return {
    data: current ? state.data : null,
    error: current ? state.error : null,
    reload,
    updatedAt: current ? state.updatedAt : null,
    loading: !current,
  }
}
