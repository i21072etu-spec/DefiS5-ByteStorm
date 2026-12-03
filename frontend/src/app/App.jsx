// Owner: Person C. Routes must match docs/CONTRACT.md sections 5 and 7.
import { BrowserRouter, Link, Route, Routes, useLocation } from 'react-router-dom'
import Layout from './Layout.jsx'
import Home from '../pages/Home.jsx'
import Cockpit from '../pages/Cockpit.jsx'
import Missions from '../pages/Missions.jsx'
import Sortie from '../pages/Sortie.jsx'
import Vigilance from '../pages/Vigilance.jsx'
import Qg from '../pages/Qg.jsx'
import PageHeader from './ui/PageHeader.jsx'

function NotFound() {
  const { pathname } = useLocation()
  return (
    <div className="focus-col">
      <PageHeader kicker="Erreur 404" title="Page introuvable" summary={`Rien à l'adresse ${pathname}. Pas de panique, le camp est par ici.`} />
      <Link to="/" className="btn btn-primary btn-lg btn-block">Retour à l'accueil</Link>
      <nav className="grid-2" aria-label="Pages principales">
        <Link to="/cockpit" className="btn">Cockpit</Link>
        <Link to="/missions" className="btn">Missions</Link>
        <Link to="/sortie" className="btn">Sortie</Link>
        <Link to="/vigilance" className="btn">Vigilance</Link>
      </nav>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/cockpit/*" element={<Cockpit />} />
          <Route path="/missions" element={<Missions />} />
          <Route path="/missions/:id" element={<Missions />} />
          <Route path="/sortie" element={<Sortie />} />
          <Route path="/vigilance" element={<Vigilance />} />
          <Route path="/qg" element={<Qg />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
