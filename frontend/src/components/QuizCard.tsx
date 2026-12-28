import type { Question } from '../types'
export default function QuizCard({question,index,value,onChange,review,answer}:{question:Question;index:number;value:number|null;onChange?:(n:number)=>void;review?:boolean;answer?:number|null}) {
  return <section className="panel quiz-card"><h3>{index+1}. {question.question}</h3><div className="options">{question.options.map((o,i)=><label key={i} className={'option '+(review&&i===question.correct?'correct':review&&i===answer?'incorrect':'')}><input type="radio" name={'q'+index} checked={review?answer===i:value===i} disabled={review} onChange={()=>onChange?.(i)}/>{String.fromCharCode(65+i)}. {o}</label>)}</div>{review&&<p><b>Correct answer: {String.fromCharCode(65+(question.correct??0))}</b> · {question.explanation}</p>}</section>
}
