import { Routes, Route, Link } from 'react-router-dom'
import { Home } from './pages/Home'
import { Manifests } from './pages/Manifests'
import { QueryPlayground } from './pages/QueryPlayground'

function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <nav className="bg-white border-b px-6 py-3 flex items-center gap-6">
        <Link to="/" className="font-bold text-lg text-indigo-600">NexusForge</Link>
        <Link to="/manifests" className="text-gray-600 hover:text-gray-900">Manifests</Link>
        <Link to="/query" className="text-gray-600 hover:text-gray-900">Query Playground</Link>
      </nav>
      <main className="flex-1 p-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/manifests" element={<Manifests />} />
          <Route path="/query" element={<QueryPlayground />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
