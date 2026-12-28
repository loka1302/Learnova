import type { ReactNode } from 'react'
export function Field({label,children}:{label:string;children:ReactNode}) {return <label className="field"><span>{label}</span>{children}</label>}
export function LevelSelect({value,onChange}:{value:string;onChange:(v:string)=>void}) {
  return <Field label="Explanation level"><select value={value} onChange={e=>onChange(e.target.value)}>{['Beginner','Intermediate','Advanced'].map(x=><option key={x}>{x}</option>)}</select></Field>
}
export function PageTitle({eyebrow,title,description}:{eyebrow:string;title:string;description:string}) {
  return <header className="page-title"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></header>
}
