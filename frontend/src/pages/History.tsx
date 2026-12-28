import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { PageTitle } from '../components/Fields'
import Feedback from '../components/Feedback'
import { Markdown } from '../components/Message'
import { Result } from './Quiz'
import { useRequest } from '../hooks/useRequest'
import { api } from '../services/api'
import type { Conversation, Note, Attempt } from '../types'
type Kind='chat'|'note'|'quiz'
export default function History({kind}:{kind:Kind}) {
  const [params,setParams]=useSearchParams()
  const id=params.get('id')
  const [items,I]=useState<(Conversation|Note|Attempt)[]>([])
  const {busy,error,setError,run}=useRequest()
  const path=kind==='chat'?'/conversations':kind==='note'?'/notes':'/quiz/history'
  const title=kind==='chat'?'Chat History':kind==='note'?'Saved Notes':'Quiz History'
  async function load(){I(await api(path))}
  useEffect(()=>{load().catch(e=>setError(e.message))},[path])
  async function remove(n:number){if(!confirm('Delete this item?'))return;const ok=await run(async()=>{await api(path+'/'+n,'DELETE');await load();return true});if(ok)setParams({})}
  const selected=items.find(x=>String(x.id)===id)
  function label(x:Conversation|Note|Attempt){return 'title' in x?x.title:x.topic}
  return <><PageTitle eyebrow="Your library" title={title} description={kind==='chat'?'Reopen a conversation to continue learning.':kind==='note'?'Browse and manage your saved study notes.':'Review your previous quiz scores and answers.'}/>
    <Feedback error={error} busy={busy}/>{!items.length&&<div className="panel muted">Nothing here yet. Your saved activity will appear here.</div>}
    <div className="library-list">{items.map(x=><div className="panel library-row" key={x.id}><div><h3>{label(x)}</h3>{'score' in x&&<span className="muted">{x.score}% · {x.difficulty}</span>}{'subject' in x&&<span className="muted">{x.subject} · {x.format}</span>}</div><div className="actions">
      {kind==='chat'?<Link className="button" to={'/chat?id='+x.id}>Continue</Link>:<button className="secondary" onClick={()=>setParams({id:String(x.id)})}>Review</button>}
      {kind!=='quiz'&&<button className="secondary" disabled={busy} onClick={()=>remove(x.id)}>Delete</button>}</div></div>)}</div>
    {selected&&kind==='note'&&'content' in selected&&<section className="panel output"><h2>{selected.topic}</h2><Markdown content={selected.content}/></section>}
    {selected&&'score' in selected&&<Result attempt={selected}/>}</>
}
