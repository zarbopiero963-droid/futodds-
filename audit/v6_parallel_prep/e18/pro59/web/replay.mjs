import {mountAssistant} from "./replay_assistant.mjs";
export const SPEEDS = Object.freeze([1, 2, 5, 10, 30, 60]);
const MATCH = /^[A-Za-z0-9._~:-]{1,120}$/;
const TOKEN = /^[A-Za-z0-9._~-]{12,256}$/;
const NONNEG = x => Number.isSafeInteger(x) && x >= 0;
const record = x => x !== null && typeof x === "object" && !Array.isArray(x);
const text = (x, max = 140) => typeof x === "string" && x.trim() ? x.trim().slice(0, max) : "";
const MIDPLAY_ONLY = /(?:\b(ft|full[- ]?time|finale|settled|finita|terminata|conclusa)\b)/i;
const positionError = () => new TypeError("Invalid visible replay position");
const GOALS = x => Number.isSafeInteger(x) && x >= 0 && x <= 100;
export function getRoute(raw){
  const search = new URLSearchParams(raw);
  const match=search.get("match");
  return {match:typeof match==="string"&&MATCH.test(match)?match:null,
    mode:search.get("mode")==="full"?"full":"blind",archiveDate:search.get("data"),archiveId:search.get("partita")};
}
export function frameQuery(route,action,position,session,highWater){
  if(!route.match||!MATCH.test(route.match)||!["blind","full"].includes(route.mode)||
     !["start","prev","next","seek"].includes(action))throw positionError();
  const args=new URLSearchParams({match:route.match,mode:route.mode,action});
  if(action==="start"){
    if(session!==null||position!==null)throw positionError();
    return args;
  }
  if(typeof session!=="string"||!TOKEN.test(session))throw positionError();
  args.set("session",session);
  if(action==="seek"){
    if(!NONNEG(position)||(route.mode==="blind"&&(!NONNEG(highWater)||position>highWater)))throw positionError();
    args.set("position",String(position));
  }else if(position!==null)throw positionError();
  return args;
}
const scoreOf = x => record(x)&&GOALS(x.home)&&GOALS(x.away)?[x.home,x.away]:null;
const oddsOf = x => {const o=record(x)?x.odds:x;return typeof o==="number"&&Number.isFinite(o)&&o>1?o:null};
export function visibleFrame(data, mode, action, previous, session, target){
  if(!record(data)||data.status!=="OK"||!record(data.frame)||!record(data.fixture))throw positionError();
  const f=data.frame, n=record(data.navigation)?data.navigation:{};
  const next=action==="start"?0:action==="next"?previous+1:action==="prev"?previous-1:target;
  const token=data.session??session;
  // A verified one-frame transport must not concatenate or advance more than one observation.
  if(!NONNEG(f.position)||!NONNEG(next)||f.position!==next||typeof token!=="string"||!TOKEN.test(token)||
     (session!==null&&token!==session))throw positionError();
  if(mode==="blind"&&(f.terminal===true||data.terminal===true||n.terminal===true))throw positionError();
  const cleanLabel=x=>{
    const v=text(x,100);
    return mode==="blind"&&MIDPLAY_ONLY.test(v)?"":v;
  };
  const cues=Array.isArray(f.stats)?f.stats.slice(0,80):[];
  const odds=Array.isArray(f.markets)?f.markets.slice(0,18):[];
  const stats=cues.flatMap(x=>{
    if(!record(x))return [];
    const label=cleanLabel(x.label);
    const value=typeof x.value==="number"&&Number.isFinite(x.value)?x.value:
      typeof x.value==="string"?cleanLabel(x.value):null;
    return label&&value!==null&&value!==""?[{label,value}]:[];
  });
  const markets=odds.flatMap(m=>{
    if(!record(m)||!Array.isArray(m.runners))return [];
    const label=cleanLabel(m.label);
    if(!label)return [];
    const runners=m.runners.slice(0,20).flatMap(r=>{
      if(!record(r))return [];
      const label=cleanLabel(r.label),back=oddsOf(r.back),lay=oddsOf(r.lay);
      return label&&(back!==null||lay!==null)?[{label,back,lay}]:[];
    });
    return runners.length?[{label,runners}]:[];
  });
  return {token,position:f.position,clock:cleanLabel(f.clock_label),score:scoreOf(f.score),stats,markets,
    fixture:{home:text(data.fixture.home,90),away:text(data.fixture.away,90),
      competition:text(data.fixture.competition??data.fixture.league,110),date:text(data.fixture.date,28)},
    relMs:NONNEG(f.rel_ms)?f.rel_ms:null, canPrev:f.position>0&&n.can_prev!==false,
    canNext:mode==="blind"?true:n.can_next!==false,
    fullMax:mode==="full"&&NONNEG(n.max_position)&&n.max_position>=f.position?n.max_position:null,
    retrospective:n.retrospective===true||data.retrospective===true};
}
export function stepDelay(speed,current,previous){
  if(!SPEEDS.includes(speed))throw new TypeError("Invalid replay speed");
  // Completed capture delta only; never peek at the next clock in blind mode.
  const delta=NONNEG(current)&&NONNEG(previous)&&current>previous?current-previous:1200;
  return Math.round(Math.max(16,Math.min(2147483647,delta/speed)));
}

if(typeof document!=="undefined"){
  const $=id=>document.getElementById(id);
  const route=getRoute(location.search);
  const ui={frame:null,high:-1,token:null,playing:false,timer:null,pending:false,exhausted:false,historical:false,previousMs:null};
  const assistant=mountAssistant({root:$("assistant"),navigate:$("archive-link"),getFrame:()=>ui.frame,getRoute:()=>route,playing:()=>ui.playing});
  const decimal=new Intl.NumberFormat("it-IT",{minimumFractionDigits:2,maximumFractionDigits:4});
  const localMsg=(value)=>{$("replay-message").hidden=!value;$("replay-message").textContent=value};
  const display=(v)=>v===null||v===undefined||v===""?"—":String(v);
  function node(tag,value,cls){
    const div=document.createElement(tag);
    if(value!==undefined)div.textContent=value;
    if(cls)div.className=cls;
    return div;
  }
  function setup(){
    let preferred=1;
    try{const x=Number(localStorage.getItem("matchpilot-pro-replay-speed"));if(SPEEDS.includes(x))preferred=x}catch{}
    for(const n of SPEEDS){
      const o=node("option",n+"×");o.value=String(n);$("speed").append(o);
    }
    $("speed").value=String(preferred);
    if(route.mode==="full")$("blind-badge").textContent="Vista completa";
    if(/^\d{4}-\d{2}-\d{2}$/.test(route.archiveDate??"")){
      const s=new URLSearchParams({data:route.archiveDate});
      if(/^\d{1,14}$/.test(route.archiveId??""))s.set("partita",route.archiveId);
      $("archive-link").href="/#"+s;
    }
  }
  function viewStats(stats){
    if(!stats.length)return node("p","Statistiche non disponibili per questo istante.");
    const dl=node("dl",undefined,"reading-grid");
    for(const {label,value} of stats){
      const slot=node("div");slot.append(node("dt",label),node("dd",display(value)));dl.append(slot);
    }
    return dl;
  }
  function viewMarkets(markets){
    if(!markets.length)return node("p","Quote non disponibili per questo istante.");
    const wrapper=node("div");
    for(const m of markets){
      const section=node("div",undefined,"market"), table=node("table"), caption=node("caption",m.label),
        head=node("thead"), row=node("tr"), body=node("tbody");
      for(const field of ["Esito","BACK","LAY"]){const th=node("th",field);th.scope="col";row.append(th)}
      head.append(row);
      for(const {label,back,lay} of m.runners){
        const tr=node("tr");
        const th=node("th",label);th.scope="row";tr.append(th,
          node("td",back===null?"—":decimal.format(back)),node("td",lay===null?"—":decimal.format(lay)));
        body.append(tr);
      }
      table.append(caption,head,body);section.append(table);wrapper.append(section);
    }
    return wrapper;
  }
  function buttons(){
    const f=ui.frame, max=route.mode==="blind"?ui.high:f?.fullMax??ui.high;
    $("start").disabled=!f||f.position===0||ui.pending;
    $("prev").disabled=!f||!f.canPrev||ui.pending;
    $("next").disabled=!f||!f.canNext||ui.pending||ui.exhausted;
    $("play").disabled=!ui.playing&&(!f||!f.canNext||ui.pending||ui.exhausted);
    $("play").textContent=ui.playing?"⏸ Pausa":"▶ Riproduci";
    $("play").setAttribute("aria-pressed",String(ui.playing));
    $("seek-row").hidden=!f||max<=0;
    $("seek-label").textContent=route.mode==="blind"?"Rivedi un istante già mostrato":"Vai a un istante";
    if(f){
      $("seek").max=String(Math.max(0,max));
      $("seek").value=String(f.position);
      $("seek").setAttribute("aria-valuetext",f.clock||("Istante "+String(f.position+1)));
    }
    $("seek").disabled=ui.pending;
  }
  function render(){
    const f=ui.frame;
    $("fixture-context").textContent=[f.fixture.competition,f.fixture.date].filter(Boolean).join(" · ");
    $("home").textContent=display(f.fixture.home);
    $("away").textContent=display(f.fixture.away);
    $("score").textContent=f.score?f.score.join(" – "):"—";
    $("event-clock").textContent=f.clock?"Rilevazione d’archivio · "+f.clock:"Orario della rilevazione non disponibile";
    $("stats").replaceChildren(viewStats(f.stats));
    $("markets").replaceChildren(viewMarkets(f.markets));
    $("navigation-info").textContent=ui.historical?"Consultazione retrospettiva. Sei tornato a un istante precedente.":
      route.mode==="blind"?"Riproduzione a scatti sulle rilevazioni disponibili, senza riportare sviluppi successivi.":
      "Riproduzione a scatti sulle rilevazioni disponibili.";
    $("replay-content").hidden=false;
    assistant.frameChanged();
    buttons();
  }
  function stop(){
    const wasPlaying=ui.playing;
    ui.playing=false;
    if(ui.timer!==null)clearTimeout(ui.timer);
    ui.timer=null;
    buttons();
    if(wasPlaying)assistant.frameChanged();
  }
  function tick(){
    if(!ui.playing||ui.pending||!ui.frame)return;
    const delay=stepDelay(Number($("speed").value),ui.frame.relMs,ui.previousMs);
    ui.timer=setTimeout(async()=>{
      ui.timer=null;
      if(ui.playing)await move("next");
      if(ui.playing)tick();
    },delay);
  }
  async function move(action,target=null){
    if(ui.pending)return;
    const prior=ui.frame?.position??-1;
    if(action==="seek"&&target===prior)return;
    if(action==="next"&&(ui.exhausted||ui.frame?.canNext===false))return;
    if(action==="prev"&&!ui.frame?.canPrev)return;
    ui.pending=true;
    buttons();
    try{
      const args=frameQuery(route,action,target,ui.token,ui.high);
      const res=await fetch("/api/replay/frame?"+args,{cache:"no-store",credentials:"same-origin",headers:{Accept:"application/json"}});
      if(!res.ok)throw positionError();
      const f=visibleFrame(await res.json(),route.mode,action,prior,ui.token,target);
      ui.previousMs=ui.frame?.relMs??null;
      ui.historical=ui.historical||f.retrospective||f.position<prior;
      ui.token=f.token;
      ui.frame=f;
      ui.high=Math.max(ui.high,f.position);
      ui.exhausted=false;
      localMsg("");
      render();
      if(!f.canNext)stop();
    }catch{
      if(action==="next")ui.exhausted=true;
      stop();
      localMsg(ui.frame?"Istante richiesto non disponibile.":"Replay non disponibile per questa partita.");
    }finally{
      ui.pending=false;
      buttons();
    }
  }
  setup();
  $("play").addEventListener("click",()=>{
    if(ui.playing){stop();return}
    if(!ui.frame||ui.pending||ui.exhausted||!ui.frame.canNext)return;
    ui.playing=true;buttons();assistant.frameChanged();tick();
  });
  $("prev").addEventListener("click",()=>{stop();move("prev")});
  $("next").addEventListener("click",()=>{stop();move("next")});
  $("start").addEventListener("click",()=>{stop();move("seek",0)});
  $("seek").addEventListener("change",()=>{stop();move("seek",Number($("seek").value))});
  $("speed").addEventListener("change",()=>{
    const speed=Number($("speed").value);
    if(!SPEEDS.includes(speed)){$("speed").value="1";return}
    try{localStorage.setItem("matchpilot-pro-replay-speed",String(speed))}catch{}
    if(ui.playing&&ui.timer!==null){clearTimeout(ui.timer);ui.timer=null;tick()}
  });
  window.addEventListener("pagehide",stop);
  if(route.match)move("start");
  else localMsg("Apri il replay da una partita con rilevazioni disponibili.");
}
