import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { MessageCircle, NotebookPen, ClipboardList, TrendingUp, Lightbulb, ArrowUpRight, Sparkles } from 'lucide-react'
import StatCard from '../components/StatCard'
import Feedback from '../components/Feedback'
import { api } from '../services/api'
import type { Stats, Activity, Profile } from '../types'
export default function Dashboard() {
  const [stats,setStats]=useState<Stats>({chats:0,notes:0,quizzes:0,average:0})
  const [activity,setActivity]=useState<Activity[]>([])
  const [name,setName]=useState('Student')
  const [error,setError]=useState('')
  useEffect(()=>{Promise.all([api<Stats>('/dashboard'),api<Activity[]>('/dashboard/activity'),api<Profile>('/settings')]).then(([s,a,p])=>{setStats(s);setActivity(a);setName(p.name)}).catch(e=>setError(e.message))},[])
  const tools=[{to:'/chat',icon:MessageCircle,title:'AI Chat',desc:'Ask questions and explore ideas in conversation.',tone:'mint'},{to:'/concept',icon:Lightbulb,title:'Concept Explainer',desc:'Break down difficult topics step by step.',tone:'amber'},{to:'/notes',icon:NotebookPen,title:'Notes Generator',desc:'Create structured notes for your next revision.',tone:'blue'},{to:'/quiz',icon:ClipboardList,title:'Quiz Generator',desc:'Test your understanding with practice questions.',tone:'rose'}]
  const chats=activity.filter(a=>a.kind==='chat')
  return <><div className="dashboard-heading"><div className="eyebrow">Student workspace</div><h1>Welcome back, {name}</h1><p>Your study dashboard and learning activity.</p></div>
    <Feedback error={error}/>
    <div className="hero"><div><div className="hero-tag"><Sparkles size={15}/> Your learning assistant</div><h2>What are we studying today?</h2><p>Explore a concept, make study notes, or ask your local AI assistant a question.</p><Link className="hero-button" to="/chat">Start a conversation <ArrowUpRight size={17}/></Link></div><div className="hero-art" aria-hidden="true"><div className="art-ring ring-one"/><div className="art-ring ring-two"/><div className="art-book"><NotebookPen size={65} strokeWidth={1.4}/></div><span className="art-star">✦</span></div></div>
    <section><div className="section-heading"><div><div className="eyebrow">Overview</div><h2>Learning statistics</h2></div></div><div className="stats"><StatCard icon={MessageCircle} label="Total chats" value={stats.chats} tone="mint"/><StatCard icon={NotebookPen} label="Saved notes" value={stats.notes} tone="blue"/><StatCard icon={ClipboardList} label="Quizzes attempted" value={stats.quizzes} tone="amber"/><StatCard icon={TrendingUp} label="Average score" value={stats.quizzes?stats.average+'%':'—'} tone="rose"/></div></section>
    <section><div className="section-heading"><div><div className="eyebrow">Explore</div><h2>Study tools</h2></div></div><div className="tools">{tools.map(({to,icon:Icon,title,desc,tone})=><Link to={to} className="tool-card" key={to}><span className={'icon-box '+tone}><Icon size={22}/></span><ArrowUpRight className="tool-arrow" size={18}/><h3>{title}</h3><p>{desc}</p></Link>)}</div></section>
    <div className="bottom-grid"><section className="panel"><div className="section-heading"><h2>Recent conversations</h2><Link to="/history">View all</Link></div>{chats.length?chats.slice(0,4).map(c=><Link className="activity-row" key={c.id} to={'/chat?id='+c.id}><MessageCircle size={18}/><span>{c.title}</span></Link>):<p className="muted">Your conversations will appear here.</p>}</section>
    <section className="panel"><div className="section-heading"><h2>Recent activity</h2></div>{activity.length?activity.slice(0,4).map(a=><Link className="activity-row" key={a.kind+a.id} to={a.kind==='chat'?'/chat?id='+a.id:a.kind==='note'?'/saved?id='+a.id:'/results?id='+a.id}><span className="dot"/><span>{a.title}<small>{a.kind} · {new Date(a.date).toLocaleDateString()}</small></span></Link>):<p className="muted">Your latest study activity will appear here.</p>}</section></div>
  </>
}
