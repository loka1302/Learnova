import { useEffect, useState } from 'react'
import { Field, PageTitle } from '../components/Fields'
import Feedback from '../components/Feedback'
import { useRequest } from '../hooks/useRequest'
import { api } from '../services/api'
import type { Profile } from '../types'
type Status={running:boolean;installed:boolean;model:string}
export default function Settings() {
  const [profile,P]=useState<Profile>({name:'',email:''}),[status,S]=useState<Status>(),[saved,V]=useState(false)
  const {busy,error,setError,run}=useRequest()
  useEffect(()=>{api<Profile>('/settings').then(P).catch(e=>setError(e.message));api<Status>('/ai/status').then(S).catch(e=>setError(e.message))},[])
  async function save(){const r=await run(()=>api<Profile>('/settings','PUT',profile));if(r)V(true)}
  return <><PageTitle eyebrow="Workspace" title="Settings" description="Manage your local student profile and check the AI connection."/><form className="panel form-grid" onSubmit={e=>{e.preventDefault();save()}}>
    <Field label="Student name"><input required maxLength={100} value={profile.name} onChange={e=>{P({...profile,name:e.target.value});V(false)}}/></Field><Field label="Email (optional)"><input type="email" maxLength={254} value={profile.email} onChange={e=>{P({...profile,email:e.target.value});V(false)}}/></Field><div className="actions"><button disabled={busy}>{saved?'Saved':'Save profile'}</button></div></form>
    <Feedback error={error}/><section className="panel output"><h2>Local AI</h2><p>{status?status.running?(status.installed?'Ollama is running and the model is ready.':'Model missing. Run ollama pull '+status.model):'Ollama is offline. Start Ollama to use study tools.':'Checking connection…'}</p><button className="secondary" onClick={()=>run(async()=>S(await api<Status>('/ai/status')))}>Check connection</button></section></>
}
