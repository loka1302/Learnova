import { NavLink } from 'react-router-dom'
import { LayoutDashboard, MessageCircle, Lightbulb, NotebookPen, ClipboardList, History, BookMarked, ChartNoAxesCombined, Settings, GraduationCap } from 'lucide-react'
const groups = [
  {label:'Workspace', links:[['/','Dashboard',LayoutDashboard],['/chat','AI Chat',MessageCircle],['/concept','Concept Explainer',Lightbulb],['/notes','Notes Generator',NotebookPen],['/quiz','Quiz Generator',ClipboardList]]},
  {label:'Your library', links:[['/history','Chat History',History],['/saved','Saved Notes',BookMarked],['/results','Quiz History',ChartNoAxesCombined]]}
] as const
export default function Sidebar() {
  return <aside className="sidebar"><div className="brand"><span className="brand-mark"><GraduationCap size={25}/></span><div><strong>Learnova</strong><small>Student workspace</small></div></div>
    <nav>{groups.map(g=><div className="nav-group" key={g.label}><div className="nav-label">{g.label}</div>{g.links.map(([path,label,Icon])=><NavLink end={path==='/'} key={path} to={path} className={({isActive})=>isActive?'nav-link active':'nav-link'}><Icon size={19}/><span>{label}</span></NavLink>)}</div>)}</nav>
    <div className="sidebar-bottom"><NavLink to="/settings" className={({isActive})=>isActive?'nav-link active':'nav-link'}><Settings size={19}/>Settings</NavLink><div className="local-label"><span className="dot"/>Local workspace</div></div>
  </aside>
}
