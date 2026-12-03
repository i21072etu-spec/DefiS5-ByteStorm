// Owner: Person C. Shared hook: fetch a GET path now and every `ms` milliseconds.
// Pages showing data that curl can change use ms=5000 (CONTRACT section 7).
import { useCallback, useEffect, useState } from 'react'
import { apiGet } from './api.js'

export function usePolling(path, ms = 5000) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  const reload = useCallback(() => {
    apiGet(path)
      .then((d) => { setData(d); setError(null) })
      .catch((e) => setError(e.message))
  }, [path])

  useEffect(() => {
    reload()
    if (!ms) return undefined
    const id = setInterval(reload, ms)
    return () => clearInterval(id)
  }, [reload, ms])

  return { data, error, reload }
}
