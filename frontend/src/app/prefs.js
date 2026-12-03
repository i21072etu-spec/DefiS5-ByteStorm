// Per-device preferences in localStorage. Every access is wrapped: storage can
// be blocked (private mode, cleared site data) and the app must still work.
import { useState } from 'react'

function read(key, fallback) {
  try {
    const v = localStorage.getItem(key)
    return v === null ? fallback : v === '1'
  } catch {
    return fallback
  }
}

function write(key, value) {
  try {
    localStorage.setItem(key, value ? '1' : '0')
  } catch {
    // Not saved: the choice still applies until the page is reloaded.
  }
}

export function usePref(key, fallback) {
  const [value, setValue] = useState(() => read(key, fallback))
  const set = (next) => {
    setValue(next)
    write(key, next)
  }
  return [value, set]
}
