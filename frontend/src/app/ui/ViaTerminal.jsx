// Shown on anything changed with curl (source, done_source, updated_source, ack_source).
export default function ViaTerminal({ source }) {
  if (source !== 'terminal') return null
  return (
    <span className="via-terminal" title="Modifié depuis un terminal (curl)">
      <span aria-hidden="true">&gt;_</span> via terminal
    </span>
  )
}
