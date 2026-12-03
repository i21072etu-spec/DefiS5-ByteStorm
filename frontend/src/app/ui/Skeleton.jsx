// Fixed-height placeholders while the first answer loads (no layout jump).
export default function Skeleton({ heights = [72, 120, 120] }) {
  return (
    <div className="skeleton" aria-busy="true" aria-live="polite">
      <span className="visually-hidden">Chargement…</span>
      {heights.map((h, i) => <div key={i} className="skel" style={{ height: h }} />)}
    </div>
  )
}
