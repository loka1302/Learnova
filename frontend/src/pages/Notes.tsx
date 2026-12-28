import { useState } from 'react'
import { Field, LevelSelect, PageTitle } from '../components/Fields'
import Feedback from '../components/Feedback'
import { Markdown } from '../components/Message'
import { useRequest } from '../hooks/useRequest'
import { api } from '../services/api'
const formats=['Short Notes','Detailed Notes','Examination-Oriented Notes','Important Points','Definitions and Examples']
export default function Notes() {
  const [subject,S]=useState(''),[topic,T]=useState(''),[level,L]=useState('Beginner'),[format,F]=useState(formats[0]),[content,O]=useState(''),[saved,V]=useState(false)
  const {busy,error,run}=useRequest()
  async function generate(){const r=await run(()=>api<{content:string}>('/notes/generate','POST',{subject,topic,level,format}));if(r){O(r.content);V(false)}}
  async function save(){const r=await run(()=>api('/notes','POST',{subject,topic,format,content}));if(r)V(true)}
  return <><PageTitle eyebrow="Study tools" title="Notes Generator" description="Create structured notes for revision and save them to your library."/><form className="panel form-grid" onSubmit={e=>{e.preventDefault();generate()}}>
    <Field label="Subject"><input required maxLength={160} value={subject} onChange={e=>{S(e.target.value);O('')}} placeholder="e.g. Operating Systems"/></Field><Field label="Topic"><input required maxLength={160} value={topic} onChange={e=>{T(e.target.value);O('')}} placeholder="e.g. Process Management"/></Field>
    <Field label="Notes format"><select value={format} onChange={e=>{F(e.target.value);O('')}}>{formats.map(f=><option key={f}>{f}</option>)}</select></Field><LevelSelect value={level} onChange={L}/><div className="actions"><button disabled={busy}>Generate notes</button></div></form>
    <Feedback error={error} busy={busy}/>{content&&<section className="panel output"><h2>{topic}</h2><Markdown content={content}/><div className="actions"><button disabled={busy||saved} onClick={save}>{saved?'Saved':'Save notes'}</button><button className="secondary" disabled={busy} onClick={generate}>Regenerate</button></div></section>}</>
}
