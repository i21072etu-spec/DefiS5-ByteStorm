// Owner: Person C. Routes must match docs/CONTRACT.md sections 5 and 7.
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Layout from './Layout.jsx'
import Home from '../pages/Home.jsx'
import Cockpit from '../pages/Cockpit.jsx'
import Missions from '../pages/Missions.jsx'
import Sortie from '../pages/Sortie.jsx'
import Vigilance from '../pages/Vigilance.jsx'
import Qg from '../pages/Qg.jsx'

function NotFound() {
  return <section><h1>Page introuvable</h1></section>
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
