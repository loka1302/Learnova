import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { Bot, UserRound } from 'lucide-react'
import type { MessageData } from '../types'
export function Markdown({content}:{content:string}) {
  return <div className="markdown"><ReactMarkdown components={{code({className,children,...props}) {
    const lang=/language-(\w+)/.exec(className || '')
    return lang ? <SyntaxHighlighter language={lang[1]}>{String(children).replace(/\n$/,'')}</SyntaxHighlighter> : <code className={className} {...props}>{children}</code>
  }}}>{content}</ReactMarkdown></div>
}
export default function Message({message}:{message:MessageData}) {
  return <div className={'message '+message.role}><span className="avatar">{message.role==='user'?<UserRound size={18}/>:<Bot size={18}/>}</span><div><b>{message.role==='user'?'You':'Learnova'}</b><Markdown content={message.content}/><button className="copy-message" onClick={()=>navigator.clipboard.writeText(message.content).catch(()=>{})}>Copy text</button></div></div>
}
