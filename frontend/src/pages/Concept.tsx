import { useState } from 'react'
import { Field, LevelSelect, PageTitle } from '../components/Fields'
import Feedback from '../components/Feedback'
import { Markdown } from '../components/Message'
import { useRequest } from '../hooks/useRequest'
import { api } from '../services/api'
export default function Concept() {
  const [subject,S]=useState(''),[topic,T]=useState(''),[level,L]=useState('Beginner'),[comparison,C]=useState(''),[follow,F]=useState(''),[content,O]=useState('')
  const {busy,error,run}=useRequest()
  async function submit(){const r=await run(()=>api<{content:string}>('/concept/explain','POST',{subject,topic,level,comparison,follow_up:follow}));if(r)O(r.content)}
  return <><PageTitle eyebrow="Study tools" title="Concept Explainer" description="Break down an academic topic with examples and clear steps."/><form className="panel form-grid" onSubmit={e=>{e.preventDefault();submit()}}>
    <Field label="Subject"><input required maxLength={160} value={subject} onChange={e=>S(e.target.value)} placeholder="e.g. Database Management"/></Field><Field label="Topic"><input required maxLength={160} value={topic} onChange={e=>T(e.target.value)} placeholder="e.g. Normalization"/></Field><LevelSelect value={level} onChange={L}/>
    <Field label="Compare with (optional)"><input maxLength={160} value={comparison} onChange={e=>C(e.target.value)}/></Field><Field label="Additional question (optional)"><input maxLength={2000} value={follow} onChange={e=>F(e.target.value)}/></Field><div className="actions"><button disabled={busy}>Explain concept</button></div></form>
    <Feedback error={error} busy={busy}/>{content&&<section className="panel output"><h2>Explanation</h2><Markdown content={content}/></section>}</>
}
