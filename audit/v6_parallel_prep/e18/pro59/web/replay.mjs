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
    const paired=x.scope==="EXPLICIT_ARCHIVED_SIDES"&&Array.isArray(x.sides)&&x.sides.length===2&&x.sides.every(v=>Number.isFinite(v)&&v>=0)?x.sides:null;
    return label&&value!==null&&value!==""?[paired?{label,value,sides:paired}:{label,value}]:[];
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
  return {token,position:f.position,clock:cleanLabel(f.clock_label),displayClock:shortArchiveClock(cleanLabel(f.clock_label)),
    minute:Number.isInteger(f.source_minute)&&f.source_minute>=0&&f.source_minute<=200?f.source_minute:null,archivedQuoteEligible:!(f.terminal===true||data.terminal===true||n.terminal===true),score:scoreOf(f.score),stats,markets,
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


// Local-only deterministic calculation. The manual path does not consume replay frames.
export const PAPER_MARKETS = Object.freeze({
  MATCH_ODDS:Object.freeze({label:"1X2",outcomes:Object.freeze({HOME:"1 · Casa",DRAW:"X · Pareggio",AWAY:"2 · Ospite"})}),
  TOTAL_25:Object.freeze({label:"Over / Under 2,5 gol",outcomes:Object.freeze({OVER_25:"Over 2,5",UNDER_25:"Under 2,5"})}),
  BTTS:Object.freeze({label:"Entrambe segnano",outcomes:Object.freeze({YES:"Sì",NO:"No"})}),
});
export function observedQuoteSeries(frames, maxPosition, request) {
  if(!Array.isArray(frames)||!NONNEG(maxPosition))return [];
  const sorted=frames.filter(x=>x&&NONNEG(x.position)&&x.position<=maxPosition&&NONNEG(x.relMs))
    .sort((a,b)=>a.position-b.position);
  return sorted.map(frame=>({position:frame.position,time:frame.relMs,
        back:observedPaperQuote(frame,{...request,side:"BACK"})?.odds??null,
        lay:observedPaperQuote(frame,{...request,side:"LAY"})?.odds??null}));
}
const PAPER_KEY="matchpilot-pro-replay-paper-preferences-v1";
const PAPER_DEFAULTS=Object.freeze({market:"MATCH_ODDS",outcome:"HOME",side:"BACK",commission:"0"});
const PAPER_SCALE=10000000000n;
function paperDecimal(value,precision,maxWhole,field){
  const literal=typeof value==="string"?value.trim():"";
  const shape=new RegExp("^[0-9]{1,"+maxWhole+"}(?:[.,][0-9]{1,"+precision+"})?$");
  if(!shape.test(literal))throw new TypeError("Valore non valido: "+field+".");
  const [whole,fraction=""]=literal.replace(",",".").split(".");
  return BigInt(whole+fraction.padEnd(precision,"0"));
}
function paperMarketOutcome(market,outcome){
  return typeof market==="string"&&Object.hasOwn(PAPER_MARKETS,market)
    &&typeof outcome==="string"&&Object.hasOwn(PAPER_MARKETS[market].outcomes,outcome);
}
export function normalizePaperPreferences(raw){
  const v=record(raw)?raw:{};
  const market=typeof v.market==="string"&&Object.hasOwn(PAPER_MARKETS,v.market)?v.market:PAPER_DEFAULTS.market;
  const outcome=paperMarketOutcome(market,v.outcome)?v.outcome:Object.keys(PAPER_MARKETS[market].outcomes)[0];
  const side=["BACK","LAY"].includes(v.side)?v.side:PAPER_DEFAULTS.side;
  let commission=PAPER_DEFAULTS.commission;
  try{
    if(paperDecimal(v.commission,2,3,"commissione")<=10000n)commission=v.commission.trim();
  }catch{}
  return {market,outcome,side,commission};
}
export function virtualPaperScenario({market,outcome,side,odds,stake,commission}){
  if(!paperMarketOutcome(market,outcome)||!["BACK","LAY"].includes(side))
    throw new TypeError("Scegli un mercato, un esito e uno scenario validi.");
  const q=paperDecimal(odds,4,7,"quota");
  const st=paperDecimal(stake,2,7,"stake");
  const fee=paperDecimal(commission,2,3,"commissione");
  if(q<=10000n)throw new RangeError("La quota decimale deve essere maggiore di 1.");
  if(st<=0n)throw new RangeError("Lo stake virtuale deve essere maggiore di zero.");
  if(fee>10000n)throw new RangeError("La commissione deve essere tra 0 e 100%.");
  // Stake (cent units) × quote delta (10^-4), then carry another 10^-4
  // for exact commission. The resulting signed integer has 10 decimal places.
  const layRisk=st*(q-10000n)*10000n;
  const backRisk=st*100000000n;
  const positiveNet=g=>g>0n?g-(g/10000n)*fee:g;
  const back=side==="BACK";
  return Object.freeze({market,outcome,side,
    exposure:back?backRisk:layRisk,
    netIfOccurs:positiveNet(back?layRisk:-layRisk),
    netIfNotOccurs:positiveNet(back?-backRisk:backRisk),
    netIfVoid:0n});
}
const paperLocale=new Intl.NumberFormat("it-IT",{maximumFractionDigits:0});
export function formatPaperAmount(v){
  if(typeof v!=="bigint")throw new TypeError("Expected exact virtual amount.");
  const abs=v<0n?-v:v;
  // Half-up for display only, including losses (away from zero on ties).
  const cents=(abs+PAPER_SCALE/200n)/(PAPER_SCALE/100n);
  return (v<0n&&cents>0n?"−":v>0n&&cents>0n?"+":"")+
    paperLocale.format(cents/100n)+","+(cents%100n).toString().padStart(2,"0");
}

// Explicit presentation labels from the archive gateway. No team-name guessing,
// index-based outcomes, stale fallback, or use of the other side of a book.
const ARCHIVE_LABELS=Object.freeze({
  MATCH_ODDS:{market:["1X2"],outcomes:{HOME:["Casa","1","HOME"],DRAW:["Pareggio","X","DRAW"],AWAY:["Trasferta","Ospite","2","AWAY"]}},
  TOTAL_25:{market:["Over/Under 2,5","OVER_UNDER_25"],outcomes:{
    OVER_25:["Over 2,5","OVER_25","OVER_2_5"],UNDER_25:["Under 2,5","UNDER_25","UNDER_2_5"]}},
  BTTS:{market:["Entrambe segnano","BOTH_TEAMS_TO_SCORE"],outcomes:{YES:["Sì","YES"],NO:["No","NO"]}},
});
export function archivedWallClock(raw){
  if(typeof raw!=="string")return null;
  const m=/^(?:(\d{4})-(\d{2})-(\d{2})[T ])?(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(Z|[+-]\d{2}:\d{2})?$/.exec(raw);
  if(!m)return null;
  const [,y,mo,d,h,mi,s,f,offset]=m;
  if(+h>23||+mi>59||+s>59)return null;
  if(y){
    const leap=+y%4===0&&(+y%100!==0||+y%400===0);
    const lengths=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31];
    if(+y<1||+mo<1||+mo>12||+d<1||+d>lengths[+mo-1])return null;
  }
  if(offset&&offset!=="Z"&&(+offset.slice(1,3)>23||+offset.slice(4)>59))return null;
  const time=h+":"+mi+":"+s+(f?","+f:"");
  return (y?d+"/"+mo+"/"+y+" · ":"")+time+(offset?" · fuso riportato "+offset:" · fuso non attestato");
}
function shortArchiveClock(raw){
  const v=archivedWallClock(raw);
  if(!v)return null;
  return v.replace(/,\d{1,6}(?= · )/,"").replace(/ · fuso non attestato$/,"");
}
export function observedPaperQuote(frame,{market,outcome,side}){
  if(!paperMarketOutcome(market,outcome)||!["BACK","LAY"].includes(side)||!record(frame)
     ||!NONNEG(frame.position)||typeof frame.token!=="string"||!TOKEN.test(frame.token)
     ||frame.archivedQuoteEligible===false||!Array.isArray(frame.markets))return null;
  const clock=archivedWallClock(frame.clock);
  if(clock===null)return null;
  const cfg=ARCHIVE_LABELS[market];
  const books=frame.markets.filter(m=>record(m)&&cfg.market.includes(m.label)&&Array.isArray(m.runners));
  if(books.length!==1)return null;
  const runners=books[0].runners.filter(r=>record(r)&&cfg.outcomes[outcome].includes(r.label));
  if(runners.length!==1)return null;
  const actual=runners[0][side==="BACK"?"back":"lay"];
  if(typeof actual!=="number"||!Number.isFinite(actual)||actual<=1)return null;
  const odds=String(actual);
  try{paperDecimal(odds,4,7,"quota")}catch{return null}
  return {position:frame.position,token:frame.token,clock,odds,market,outcome,side};
}
export function compareObservedPaperScenario(opening,frame){
  if(!record(opening)||!record(opening.quote)||!record(frame)||frame.token!==opening.quote.token
      ||!NONNEG(frame.position)||frame.position<=opening.quote.position)return null;
  const currentQuote=observedPaperQuote(frame,opening.quote);
  if(currentQuote===null)return null;
  const current=virtualPaperScenario({...opening.quote,...opening.params,odds:currentQuote.odds});
  const atOpening=virtualPaperScenario({...opening.quote,...opening.params,odds:opening.quote.odds});
  return {currentQuote,current,deltaExposure:current.exposure-atOpening.exposure,
    deltaIfOccurs:current.netIfOccurs-atOpening.netIfOccurs,
    deltaIfNotOccurs:current.netIfNotOccurs-atOpening.netIfNotOccurs};
}

function mountPaperLab($,node,storage,getFrame){
  const market=$("paper-market"), outcome=$("paper-outcome"), side=$("paper-side");
  const source=$("paper-source"), sourceInfo=$("paper-source-info"), odds=$("paper-odds");
  const stake=$("paper-stake"), commission=$("paper-commission");
  const error=$("paper-error"), output=$("paper-results"), current=$("paper-current");
  const calculate=$("paper-calculate");
  const option=(value,label)=>{const x=node("option",label);x.value=value;return x};
  let saved=null,opening=null;
  try{saved=JSON.parse(storage()?.getItem(PAPER_KEY)??"null")}catch{}
  const initial=normalizePaperPreferences(saved);
  // Source choice is deliberately not restored between replays.
  source.value="manual";
  market.replaceChildren(...Object.entries(PAPER_MARKETS).map(([v,m])=>option(v,m.label)));
  market.value=initial.market;
  side.value=initial.side;
  commission.value=initial.commission;
  const replaceOutcomes=(prefer)=>{
    const entries=Object.entries(PAPER_MARKETS[market.value].outcomes);
    outcome.replaceChildren(...entries.map(([v,label])=>option(v,label)));
    outcome.value=entries.some(([v])=>v===prefer)?prefer:entries[0][0];
  };
  replaceOutcomes(initial.outcome);
  const fields=()=>({market:market.value,outcome:outcome.value,side:side.value,commission:commission.value});
  const save=()=>{
    try{storage()?.setItem(PAPER_KEY,JSON.stringify(normalizePaperPreferences(fields())))}catch{}
  };
  function hide(el){el.hidden=true;el.replaceChildren()}
  function invalidate(){
    opening=null;
    hide(output);
    hide(current);
    error.textContent="";
  }
  const oddText=q=>q.odds.replace(".",",");
  function rows(list){
    const dl=node("dl",undefined,"reading-grid");
    for(const [label,value] of list){
      const cell=node("div");cell.append(node("dt",label),node("dd",formatPaperAmount(value)+" unità"));dl.append(cell);
    }
    return dl;
  }
  function frameChanged(){
    const f=getFrame(), archive=source.value==="archive";
    odds.disabled=archive;
    if(!archive){
      calculate.disabled=false;
      sourceInfo.textContent="Quota inserita a mano, separata dai dati d’archivio.";
      return;
    }
    const candidate=observedPaperQuote(f,fields());
    calculate.disabled=candidate===null;
    sourceInfo.textContent=candidate
      ?"Quota osservata adesso: "+oddText(candidate)+" · "+candidate.clock
      :"Quota non disponibile per questo mercato, esito e lato nell’istante mostrato.";
    if(opening===null)return;
    if(!f||f.token!==opening.quote.token||f.position<opening.quote.position){invalidate();return}
    if(f.position===opening.quote.position){hide(current);return}
    const comparison=compareObservedPaperScenario(opening,f);
    current.replaceChildren(node("h3","Confronto con l’istante mostrato"));
    if(comparison===null){
      current.append(node("p","Confronto non disponibile: manca la quota esatta in questa rilevazione.","hint"));
    }else{
      const {currentQuote,deltaIfOccurs,deltaIfNotOccurs}=comparison;
      current.append(node("p","Quota osservata "+oddText(currentQuote)+" · "+currentQuote.clock,"hint"),
        rows([["Variazione del netto se l’esito si verifica",deltaIfOccurs],
              ["Variazione del netto se l’esito non si verifica",deltaIfNotOccurs]]),
        node("p","Confronto tra due aperture ipotetiche allo stesso stake, non è un’uscita né un guadagno realizzato.","hint"));
    }
    current.hidden=false;
  }
  source.addEventListener("change",()=>{invalidate();frameChanged()});
  market.addEventListener("change",()=>{replaceOutcomes("");invalidate();save();frameChanged()});
  for(const control of [outcome,side,commission]){
    control.addEventListener("input",()=>{invalidate();frameChanged()});
    control.addEventListener("change",()=>{invalidate();save();frameChanged()});
  }
  for(const control of [odds,stake])control.addEventListener("input",invalidate);
  $("paper-clear").addEventListener("click",()=>{
    odds.value="";stake.value="";invalidate();frameChanged();
    (source.value==="archive"?stake:odds).focus();
  });
  calculate.addEventListener("click",()=>{
    invalidate();
    try{
      const archive=source.value==="archive";
      const quote=archive?observedPaperQuote(getFrame(),fields()):null;
      if(archive&&quote===null)throw new RangeError("Nessuna quota corrispondente osservata in questo istante.");
      const data=virtualPaperScenario({...fields(),odds:quote?.odds??odds.value,stake:stake.value});
      const selection=PAPER_MARKETS[data.market].outcomes[data.outcome];
      output.append(node("h3",data.side+" · "+selection+" · scenario teorico"),
        node("p",quote?"Quota d’apertura osservata "+oddText(quote)+" · "+quote.clock:
                       "Quota d’apertura inserita a mano.","hint"),
        rows([[data.side==="LAY"?"Responsabilità (perdita massima)":"Stake a rischio",-data.exposure],
              ["Se l’esito scelto si verifica",data.netIfOccurs],
              ["Se l’esito scelto non si verifica",data.netIfNotOccurs],
              ["Se il mercato è annullato",data.netIfVoid]]),
        node("p","Netto arrotondato a due decimali solo per la visualizzazione.","hint"));
      output.hidden=false;
      if(quote)opening={quote,params:{stake:stake.value,commission:commission.value}};
      save();
    }catch(err){
      error.textContent=err instanceof TypeError||err instanceof RangeError?err.message:"Non è stato possibile calcolare lo scenario.";
    }
  });
  frameChanged();
  return {frameChanged};
}

if(typeof document!=="undefined"){
  const $=id=>document.getElementById(id);
  const route=getRoute(location.search);
  const chartFrames=new Map();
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
    for(const {label,value,sides} of stats){
      const slot=node("div");slot.append(node("dt",label),node("dd",display(value)));
      if(sides){
        const measures=node("div",undefined,"compare-score");
        const number=new Intl.NumberFormat("it-IT",{maximumFractionDigits:2});
        measures.append(node("strong",number.format(sides[0])),node("span"," / "),node("strong",number.format(sides[1])));
        const total=sides[0]+sides[1],bar=node("div",undefined,"stat-bars");
        if(total>0){
          const l=node("i"),r=node("i");l.style.flex=String(sides[0]);r.style.flex=String(sides[1]);bar.append(l,r);
        }
        const dd=slot.querySelector("dd");dd.replaceChildren(measures,bar);
      }
      dl.append(slot);
    }
    return dl;
  }
  function viewMarkets(markets){
    if(!markets.length)return node("p","Quote non disponibili per questo istante.");
    const wrapper=node("div");
    for(const m of markets){
      const section=node("div",undefined,"market"), table=node("table"), caption=node("caption",m.label+(m.runners.some(x=>x.back!==null&&x.lay!==null&&x.lay/x.back>=2)?" · prezzi distanti":"")),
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
  function quoteGraph(){
    if(!$("price-chart").open||!ui.frame)return;
    const plot=$("quote-chart-output"), notice=$("quote-chart-note");
    const rows=observedQuoteSeries([...chartFrames.values()],ui.frame.position,{
      market:$("paper-market").value,outcome:$("paper-outcome").value});
    const values=rows.flatMap(r=>[r.back,r.lay]).filter(x=>x!==null).map(Number);
    plot.replaceChildren();
    if(!values.length){
      notice.textContent="Nessuna quota osservata per questo esito negli istanti visitati.";return;
    }
    const start=rows[0].time,end=rows.at(-1).time,lo=Math.min(...values),hi=Math.max(...values);
    const color={back:"#79e8b3",lay:"#ffc485"};
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 640 174");
    svg.setAttribute("role","img");
    svg.setAttribute("aria-label","Prezzi BACK e LAY osservati negli istanti visitati");
    const xf=t=>36+562*((t-start)/Math.max(1,end-start));
    const yf=n=>149-118*((Math.log(n)-Math.log(lo))/Math.max(.0001,Math.log(hi)-Math.log(lo)));
    for(const side of ["back","lay"]){
      let last=null;
      for(const r of rows){
        const q=r[side];
        if(q===null){last=null;continue;}
        const x=xf(r.time),y=yf(Number(q));
        if(last&&r.position===last.position+1){
          const line=document.createElementNS(svg.namespaceURI,"line");
          for(const [key,value] of Object.entries({x1:last.x,y1:last.y,x2:x,y2:y,stroke:color[side],"stroke-width":2}))line.setAttribute(key,value);
          svg.append(line);
        }
        const circle=document.createElementNS(svg.namespaceURI,"circle");
        for(const [key,value] of Object.entries({cx:x,cy:y,r:3,fill:color[side]}))circle.setAttribute(key,value);
        const title=document.createElementNS(svg.namespaceURI,"title");
        title.textContent=side.toUpperCase()+" · "+decimal.format(Number(q));circle.append(title);svg.append(circle);
        last={x,y,position:r.position};
      }
    }
    const present=rows.at(-1);
    notice.textContent="Verde BACK · ambra LAY · scala logaritmica. I vuoti non vengono interpolati.";
    plot.append(svg,node("p",[
      present.back!==null?"BACK "+decimal.format(Number(present.back)):null,
      present.lay!==null?"LAY "+decimal.format(Number(present.lay)):null].filter(Boolean).join(" · ")||
      "Quote non disponibili in questo istante.","hint"));
  }
  function render(){
    const f=ui.frame;
    $("fixture-context").textContent=[f.fixture.competition,f.fixture.date].filter(Boolean).join(" · ");
    $("home").textContent=display(f.fixture.home);
    $("away").textContent=display(f.fixture.away);
    $("score").textContent=f.score?f.score.join(" – "):"—";
    const archiveClock=f.displayClock;
    const sourceMinute=$("source-minute");
    if(sourceMinute){sourceMinute.hidden=false;sourceMinute.textContent=f.minute===null?"Minuto non disponibile":f.minute+"′ · Replay";}
    $("event-clock").textContent=archiveClock?"Rilevazione del "+archiveClock:"Orario della rilevazione non disponibile";
    $("stats").replaceChildren(viewStats(f.stats));
    $("markets").replaceChildren(viewMarkets(f.markets));
    $("navigation-info").textContent=ui.historical?"Consultazione retrospettiva. Sei tornato a un istante precedente.":
      route.mode==="blind"?"Riproduzione a scatti sulle rilevazioni disponibili, senza riportare sviluppi successivi.":
      "Riproduzione a scatti sulle rilevazioni disponibili.";
    $("replay-content").hidden=false;
    assistant.frameChanged();
    paperLab.frameChanged();
    chartFrames.set(f.position,f);
    if(chartFrames.size>256)chartFrames.delete(chartFrames.keys().next().value);
    quoteGraph();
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
  const paperLab=mountPaperLab($,node,()=>globalThis.localStorage,()=>ui.frame);
  $("price-chart").addEventListener("toggle",quoteGraph);
  for(const id of ["paper-market","paper-outcome"])$(id).addEventListener("change",quoteGraph);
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
