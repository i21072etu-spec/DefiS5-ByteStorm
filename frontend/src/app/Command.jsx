import { useState } from 'react'

export default function Command({ command }) {
  const [copied, setCopied] = useState(false)
  const copy = () => {
    navigator.clipboard?.writeText(command).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    })
  }
  return (
    <p className="terminal">
      <code>{command}</code>
      <button type="button" onClick={copy}>{copied ? 'Copié' : 'Copier'}</button>
    </p>
  )
}
