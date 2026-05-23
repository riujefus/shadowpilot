import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { TopBar } from './components/layout/TopBar'
import { Sidebar } from './components/layout/Sidebar'
import { AIPanel } from './components/layout/AIPanel'
import { BrowserWorkspace } from './components/layout/BrowserWorkspace'
import { Dashboard } from './pages/Dashboard'
import { Control } from './pages/Control'
import { Models } from './pages/Models'
import { Screenshots } from './pages/Screenshots'
import { Activity } from './pages/Activity'
import { Analytics } from './pages/Analytics'
import { Conversation } from './pages/Conversation'
import { Social } from './pages/Social'
import { Workflows } from './pages/Workflows'
import { Settings } from './pages/Settings'
import './index.css'

function App() {
  return (
    <Router>
      <div className="h-screen flex flex-col bg-background text-foreground">
        <TopBar />
        <div className="flex-1 flex overflow-hidden">
          <Sidebar />
          <main className="min-w-0 flex-1 grid grid-cols-1 overflow-hidden bg-slate-50/70 xl:grid-cols-[minmax(440px,0.9fr)_minmax(520px,1.1fr)]">
            <section className="min-w-0 overflow-auto border-r bg-background">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/control" element={<Control />} />
                <Route path="/models" element={<Models />} />
                <Route path="/screenshots" element={<Screenshots />} />
                <Route path="/activity" element={<Activity />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/conversation" element={<Conversation />} />
                <Route path="/social" element={<Social />} />
                <Route path="/workflows" element={<Workflows />} />
                <Route path="/settings" element={<Settings />} />
              </Routes>
            </section>
            <BrowserWorkspace />
          </main>
          <AIPanel />
        </div>
      </div>
    </Router>
  )
}

export default App
