import Freshness from './Freshness.jsx'

export default function PageHeader({ kicker, title, summary, updatedAt, error }) {
  return (
    <div className="page-header">
      <div className="page-header-top">
        {kicker && <p className="kicker">{kicker}</p>}
        <Freshness updatedAt={updatedAt} error={error} />
      </div>
      <h1 className="page-title">{title}</h1>
      {summary && <p className="page-summary">{summary}</p>}
    </div>
  )
}
