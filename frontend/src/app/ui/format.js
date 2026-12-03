// Small display helpers shared by the pages (French formats).
export const hhmm = (iso) => (iso ? iso.slice(11, 16) : '--:--')
export const ddmm = (iso) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : '')
export const ddmmyyyy = (iso) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}` : '')
export const num = (v) => (v == null ? '--' : Number.isInteger(v) ? String(v) : Number(v).toFixed(1))
export const plural = (n, one, many) => `${n} ${n > 1 ? many : one}`

const WEEKDAYS = ['dim.', 'lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.']
export function weekday(isoDay) {
  const [y, m, d] = isoDay.slice(0, 10).split('-').map(Number)
  return WEEKDAYS[new Date(Date.UTC(y, m - 1, d)).getUTCDay()]
}

// Great-circle distance in km between two {lat, lon} points.
export function haversineKm(a, b) {
  const rad = Math.PI / 180
  const dLat = (b.lat - a.lat) * rad
  const dLon = (b.lon - a.lon) * rad
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin(dLon / 2) ** 2
  return 2 * 6371 * Math.asin(Math.sqrt(h))
}

export const origin = () => window.location.origin
