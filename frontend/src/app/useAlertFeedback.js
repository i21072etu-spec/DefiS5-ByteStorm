// Vibrate, beep and pulse the danger banner when a NEW danger appears between
// two polls of /api/summary/ (rule: ui/alertSignal.js). Never on first load.
import { useEffect, useRef } from 'react'
import { playAlarm, shouldSignal, vibrate } from './ui/alertSignal.js'

const PULSE = [
  { boxShadow: 'inset 0 0 0 0 var(--on-danger)' },
  { boxShadow: 'inset 0 0 0 6px var(--on-danger)' },
  { boxShadow: 'inset 0 0 0 0 var(--on-danger)' },
]

function reducedMotion() {
  return window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
}

export function useAlertFeedback(cockpit, soundOn, bannerRef) {
  const prev = useRef(null)
  const ctx = useRef(null)
  const sound = useRef(soundOn)
  useEffect(() => { sound.current = soundOn }, [soundOn])

  // Browsers block audio until a user gesture: create / resume the context then.
  useEffect(() => {
    const unlock = () => {
      try {
        const AC = window.AudioContext || window.webkitAudioContext
        if (!AC) return
        if (!ctx.current) ctx.current = new AC()
        if (ctx.current.state !== 'running') ctx.current.resume()
      } catch {
        // No audio: vibration and the banner still signal the danger.
      }
    }
    window.addEventListener('pointerdown', unlock, true)
    window.addEventListener('keydown', unlock, true)
    return () => {
      window.removeEventListener('pointerdown', unlock, true)
      window.removeEventListener('keydown', unlock, true)
    }
  }, [])

  useEffect(() => {
    if (!cockpit) return
    const before = prev.current
    prev.current = cockpit
    if (!shouldSignal(before, cockpit)) return
    vibrate()
    if (sound.current) playAlarm(ctx.current)
    const el = bannerRef.current
    if (el && !reducedMotion()) el.animate?.(PULSE, { duration: 600, iterations: 4, easing: 'ease-in-out' })
  }, [cockpit, bannerRef])
}
