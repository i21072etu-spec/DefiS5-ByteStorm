export default function ErrorState({ message, onRetry }) {
  return (
    <div className="card error-state" role="alert">
      <p><strong className="tone-text-danger"><span aria-hidden="true">▲</span> Connexion impossible</strong></p>
      <p>{message || 'Le serveur ne répond pas.'}</p>
      {onRetry && <button type="button" className="btn" onClick={onRetry}>Réessayer</button>}
    </div>
  )
}
