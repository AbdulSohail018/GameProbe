import React,{useEffect,useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";
type Job={id:string;scenario:string;state:string;verdict:string|null;detail:string|null;created:number};
type Sample={seq:number;seconds:number;rss_bytes:number;cpu_seconds_tree:number;processes:number};
type Evidence={scenario:string;status:string;source:string;note:string};
const fallback:Evidence[]=[
{scenario:"Private multiplayer reliability",status:"PASS",source:"https://github.com/AbdulSohail018/GameProbe/actions/runs/53241928451",note:"Concurrent clients 2/2; ordered disconnect/reconnect; impaired network clients 2/2; strict gate passed"},
{scenario:"Headless AI race",status:"PASS",source:"https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147",note:"Native completion; no physical GPU"},
{scenario:"Rendered AI race",status:"PASS",source:"https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147",note:"Software renderer"},
{scenario:"Private LAN race",status:"PASS",source:"https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147",note:"Connection and race completion verified"},
{scenario:"OpenArena server smoke",status:"PASS",source:"https://github.com/AbdulSohail018/GameProbe/actions/runs/53210424922",note:"Loopback game protocol response; not client gameplay"},
{scenario:"Luanti server smoke",status:"PASS",source:"https://github.com/AbdulSohail018/GameProbe/actions/runs/53210424922",note:"Native server startup; not client gameplay"}
];
const fmt=(n:number)=>new Intl.NumberFormat().format(n);
function App(){
 const [jobs,setJobs]=useState<Job[]>([]),[selected,setSelected]=useState<string>(""),[samples,setSamples]=useState<Sample[]>([]);
 const [token,setToken]=useState(""),[scenario,setScenario]=useState("native"),[online,setOnline]=useState(false),[writable,setWritable]=useState(false),[error,setError]=useState(""),[section,setSection]=useState("Overview");
 async function refresh(){
  try{const health=await fetch("/api/health");if(!health.ok)throw Error();const h=await health.json();if(h.status!=="ok")throw Error();
   const response=await fetch("/api/jobs");if(!response.ok)throw Error();const data=await response.json();if(!Array.isArray(data))throw Error();
   setJobs(data);setOnline(true);setWritable(Boolean(h.write_enabled));
  }catch{setOnline(false);setWritable(false)}
 }
 useEffect(()=>{void refresh();const timer=setInterval(()=>void refresh(),2500);return()=>clearInterval(timer)},[]);
 useEffect(()=>{setSamples([]);if(!selected||!online)return;
   const ws=new WebSocket((location.protocol==="https:"?"wss:":"ws:")+"//"+location.host+"/ws/jobs/"+selected);
   ws.onmessage=e=>{const d=JSON.parse(e.data);if(Array.isArray(d.samples))setSamples(old=>[...old,...d.samples]);};
   ws.onerror=()=>setError("Live stream unavailable; inspect local API.");
   return()=>ws.close();
 },[selected,online]);
 async function action(path:string,body?:object){
  setError("");try{const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-GameProbe-Token":token},body:body?JSON.stringify(body):undefined});if(!r.ok)throw Error("Request rejected ("+r.status+")");const v=await r.json();if(v.id)setSelected(v.id);await refresh()}catch(e){setError(String(e))}
 }
 const chosen=jobs.find(j=>j.id===selected);
 const maximum=Math.max(1,...samples.map(s=>s.rss_bytes/1048576));
 const points=samples.map((s,i)=>[20+i*560/Math.max(1,samples.length-1),145-125*(s.rss_bytes/1048576)/maximum].join(",")).join(" ");
 return <div className="shell"><aside><div className="brand"><span>GP</span> GameProbe <small>v2</small></div><div className="sub">QA ENGINEERING</div>{["Overview","Execution","Performance","Evidence","Coverage"].map(s=><button key={s} className={s===section?"nav active":"nav"} onClick={()=>setSection(s)}>{s}</button>)}<div className="asidefoot">Evidence-first • no fabricated benchmarks</div></aside>
 <main><header><div><p className="eyebrow">GAME QUALITY / CONTROL CENTER</p><h1>{section}</h1></div><span className="mode">{online?"Local API connected":"Read-only evidence mode"}</span></header>
 {error&&<p className="notice">{error}</p>}
 {section==="Overview"&&<><div className="metrics">{[["Verified native scenarios",fmt(fallback.length)],["Local queued",fmt(jobs.filter(j=>j.state==="QUEUED").length)],["Local completed",fmt(jobs.filter(j=>j.state==="FINISHED").length)],["Physical GPU","Not measured"]].map(([label,v])=><article key={label}><small>{label}</small><strong>{v}</strong></article>)}</div><h2>Verified native evidence</h2><div className="panel">{fallback.map(e=><div className="row" key={e.scenario}><div><b>{e.scenario}</b><p>{e.note}</p></div><a href={e.source} target="_blank" rel="noreferrer">{e.status} · source ↗</a></div>)}</div></>}
 {section==="Execution"&&<><div className="panel"><h2>Local test queue</h2><p>Only the locally configured worker can launch the permitted game executable.</p><select value={scenario} onChange={e=>setScenario(e.target.value)}><option value="native">Native AI race</option><option value="rendered">Rendered AI race</option><option value="lan">Private LAN race</option></select>{online&&writable&&<input type="password" placeholder="Operator token (local only)" value={token} onChange={e=>setToken(e.target.value)}/>}<button disabled={!online||!writable||!token} onClick={()=>void action("/api/jobs",{scenario})}>Queue test</button></div><div className="panel"><h2>Jobs</h2>{jobs.length?jobs.map(j=><div className="row" key={j.id}><div><b>{j.scenario}</b><p>{j.state} · {j.verdict??"No verdict"}</p></div><button onClick={()=>{setSelected(j.id);setSection("Performance")}}>Inspect</button>{["QUEUED","RUNNING"].includes(j.state)&&<button disabled={!token||!writable} onClick={()=>void action("/api/jobs/"+j.id+"/cancel")}>Cancel</button>}</div>):<p>No local jobs recorded.</p>}</div></>}
 {section==="Performance"&&<><div className="panel"><h2>Live process-tree resident memory</h2><select value={selected} onChange={e=>setSelected(e.target.value)}><option value="">Choose local job</option>{jobs.map(j=><option key={j.id} value={j.id}>{j.scenario} · {j.id.slice(0,8)}</option>)}</select><p>{chosen?.state??"No selection"} · {samples.length} recorded samples</p><svg viewBox="0 0 600 170" role="img" aria-label="Measured resident memory chart"><path d="M20 20V145H580" stroke="#607388" fill="none"/>{samples.length>0&&<polyline points={points} fill="none" stroke="#55d6bc" strokeWidth="3"/>}<text x="22" y="15" fill="#a0b5c8" fontSize="11">{samples.length?maximum.toFixed(1)+" MiB":"No samples"}</text></svg><p>{samples.length?("Latest RSS: "+(samples.at(-1)!.rss_bytes/1048576).toFixed(1)+" MiB"):"Run a local test to populate this chart."}</p></div><div className="notice">Physical GPU frame pacing is not available from hosted software-rendered runs.</div></>}
 {section==="Evidence"&&<div className="panel"><h2>Recorded game and UI evidence</h2><p>Verified native logs, screenshots and gameplay recording are linked from the original workflow.</p><a href="https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147">Native execution artifacts ↗</a><video controls preload="none" src="https://raw.githubusercontent.com/AbdulSohail018/GameProbe/refs/heads/media/ui-demo/docs/media/dashboard.mp4"/><p>Original Streamlit walkthrough; not a recording of this React interface.</p></div>}
 {section==="Coverage"&&<div className="panel"><h2>Original acceptance coverage</h2><p>Last independently reviewed: 7 PASS · 4 INCONCLUSIVE · 9 NOT_RUN. These counts are historical, not new execution results.</p><a href="https://github.com/AbdulSohail018/GameProbe/blob/main/docs/FUNCTIONAL_EXECUTION.md">Review case-by-case evidence ↗</a></div>}
 <footer>GameProbe • Independent QA portfolio • SuperTuxKart / OpenArena / Luanti</footer></main></div>
}
createRoot(document.getElementById("root")!).render(<App/>);
