import StatusBadge from './StatusBadge.jsx'
import ViaTerminal from './ViaTerminal.jsx'
import { ddmm, hhmm } from './format.js'

const KIND = {
  chaleur: 'Chaleur', orage: 'Orage', batterie: 'Batterie', serpent: 'Serpent', vigilance: 'Vigilance',
}

export default function AlertCard({ alert, onAck, busy }) {
  const tone = alert.acknowledged ? '' : alert.level === 'danger' ? ' tone-danger' : alert.level === 'warning' ? ' tone-warn' : ''
  return (
    <article className={`card alert-card${tone}`} aria-label={`Alerte ${alert.id}`}>
      <div className="alert-meta">
        <StatusBadge status={alert.level} />
        <span className="num">{ddmm(alert.created_at)} {hhmm(alert.created_at)}</span>
        <span>· {KIND[alert.kind] || alert.kind}</span>
        <ViaTerminal source={alert.source} />
      </div>
      <p className="alert-msg">{alert.message}</p>
      {alert.acknowledged ? (
        <p className="alert-ack">
          <span><span aria-hidden="true">✔</span> Acquittée à <span className="num">{hhmm(alert.acknowledged_at)}</span></span>
          <ViaTerminal source={alert.ack_source} />
        </p>
      ) : onAck && (
        <button
          type="button"
          className={`btn btn-block ${alert.level === 'danger' ? 'btn-danger' : 'btn-primary'}`}
          onClick={() => onAck(alert)}
          disabled={busy}
        >
          <span aria-hidden="true">✔</span> {busy ? 'Envoi…' : 'Acquitter'}
        </button>
      )}
    </article>
  )
}
