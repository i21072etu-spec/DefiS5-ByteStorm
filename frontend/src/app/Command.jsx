// The page's curl command, shown once: it links the web face and the terminal face.
import { useState } from 'react'

export default function Command({ command, label = 'Même écran dans un terminal', className = '' }) {
  const [copied, setCopied] = useState(false)
  const copy = () => {
    navigator.clipboard?.writeText(command).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    })
  }
  return (
    <div className={`command ${className}`.trim()}>
      <span className="command-label">{label}</span>
      <p className="terminal">
        <code>{command}</code>
        <button type="button" onClick={copy} aria-label={copied ? 'Commande copiée' : 'Copier la commande'}>
          {copied ? '✔ Copié' : 'Copier'}
        </button>
      </p>
    </div>
  )
}
