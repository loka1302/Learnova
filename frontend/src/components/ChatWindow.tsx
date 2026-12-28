import { useEffect, useRef, useState } from 'react'
import { ArrowUp, Sparkles, BookOpen, Lightbulb, ListChecks, Calculator } from 'lucide-react'
import Message from './Message'
import type { MessageData } from '../types'
const starters = [
  {icon:Lightbulb, title:'Explain a concept', text:'Explain photosynthesis in simple steps.'},
  {icon:BookOpen, title:'Summarize a topic', text:'Summarize the main ideas of the French Revolution.'},
  {icon:Calculator, title:'Work through a problem', text:'Teach me how to solve a quadratic equation with an example.'},
  {icon:ListChecks, title:'Practice for a test', text:'Give me five practice questions about the water cycle.'}
]
export default function ChatWindow({messages,busy,onSend}:{messages:MessageData[];busy:boolean;onSend:(s:string)=>void}) {
  const [text,setText]=useState('')
  const bottom=useRef<HTMLDivElement>(null)
  const input=useRef<HTMLTextAreaElement>(null)
  useEffect(()=>{bottom.current?.scrollIntoView({behavior:'smooth',block:'nearest'})},[messages,busy])
  function submit(){if(text.trim()&&!busy){onSend(text.trim());setText('')}}
  return <div className="chat-window interactive-chat"><div className="messages">
    {!messages.length&&!busy&&<div className="chat-welcome"><div className="welcome-icon"><Sparkles size={26}/></div><h2>What would you like to learn?</h2><p>Ask Learnova a question or choose a starting point below.</p>
      <div className="starter-grid">{starters.map(({icon:Icon,title,text})=><button className="starter" key={title} onClick={()=>{setText(text);input.current?.focus()}}><Icon size={20}/><span><b>{title}</b><small>{text}</small></span></button>)}</div></div>}
    {messages.map((m,i)=><Message key={i} message={m}/>)}{busy&&<div className="thinking" role="status"><span className="pulse-dot"/> Learnova is thinking…</div>}<div ref={bottom}/></div>
    <form className="composer modern-composer" onSubmit={e=>{e.preventDefault();submit()}}><textarea ref={input} aria-label="Your question" placeholder="Ask Learnova anything about your studies…" value={text} maxLength={8000} onChange={e=>setText(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();submit()}}}/><button aria-label="Send message" disabled={!text.trim()||busy}><ArrowUp size={20}/></button></form>
    <div className="composer-hint">Enter to send · Shift + Enter for a new line · Check important answers with your course materials.</div>
  </div>
}
