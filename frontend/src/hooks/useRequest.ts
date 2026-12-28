import { useState } from 'react'
export function useRequest() {
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  async function run<T>(fn:()=>Promise<T>):Promise<T|undefined> {
    setBusy(true);setError('')
    try{return await fn()}catch(e){setError(e instanceof Error?e.message:'Something went wrong. Please retry.');return undefined}finally{setBusy(false)}
  }
  return {busy,error,setError,run}
}
