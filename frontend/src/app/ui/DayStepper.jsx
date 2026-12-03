// Day picker for the Missions page: previous day, French date label, next day,
// and "Aujourd'hui" when another day is shown. Replaces <input type="date">,
// whose display follows the browser locale (12/03/2026 in en-US Chrome).
// Dates are "YYYY-MM-DD" strings; all math is done in UTC so no timezone
// (Africa/Windhoek or the browser's) can shift the day.

const LABEL = new Intl.DateTimeFormat('fr-FR', {
  weekday: 'short', day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC',
})
const LONG = new Intl.DateTimeFormat('fr-FR', {
  weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC',
})

function toUtc(isoDay) {
  const [y, m, d] = isoDay.slice(0, 10).split('-').map(Number)
  return new Date(Date.UTC(y, m - 1, d, 12))
}

// Shift a "YYYY-MM-DD" day by n days.
function addDays(isoDay, n) {
  const dt = toUtc(isoDay)
  dt.setUTCDate(dt.getUTCDate() + n)
  return dt.toISOString().slice(0, 10)
}

// Current date in Africa/Windhoek as "YYYY-MM-DD".
export function windhoekToday() {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Africa/Windhoek', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(new Date())
}

export const dayLabel = (isoDay) => LABEL.format(toUtc(isoDay))

export default function DayStepper({ day, today, onChange }) {
  const isToday = day === today
  return (
    <div className="day-stepper" role="group" aria-label="Jour affiché">
      <div className="stepper">
        <button type="button" className="btn" aria-label="Jour précédent"
          onClick={() => onChange(addDays(day, -1))}>
          <span aria-hidden="true">◀</span>
        </button>
        <p className="val" aria-live="polite">
          <span className="visually-hidden">{LONG.format(toUtc(day))}{isToday ? ", aujourd'hui" : ''}</span>
          <span aria-hidden="true">{dayLabel(day)}</span>
        </p>
        <button type="button" className="btn" aria-label="Jour suivant"
          onClick={() => onChange(addDays(day, 1))}>
          <span aria-hidden="true">▶</span>
        </button>
      </div>
      {!isToday && (
        <button type="button" className="btn btn-block" onClick={() => onChange(today)}>
          ↺ Aujourd'hui
        </button>
      )}
    </div>
  )
}
