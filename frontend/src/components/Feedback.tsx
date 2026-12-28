export default function Feedback({error,busy}:{error:string;busy?:boolean}) {
  return <>{error&&<div className="error" role="alert">{error}</div>}{busy&&<div className="loading" role="status">Working on it…</div>}</>
}
