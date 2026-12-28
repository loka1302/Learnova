import type { LucideIcon } from 'lucide-react'
export default function StatCard({icon:Icon,label,value,tone}:{icon:LucideIcon;label:string;value:string|number;tone:string}) {
  return <div className="stat-card"><span className={'icon-box '+tone}><Icon size={21}/></span><strong>{value}</strong><span>{label}</span></div>
}
