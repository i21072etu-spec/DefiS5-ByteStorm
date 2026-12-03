import ErrorState from './ErrorState.jsx'
import Skeleton from './Skeleton.jsx'

// Shows the skeleton before the first answer, the error state if the first
// answer failed, and a small error card above stale data on later failures.
export default function LiveGate({ poll, heights, children }) {
  const { data, error, reload } = poll
  if (!data && error) return <ErrorState message={error} onRetry={reload} />
  if (!data) return <Skeleton heights={heights} />
  return (
    <>
      {error && <ErrorState message={`${error} (données affichées : dernière mise à jour)`} onRetry={reload} />}
      {children(data)}
    </>
  )
}
