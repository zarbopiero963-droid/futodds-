export const INTENTS=Object.freeze([
  ["situation","Situazione"],["statistics","Statistiche"],["quotes","Quote osservate"],
  ["probability","Probabilità"],["alerts","Avvisi"],["limitations","Limiti dei dati"]
]);
const NO_FRAME="Non ci sono ancora dati da descrivere per questo istante.";
const NO_PREDICTION="Dati insufficienti per una probabilità qualificata per questo istante.";
const NO_ALERTS="Nessun avviso verificabile per questo istante.";
const clean=(value,max=160)=>typeof value==="string"?value.trim().slice(0,max):"";
const record=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const safeInt=x=>Number.isSafeInteger(x)&&x>=0;
const decimal = new Intl.NumberFormat("it-IT",{minimumFractionDigits:2,maximumFractionDigits:4});
function currentAssessment(candidate,position){
  // The trusted gateway binds an assessment to a previously revealed frame.
  // Never infer that an unbound reply corresponds to the visible playhead.
  return safeInt(position)&&record(candidate)&&candidate.position===position&&
    candidate.scope==="LIVE_ASSISTANT_READ_ONLY_REPLAY"?candidate:null;
}
export function localAssessmentURL(route,token){
  if(!/^[A-Za-z0-9._~:-]{1,120}$/.test(route.match??"")||
    !["blind","full"].includes(route.mode)||!/^[A-Za-z0-9._~-]{12,256}$/.test(token??""))return null;
  return "/api/replay/assistant?"+new URLSearchParams({match:route.match,mode:route.mode,session:token});
}
function oddsCell(value){
  return typeof value==="number"&&Number.isFinite(value)&&value>1?decimal.format(value):null;
}
function exactPercent(value){
  // Convert a closed rational/decimal string only by deterministic integer arithmetic.
  if(typeof value!=="string"||value.length>75)return null;
  let numerator,denominator;
  const fraction=/^(\d{1,35})\/(\d{1,35})$/.exec(value);
  const dec=/^([01])(?:\.(\d{1,33}))?$/.exec(value);
  if(fraction){numerator=BigInt(fraction[1]);denominator=BigInt(fraction[2]);}
  else if(dec){const digits=dec[2]??"";denominator=10n**BigInt(digits.length);
    numerator=BigInt(dec[1])*denominator+BigInt(digits||"0");}
  else return null;
  if(denominator===0n||numerator>denominator)return null;
  const cents=(numerator*10000n+denominator/2n)/denominator;
  return (cents/100n).toString()+","+(cents%100n).toString().padStart(2,"0")+"%";
}
function fact(label,value){return {label,value};}
export function assistantAnswer(intent,visible,assessment=null){
  if(!INTENTS.some(([key])=>key===intent))throw new TypeError("Unsupported assistant intent");
  if(!record(visible)||!safeInt(visible.position))return {message:NO_FRAME,facts:[]};
  const source=currentAssessment(assessment,visible.position);
  if(intent==="situation"){
    const current=[];
    const home=clean(visible.fixture?.home,90),away=clean(visible.fixture?.away,90);
    if(home&&away)current.push(fact("Incontro",home+" – "+away));
    if(Array.isArray(visible.score)&&visible.score.length===2&&visible.score.every(safeInt))
      current.push(fact("Punteggio osservato",visible.score.join(" – ")));
    const clock=clean(visible.displayClock??visible.clock,100);
    if(clock)current.push(fact("Rilevazione d’archivio",clock));
    return {message:current.length?"Questi sono i dati mostrati a questo punto del replay.":"Situazione non disponibile per questo istante.",facts:current};
  }
  if(intent==="statistics"){
    const stats=Array.isArray(visible.stats)?visible.stats.slice(0,18):[];
    const rows=stats.flatMap(x=>{
      if(!record(x)||!clean(x.label,90))return [];
      const value=typeof x.value==="number"&&Number.isFinite(x.value)?String(x.value):clean(x.value,140);
      return value?[fact(clean(x.label,90),value)]:[];
    });
    return {message:rows.length?"Valori osservati nell’archivio, senza stime.":"Statistiche non disponibili per questo istante.",facts:rows};
  }
  if(intent==="quotes"){
    const markets=Array.isArray(visible.markets)?visible.markets.slice(0,6):[];
    const rows=[];
    for(const m of markets){
      if(!record(m)||!Array.isArray(m.runners))continue;
      for(const r of m.runners.slice(0,10)){
        if(rows.length>=16||!record(r))break;
        const back=oddsCell(r.back),lay=oddsCell(r.lay);
        if(back===null&&lay===null)continue;
        const label=[clean(m.label,90),clean(r.label,90)].filter(Boolean).join(" · ");
        const parts=[back===null?null:"BACK "+back,lay===null?null:"LAY "+lay].filter(Boolean);
        if(label)rows.push(fact(label,parts.join(" · ")));
      }
    }
    return {message:rows.length?"Quote osservate nell’archivio. Non rappresentano probabilità calcolate né prezzi correnti.":"Quote non disponibili per questo istante.",facts:rows};
  }
  if(intent==="probability"){
    const p=source?.probability;
    const value=source?.status==="QUALIFIED_ARTIFACT"&&source?.pit_certified===true&&record(p)
      ?exactPercent(p.value_exact):null;
    const market=clean(p?.market,70),selection=clean(p?.selection,70);
    return value&&market&&selection&&/^[a-f0-9]{64}$/.test(source?.evidence?.current_frame_sha256??"")
      ?{message:"Valore qualificato fornito dal registro di questo istante.",facts:[fact(market+" · "+selection,value)]}
      :{message:NO_PREDICTION,facts:[]};
  }
  if(intent==="alerts"){
    const alerts=Array.isArray(source?.alerts)?source.alerts.slice(0,12):[];
    const known=Object.freeze({
      LONG_ARCHIVE_INTERVAL:"Intervallo ampio dall’ultima rilevazione disponibile",
      NO_MAPPED_ARCHIVE_QUOTES:"Quote non disponibili in questa rilevazione",
      ARCHIVED_SCORE_FIELD_CHANGED:"Registrazione del punteggio cambiata",
      ARCHIVE_MARKET_COVERAGE_CHANGED:"Mercati osservati cambiati"
    });
    // An alert must be explicitly bound to this visible ordinal, not merely a timestamp.
    const rows=alerts.flatMap(a=>record(a)&&a.position===visible.position&&
      Object.hasOwn(known,a.kind)&&/^[a-f0-9]{64}$/.test(a.evidence_sha256??"")&&
      a.evidence_sha256===source?.evidence?.current_frame_sha256
      ?[fact("Osservazione",known[a.kind])]:[]);
    return {message:rows.length?"Avvisi descrittivi riferiti all’istante mostrato.":NO_ALERTS,facts:rows};
  }
  return {message:"Le rilevazioni sono storiche. Un valore assente resta non disponibile: non viene ricostruito né trasformato in una previsione.",
    facts:[fact("Punteggio","D’archivio, non certificato in diretta"),fact("Quote","Osservate, non correnti")]};
}
export function mountAssistant({root,navigate,getFrame,getRoute,playing=()=>false,fetchAssessment=fetch}){
  let intent="situation", latest=null, task=null, seq=0, context="";
  const opened=()=>root.open===true;
  const row=()=>getFrame();
  function n(tag,txt){const el=document.createElement(tag);if(txt!==undefined)el.textContent=txt;return el}
  const group=root.querySelector("#assistant-intents"), answer=root.querySelector("#assistant-answer");
  const controls=INTENTS.map(([id,label])=>{
    const b=n("button",label);b.type="button";b.className="button";
    b.addEventListener("click",()=>setIntent(id));group.append(b);return [id,b];
  });
  function render(note=""){
    for(const [id,b] of controls)b.setAttribute("aria-pressed",String(intent===id));
    const label=INTENTS.find(([id])=>id===intent)[1];
    const value=assistantAnswer(intent,row(),latest);
    answer.replaceChildren(n("h3",label),n("p",note||value.message));
    if(note||!value.facts.length)return;
    const list=n("dl");list.className="reading-grid";
    for(const {label,value:content} of value.facts){const item=n("div");item.append(n("dt",label),n("dd",content));list.append(item);}
    answer.append(list);
  }
  function frameKey(p){return p?`${p.token}:${p.position}`:""}
  function refresh(){
    seq++;
    task?.abort();
    task=null;latest=null;
    const p=row();
    context=frameKey(p);
    if(!opened())return;
    if(!p||!["probability","alerts"].includes(intent)){render();return;}
    if(playing()){render("Metti in pausa per consultare le evidenze di un singolo istante.");return;}
    const source=localAssessmentURL(getRoute(),p.token);
    if(!source){render();return;}
    const requestId=seq, taskNow=new AbortController();
    task=taskNow;render("Controllo delle evidenze disponibili…");
    Promise.resolve().then(()=>fetchAssessment(source,{cache:"no-store",credentials:"same-origin",
      signal:taskNow.signal,headers:{Accept:"application/json"}})).then(res=>{
      if(!res.ok)throw Error("unavailable");
      return res.json();
    }).then(data=>{
      if(requestId!==seq||!opened()||frameKey(row())!==context)return;
      latest=currentAssessment(data,p.position);render();
    }).catch(()=>{
      if(requestId===seq&&opened()&&frameKey(row())===context)render();
    });
  }
  function setIntent(id){intent=id;refresh();}
  root.addEventListener("toggle",refresh);
  navigate.addEventListener("click",()=>{seq++;task?.abort();});
  return {frameChanged:refresh};
}
