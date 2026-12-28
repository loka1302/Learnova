import { useState } from 'react'
import { Field, PageTitle } from '../components/Fields'
import Feedback from '../components/Feedback'
import QuizCard from '../components/QuizCard'
import { useRequest } from '../hooks/useRequest'
import { api } from '../services/api'
import type { Quiz, Attempt } from '../types'
export function Result({attempt}:{attempt:Attempt}) {
  return <section className="output"><div className="panel result-banner"><div className="eyebrow">Quiz result</div><h2>{attempt.score}%</h2><p>{attempt.correct_answers} of {attempt.total_questions} correct · {attempt.topic}</p></div>
    {attempt.data.questions.map((q,i)=><QuizCard key={i} question={q} index={i} value={null} review answer={attempt.data.answers[i]}/>)}</section>
}
export default function QuizPage() {
  const [subject,S]=useState(''),[topic,T]=useState(''),[count,C]=useState(5),[difficulty,D]=useState('Medium'),[quiz,Q]=useState<Quiz>(),[answers,A]=useState<(number|null)[]>([]),[result,R]=useState<Attempt>()
  const {busy,error,run}=useRequest()
  async function generate(){const r=await run(()=>api<Quiz>('/quiz/generate','POST',{subject,topic,count,difficulty}));if(r){Q(r);A(r.questions.map(()=>null));R(undefined)}}
  async function submit(){if(!quiz)return;const r=await run(()=>api<Attempt>('/quiz/submit','POST',{quiz_id:quiz.quiz_id,answers}));if(r){R(r);Q(undefined)}}
  return <><PageTitle eyebrow="Study tools" title="Quiz Generator" description="Practice a topic and review explanations for every answer."/><form className="panel form-grid" onSubmit={e=>{e.preventDefault();generate()}}>
    <Field label="Subject"><input required maxLength={160} value={subject} onChange={e=>S(e.target.value)}/></Field><Field label="Topic"><input required maxLength={160} value={topic} onChange={e=>T(e.target.value)}/></Field>
    <Field label="Questions"><select value={count} onChange={e=>C(Number(e.target.value))}>{[5,10,15].map(n=><option key={n}>{n}</option>)}</select></Field><Field label="Difficulty"><select value={difficulty} onChange={e=>D(e.target.value)}>{['Easy','Medium','Hard'].map(d=><option key={d}>{d}</option>)}</select></Field>
    <div className="actions"><button disabled={busy}>Generate quiz</button></div></form><Feedback error={error} busy={busy}/>
    {quiz&&<div className="output">{quiz.questions.map((q,i)=><QuizCard key={i} question={q} index={i} value={answers[i]} onChange={n=>A(old=>old.map((v,j)=>i===j?n:v))}/>)}<button disabled={busy} onClick={submit}>Submit quiz</button><p className="muted">Unanswered questions receive zero marks.</p></div>}
    {result&&<Result attempt={result}/>}</>
}
