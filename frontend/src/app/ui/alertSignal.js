// Danger alert feedback (design system section 8): pure detection rule plus the
// vibration pattern and a two-tone alarm generated with the Web Audio API.

export const VIBRATION = [300, 120, 300, 120, 600]

const count = (c) => Number(c?.danger_alerts) || 0

// prev, next: the `cockpit` block of /api/summary/ from two consecutive polls.
// True only for a NEW danger situation:
//   - more danger alerts than at the previous poll, or
//   - status becomes "danger" from anything else.
// No previous poll (first load of the page) never signals.
export function shouldSignal(prev, next) {
  if (!prev || !next) return false
  if (count(next) > count(prev)) return true
  return next.status === 'danger' && prev.status !== 'danger'
}

export function vibrate() {
  try {
    navigator.vibrate?.(VIBRATION)
  } catch {
    // Vibration is optional (desktop browsers, iOS Safari).
  }
}

// About 1 s: 880 / 660 / 880 / 660 Hz square beeps of 200 ms, 50 ms apart.
export function playAlarm(ctx) {
  if (!ctx || ctx.state !== 'running') return
  const t0 = ctx.currentTime + 0.02
  const gain = ctx.createGain()
  gain.gain.value = 0
  gain.connect(ctx.destination)
  ;[880, 660, 880, 660].forEach((freq, i) => {
    const start = t0 + i * 0.25
    const end = start + 0.2
    const osc = ctx.createOscillator()
    osc.type = 'square'
    osc.frequency.value = freq
    osc.connect(gain)
    // Short ramps avoid clicks; 0.08 keeps a square wave at a moderate volume.
    gain.gain.setValueAtTime(0, start)
    gain.gain.linearRampToValueAtTime(0.08, start + 0.01)
    gain.gain.setValueAtTime(0.08, end - 0.02)
    gain.gain.linearRampToValueAtTime(0, end)
    osc.start(start)
    osc.stop(end)
  })
}
