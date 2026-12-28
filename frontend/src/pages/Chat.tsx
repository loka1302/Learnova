import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Plus, Trash2 } from 'lucide-react'
import ChatWindow from '../components/ChatWindow'
import Feedback from '../components/Feedback'
import { LevelSelect, PageTitle } from '../components/Fields'
import { useRequest } from '../hooks/useRequest'
import { api } from '../services/api'
import type { Conversation, MessageData } from '../types'
export default function Chat() {
  const [params,setParams]=useSearchParams()
  const id=params.get('id')
  const [list,setList]=useState<Conversation[]>([])
  const [messages,setMessages]=useState<MessageData[]>([])
  const [level,setLevel]=useState('Beginner')
  const {busy,error,setError,run}=useRequest()
  async function refresh(){setList(await api<Conversation[]>('/conversations'))}
  useEffect(()=>{let alive=true;setMessages([]);setError('');api<Conversation[]>('/conversations').then(v=>alive&&setList(v)).catch(e=>alive&&setError(e.message))
    if(id) api<Conversation>('/conversations/'+id).then(c=>alive&&setMessages(c.messages||[])).catch(e=>alive&&setError(e.message))
    return ()=>{alive=false}
  },[id])
  async function send(message:string) {
    const result=await run(()=>api<Conversation>('/chat','POST',{message,level,conversation_id:id?Number(id):null}))
    if(result){setMessages(result.messages||[]);if(!id)setParams({id:String(result.id)});await refresh().catch(e=>setError(e.message))}
  }
  async function remove(){if(!id||!confirm('Delete this conversation?'))return;const ok=await run(async()=>{await api('/conversations/'+id,'DELETE');return true});if(ok){setParams({});await refresh().catch(e=>setError(e.message))}}
  return <><PageTitle eyebrow="Study tools" title="AI Chat" description="Ask questions and continue the conversation as you learn."/><div className="chat-layout"><aside className="panel chat-list"><button onClick={()=>setParams({})}><Plus size={17}/> New chat</button>{list.map(c=><button disabled={busy} className={'conversation-link '+(String(c.id)===id?'selected':'')} key={c.id} onClick={()=>setParams({id:String(c.id)})}>{c.title}</button>)}</aside>
    <div className="panel chat-panel"><div className="toolbar"><LevelSelect value={level} onChange={setLevel}/>{id&&<button className="secondary" disabled={busy} onClick={remove}><Trash2 size={16}/> Clear conversation</button>}</div><Feedback error={error}/><ChatWindow messages={messages} busy={busy} onSend={send}/></div></div></>
}
