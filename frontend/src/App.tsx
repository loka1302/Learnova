import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import Chat from './pages/Chat'
import Concept from './pages/Concept'
import Notes from './pages/Notes'
import Quiz from './pages/Quiz'
import History from './pages/History'
import Settings from './pages/Settings'
export default function App() {
  return <BrowserRouter><div className="app-shell"><Sidebar/><main className="main"><div className="content"><Routes>
    <Route path="/" element={<Dashboard/>}/><Route path="/chat" element={<Chat/>}/><Route path="/concept" element={<Concept/>}/><Route path="/notes" element={<Notes/>}/><Route path="/quiz" element={<Quiz/>}/>
    <Route path="/history" element={<History kind="chat"/>}/><Route path="/saved" element={<History kind="note"/>}/><Route path="/results" element={<History kind="quiz"/>}/><Route path="/settings" element={<Settings/>}/><Route path="*" element={<Navigate to="/" replace/>}/>
  </Routes></div></main></div></BrowserRouter>
}
