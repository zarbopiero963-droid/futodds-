import {todayRome,validDay,shift,shiftMonth,prettyDay,route,makeHref,isId,clock,csvRows,archivedScore,archivedOdds,archivedStatus,dateWindow,archiveParams} from "./ui.mjs";
const $=id=>document.getElementById(id);
const form=$("filters"), dayInput=$("day"), rangeForm=$("range");
const state={day:todayRome(), end:null, first:null, last:null, month:null, rows:[], groups:[], page:1,total:0,
  favoritesOnly:false, listTask:null, detailTask:null, monthTask:null, listKey:null, scroll:0, facets:null};
let favorites;
try{const data=JSON.parse(localStorage.getItem("matchpilot-pro-favorites-v1") || "[]");
  favorites=new Set(Array.isArray(data)?data.filter(isId).map(String):[]);
}catch{favorites=new Set()}
const TABS=[
  ["overview","Panoramica"],["quotes","Quote"],["exchange","Exchange"],["probabilities","Probabilità"],
  ["predictions","Pronostici"],["exact","Risultati esatti"],["stats","Statistiche"],
  ["advanced","Statistiche avanzate"],["indicators","Indicatori"],["h2h","H2H"],["form","Forma recente"],
  ["standings","Classifica"],["league","Campionato"],["live","LIVE"],["charts","Grafici"],
  ["past","Storico pronostici"]
];
const nonempty=v=>typeof v==="string"&&v.trim()?v:"—";
function el(tag,props={},...kids){
  const n=document.createElement(tag);
  for(const [k,v] of Object.entries(props)){
    if(v===null||v===undefined)continue;
    if(k==="class")n.className=v;
    else if(k==="text")n.textContent=v;
    else n.setAttribute(k,String(v));
  }
  for(const child of kids.flat())if(child!==null&&child!==undefined)n.append(child);
  return n;
}
async function request(path, signal) {
  const res=await fetch(path,{credentials:"same-origin",cache:"no-store",signal,headers:{Accept:"application/json"}});
  if(!res.ok)throw Error("unavailable");
  return res.json();
}
function rowsOf(payload){return Array.isArray(payload?.rows)?payload.rows.filter(x=>x&&isId(x.row_id)):[]}
const calendarHref=()=>makeHref(state.day,null,state.end);
const matchHref=(id)=>makeHref(state.day,id,state.end);
const dateTitle=()=>state.end?prettyDay(state.day)+" → "+prettyDay(state.end):prettyDay(state.day);
function setDay(day,end=null) {
  if(!validDay(day))return;
  const href=makeHref(day,null,end);
  state.scroll=0;
  if(location.hash===href){showRoute();return}
  location.hash=href;
}
function listKey(filters){return JSON.stringify([state.day,state.end,String(filters)]);}
function restoreListScroll(){
  requestAnimationFrame(()=>requestAnimationFrame(()=>{
    if(!$("dashboard").hidden)window.scrollTo(0,state.scroll);
  }));
}
function populateStatus(options){
  const box=form.elements.status, selected=box.value;
  const values=Array.from(new Set([...options,selected].filter(x=>typeof x==="string"&&x)));
  box.replaceChildren(decorateOption("","Tutti"),...values.sort().map(x=>decorateOption(x,archivedStatus(x))));
  box.value=selected;
}
function archiveEmpty(){
  return state.first&&(state.end??state.day)<state.first || state.last&&state.day>state.last
    ? "Non ci sono partite d’archivio nel periodo selezionato."
    : "Nessuna partita disponibile per i filtri selezionati.";
}
function decorateOption(value,label){return el("option",{value,text:label});}
function updateSelect(name,values,title){
  const box=form.elements[name], selected=box.value;
  box.replaceChildren(decorateOption("",title),...Array.from(new Set([...values,selected].filter(Boolean)))
    .sort((a,b)=>a.localeCompare(b,"it")).map(x=>decorateOption(x,x)));
  box.value=selected;
}
function syncSelectors(){
  const countries=state.groups.map(g=>g.country).filter(x=>typeof x==="string");
  const leagues=state.groups.filter(g=>!form.elements.country.value||g.country===form.elements.country.value)
    .map(g=>g.league).filter(x=>typeof x==="string");
  updateSelect("country",countries,"Tutte");
  updateSelect("league",leagues,"Tutti");
}
function syncArchiveFilters(facets){
  const list=(a,b,fallback)=>Array.isArray(a)?a:Array.isArray(b)?b:fallback;
  const seasons=list(facets?.seasons,facets?.season,state.rows.map(r=>r.season)).filter(x=>typeof x==="string");
  const statuses=list(facets?.statuses,facets?.status,state.rows.map(r=>r.archived_status));
  updateSelect("season",seasons,"Tutte");
  populateStatus(["FT","NS","PST","CANC","SUSP",...statuses]);
}
function getFilters(){
  const p=new URLSearchParams();
  for(const [k,v] of new FormData(form))if(String(v).trim())p.set(k,String(v).trim());
  if(p.has("hour_from")&&p.has("hour_to")&&Number(p.get("hour_from"))>Number(p.get("hour_to"))){
    throw Error("ora");
  }
  return p;
}
async function loadDay(append=false) {
  let filters;
  try {filters=getFilters()} catch {
    $("status").textContent="La fine della fascia oraria deve essere dopo l’inizio.";return;
  }
  const task=new AbortController();
  state.listTask?.abort();state.listTask=task;
  const day=state.day, end=state.end, key=listKey(filters), page=append?state.page+1:1;
  if(append&&state.listKey!==key)return;
  if(!append){state.listKey=null;state.rows=[];state.page=1;state.total=0;paintList()}
  $("status").textContent="Caricamento delle partite…";
  $("more").disabled=true;
  const params=archiveParams(day,end,filters,page);
  const activeFilters=filters.size>0;
  try{
    const payload=await request("/api/matches?"+params,task.signal);
    if(task.signal.aborted||state.day!==day||state.end!==end)return;
    const rows=rowsOf(payload);
    if(!Array.isArray(payload?.rows))throw Error("invalid");
    state.page=page;state.rows=append?[...state.rows,...rows]:rows;
    state.total=Number.isSafeInteger(payload.total)&&payload.total>=rows.length?payload.total:state.rows.length;
    if(!append&&(!activeFilters||!state.groups.length)){
      state.groups=Array.isArray(payload.groups)?payload.groups.filter(g=>g&&typeof g==="object"):[];
      syncSelectors();
      syncArchiveFilters(payload.facets??state.facets);
    }
    state.listKey=key;
    paintList();
  } catch(e) {
    if(task.signal.aborted)return;
    $("status").textContent="Dati non disponibili. Riprova tra poco.";
    if(!append)$("matches").replaceChildren();
  }finally{if(!task.signal.aborted)$("more").disabled=false}
}
function favoriteButton(id){
  const key=String(id), selected=favorites.has(key);
  const b=el("button",{type:"button",class:"fav-icon","aria-pressed":selected,
    "aria-label":selected?"Rimuovi dai preferiti":"Aggiungi ai preferiti",text:selected?"★":"☆"});
  b.addEventListener("click",()=>{
    if(favorites.has(key)) favorites.delete(key); else favorites.add(key);
    try{localStorage.setItem("matchpilot-pro-favorites-v1",JSON.stringify([...favorites]))}catch{}
    paintList();
    const next=favorites.has(key);
    b.textContent=next?"★":"☆";
    b.setAttribute("aria-pressed",next);
    b.setAttribute("aria-label",next?"Rimuovi dai preferiti":"Aggiungi ai preferiti");
  });
  return b;
}
function visibleRows(){return state.favoritesOnly?state.rows.filter(r=>favorites.has(String(r.row_id))):state.rows}
function paintList(){
  const rows=visibleRows(), groups=new Map();
  for(const r of rows){
    const c=nonempty(r.country), l=nonempty(r.league), date=validDay(r.date)?r.date:state.day;
    const key=JSON.stringify([date,c,l]);
    if(!groups.has(key))groups.set(key,[date,c,l,[]]);
    groups.get(key)[3].push(r);
  }
  const ordered=[...groups.values()].sort((a,b)=>a[0].localeCompare(b[0])||a[1].localeCompare(b[1],"it")||a[2].localeCompare(b[2],"it"));
  $("matches").replaceChildren(...ordered.map(([date,country,league,matches])=>{
    const area=el("section",{class:"panel matches-section"},el("h3",{text:country+" "},el("span",{text:league}),
      state.end?el("time",{datetime:date,text:prettyDay(date)}):null));
    for(const r of matches){
      const score=archivedScore(r), status=archivedStatus(r.archived_status);
      area.append(el("div",{class:"match-row"},el("a",{class:"match-link",href:matchHref(r.row_id)},
        el("time",{class:"match-clock",text:clock(r.kickoff_local)}),
        el("span",{class:"match-names"},el("span",{text:nonempty(r.home)}),el("span",{text:nonempty(r.away)})),
        el("span",{class:"match-marker"},score?el("strong",{text:score,"aria-label":"Risultato d’archivio "+score,title:"Risultato d’archivio"}):
          r.archived_status?el("small",{text:status}):null,
          el("span",{class:"chevron","aria-hidden":"true",text:"›"}))),favoriteButton(r.row_id)));
    }
    return area;
  }));
  $("list-title").textContent=dateTitle();
  $("status").textContent=rows.length?(state.favoritesOnly ? `${rows.length} preferiti visualizzati` :
    state.total>rows.length?`${rows.length} di ${state.total} partite`:
    rows.length===1?"1 partita":`${rows.length} partite`)
    :(state.favoritesOnly?"Nessun preferito nelle partite caricate.":archiveEmpty());
  $("more").hidden=state.rows.length>=state.total;
  for(const id of ["csv","json"])$(id).disabled=!rows.length;
}
async function paintMonth(month){
  if(!validDay(month+"-01"))return;
  state.month=month;
  $("month-label").textContent=new Intl.DateTimeFormat("it-IT",{month:"long",year:"numeric",timeZone:"UTC"})
    .format(new Date(month+"-01T12:00:00Z"));
  const task=new AbortController();state.monthTask?.abort();state.monthTask=task;
  const target=$("calendar-grid");target.replaceChildren();
  const weekdays=["Lun","Mar","Mer","Gio","Ven","Sab","Dom"];
  const start=new Date(month+"-01T12:00:00Z"), indent=(start.getUTCDay()+6)%7;
  const totalDays=new Date(Date.UTC(start.getUTCFullYear(),start.getUTCMonth()+1,0)).getUTCDate();
  let counts;
  try{
    const data=await request("/api/calendar?"+new URLSearchParams({month}),task.signal);
    counts=new Map((Array.isArray(data?.days)?data.days:[]).filter(d=>d&&validDay(d.date)&&Number.isSafeInteger(d.total))
      .map(d=>[d.date,d.total]));
  }catch{if(task.signal.aborted)return;counts=null}
  if(task.signal.aborted)return;
  target.append(...weekdays.map(x=>el("span",{class:"weekday",text:x})));
  for(let i=0;i<indent;i++)target.append(el("span",{"aria-hidden":"true"}));
  for(let i=1;i<=totalDays;i++){
    const date=month+"-"+String(i).padStart(2,"0"), n=counts?.get(date)??0;
    const b=el("button",{type:"button",class:"button calendar-day"+(date===state.day?" current":""),
      "aria-label":prettyDay(date)+(n? `, ${n} partite`:""),text:i});
    if(n)b.append(el("span",{text:String(n)}));
    b.addEventListener("click",()=>setDay(date));target.append(b);
  }
}
function facts(pairs){
  return el("dl",{class:"facts"},...pairs.map(([label,value])=>el("div",{},el("dt",{text:label}),
    el("dd",{text:value??"—"}))));
}
const unavailable=()=>el("p",{text:"Dati non disponibili."});
function describe(row){
  const d=row.outcome?.descriptive;
  if(!d||typeof d!=="object")return unavailable();
  const picks={HOME:"Vittoria casa",AWAY:"Vittoria trasferta",DRAW:"Pareggio"};
  const bin=v=>typeof v==="boolean"?(v?"Sì":"No"):null;
  const number=v=>typeof v==="number"&&Number.isFinite(v)?v:null;
  return facts([["Gol totali",number(d.total_goals)],["Differenza reti casa",number(d.home_goal_difference)],
    ["Esito 1X2",Object.hasOwn(picks,d.observed_1x2)?picks[d.observed_1x2]:null],
    ["Entrambe segnano",bin(d.observed_btts)],["Oltre 2,5 gol",bin(d.observed_over_2_5)]]);
}
async function loadHistory(row, kind, panel, signal){
  try{
    const h=await request("/api/matches/"+String(row.row_id)+"/"+kind,signal);
    if(signal.aborted||!panel.isConnected)return;
    const rows=rowsOf(h);
    if(!rows.length){panel.append(el("p",{text:"Storico non disponibile per queste squadre."}));return}
    if(h.status==="SCOPED_ARCHIVE_LABEL_MATCH")panel.append(el("p",{text:
      "Incontri precedenti con gli stessi nomi di squadra, nella stessa competizione e stagione."}));
    const list=el("div");
    for(const r of rows)list.append(el("a",{class:"history-link",href:matchHref(r.row_id)},
      el("span",{text:`${prettyDay(r.date)} · ${nonempty(r.home)} – ${nonempty(r.away)}`}),
      archivedScore(r)?el("strong",{text:archivedScore(r),title:"Risultato d’archivio"}):null));
    panel.append(list);
  }catch{if(!signal.aborted&&panel.isConnected)panel.append(unavailable())}
}
function paintDetail(row){
  const detail=$("detail");
  const title=el("h1",{tabindex:"-1"},el("span",{text:nonempty(row.home)}),el("span",{class:"versus",text:"–"}),
    el("span",{text:nonempty(row.away)}));
  const score=archivedScore(row);
  const hero=el("div",{class:"panel detail-hero"},el("p",{class:"kicker",text:"Scheda partita"}),title,
    el("p",{class:"fixture-context"},el("span",{text:nonempty(row.country)+" · "+nonempty(row.league)}),
      el("time",{text:prettyDay(row.date)+" · "+clock(row.kickoff_local)})),
    score?el("span",{class:"hero-score",text:"Risultato d’archivio · "+score}):
      row.archived_status?el("span",{class:"hero-status",text:archivedStatus(row.archived_status)}):null);
  const nav=el("div",{class:"tabs",role:"tablist","aria-label":"Informazioni partita"});
  const panel=el("div",{class:"panel tab-panel",role:"tabpanel",tabindex:"0",id:"match-tab-panel"});
  const mobileSelect=el("select",{id:"section-list","aria-controls":"match-tab-panel"},...TABS.map(([k,label],i)=>decorateOption(String(i),label)));
  const mobileNav=el("label",{class:"mobile-tabs",for:"section-list"},"Sezione della partita",mobileSelect);
  mobileSelect.addEventListener("change",()=>select(Number(mobileSelect.value)));
  const buttons=[];
  let historyTask=null;
  function select(index, focus=false){
    historyTask?.abort();
    const [key,label]=TABS[index];
    for(const [i,b] of buttons.entries()){b.setAttribute("aria-selected",i===index);b.tabIndex=i===index?0:-1}
    mobileSelect.value=String(index);
    panel.replaceChildren(el("h2",{id:"active-section-title",text:label}));
    panel.setAttribute("aria-labelledby","active-section-title");
    if(key==="overview"){
      panel.append(facts([["Nazione",row.country],["Campionato",row.league],["Stagione",row.season],
        ["Data e ora",prettyDay(row.date)+" · "+clock(row.kickoff_local)],["Risultato finale d’archivio",score]]));
      if(!score)panel.append(unavailable());
    }else if(key==="quotes"){
      const odds=archivedOdds(row);
      if(odds.some(x=>x!==null)){
        panel.append(el("p",{text:"Quote 1X2 presenti nell’archivio. Non sono quotazioni attuali né pronostici."}));
        panel.append(facts(["1 · Casa","X · Pareggio","2 · Trasferta"].map((x,i)=>[x,
          odds[i]===null?null:new Intl.NumberFormat("it-IT",{minimumFractionDigits:2,maximumFractionDigits:4}).format(odds[i])])));
      }else panel.append(unavailable());
    }else if(key==="stats"){panel.append(describe(row))}
    else if(["h2h","form"].includes(key)){historyTask=new AbortController();loadHistory(row,key,panel,historyTask.signal)}
    else if(key==="league"){
      panel.append(facts([["Nazione",row.country],["Competizione",row.league],["Stagione",row.season]]));
      if(row.league&&row.date){
        const calendar=el("a",{class:"button",href:makeHref(row.date),text:"Partite del campionato nello stesso giorno"});
        calendar.addEventListener("click",()=>{updateSelect("country",[row.country],"Tutte");form.elements.country.value=row.country;
          updateSelect("league",[row.league],"Tutti");form.elements.league.value=row.league;});
        panel.append(calendar);
      }
    }else{panel.append(unavailable())}
    if(focus)buttons[index].focus();
  }
  for(const [i,[key,label]] of TABS.entries()){
    const b=el("button",{type:"button",class:"button",role:"tab",id:"tab-"+key,"aria-controls":"match-tab-panel",text:label});
    b.addEventListener("click",()=>select(i));buttons.push(b);nav.append(b);
  }
  nav.addEventListener("keydown",ev=>{
    const current=buttons.indexOf(document.activeElement);
    const move={"ArrowLeft":(current-1+buttons.length)%buttons.length,"ArrowRight":(current+1)%buttons.length,Home:0,End:buttons.length-1};
    if(Object.hasOwn(move,ev.key)){ev.preventDefault();select(move[ev.key],true)}
  });
  detail.replaceChildren(
    el("div",{class:"detail-top"},el("a",{class:"button",href:calendarHref(),text:"← Torna al calendario"}),
      favoriteButton(row.row_id)),hero,mobileNav,nav,panel);
  select(0);title.focus({preventScroll:true});
}
async function showMatch(id){
  const task=new AbortController();state.detailTask?.abort();state.detailTask=task;
  $("detail").replaceChildren(el("p",{class:"status","aria-live":"polite",text:"Caricamento della scheda…"}));
  try{
    const row=await request("/api/matches/"+id,task.signal);
    if(!task.signal.aborted&&String(row?.row_id)===id){paintDetail(row);return}
    if(!task.signal.aborted)throw Error("missing");
  }catch{
    if(!task.signal.aborted)$("detail").replaceChildren(el("div",{class:"detail-top"},
      el("a",{class:"button",href:calendarHref(),text:"← Torna al calendario"})),el("p",{text:"Scheda non disponibile."}));
  }
}
function showRoute(){
  const r=route(location.hash), fresh=r.day??todayRome(), end=r.end??null;
  const changed=fresh!==state.day||end!==state.end, fromDetail=$("dashboard").hidden;
  state.day=fresh;state.end=end;dayInput.value=fresh;
  $("date-from").value=fresh;$("date-to").value=end??fresh;
  $("home-link").href=calendarHref();
  if(end)$("range-panel").open=true;
  if(changed){state.groups=[];if($("calendar").open)paintMonth(fresh.slice(0,7))}
  $("dashboard").hidden=Boolean(r.id);$("detail").hidden=!r.id;
  if(r.id){
    if(!fromDetail)state.listTask?.abort();
    window.scrollTo(0,0);
    showMatch(r.id);
  }else{
    state.detailTask?.abort();
    let cacheHit=false;
    try{cacheHit=fromDetail&&state.listKey===listKey(getFilters())}catch{}
    if(cacheHit){
      $("more").disabled=false;
      restoreListScroll();
    }else{
      loadDay();
      if(!fromDetail)window.scrollTo(0,0);
    }
  }
}
function save(ext,type,body){
  const url=URL.createObjectURL(new Blob([body],{type})), a=el("a",{href:url,download:"matchpilot-pro-"+state.day+(state.end?"_al_"+state.end:"")+"."+ext});
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
}
for (const name of ["hour_from","hour_to"])for(let i=0;i<24;i++)form.elements[name].append(
  decorateOption(String(i),String(i).padStart(2,"0")+":00"));
form.addEventListener("submit",e=>{e.preventDefault();loadDay()});
form.elements.country.addEventListener("change",()=>{form.elements.league.value="";syncSelectors()});
$("clear").addEventListener("click",()=>{form.reset();loadDay()});
$("previous").addEventListener("click",()=>setDay(shift(state.day,-1)));
$("next").addEventListener("click",()=>setDay(shift(state.day,1)));
$("today").addEventListener("click",()=>setDay(todayRome()));
$("first").addEventListener("click",()=>setDay(state.first));
$("last").addEventListener("click",()=>setDay(state.last));
rangeForm.addEventListener("submit",e=>{
  e.preventDefault();
  try{
    const w=dateWindow($("date-from").value,$("date-to").value);
    $("range-error").hidden=true;
    setDay(w.day,w.end);
  }catch{
    $("range-error").hidden=false;
    $("range-error").textContent="L’ultima data deve essere uguale o successiva alla prima.";
  }
});
dayInput.addEventListener("change",()=>setDay(dayInput.value));
$("calendar").addEventListener("toggle",()=>{if($("calendar").open)paintMonth(state.day.slice(0,7))});
$("previous-month").addEventListener("click",()=>paintMonth(shiftMonth(state.month||state.day.slice(0,7),-1)));
$("next-month").addEventListener("click",()=>paintMonth(shiftMonth(state.month||state.day.slice(0,7),1)));
$("more").addEventListener("click",()=>loadDay(true));
$("print").addEventListener("click",()=>window.print());
$("favorites").addEventListener("click",()=>{
  state.favoritesOnly=!state.favoritesOnly;
  $("favorites").setAttribute("aria-pressed",state.favoritesOnly);
  paintList();
});
$("csv").addEventListener("click",()=>save("csv","text/csv;charset=utf-8",csvRows(visibleRows())));
$("json").addEventListener("click",()=>save("json","application/json",JSON.stringify({brand:"MATCHPILOT PRO",
  timezone:"Europe/Rome",rows:visibleRows().map(r=>({
    ...Object.fromEntries(["date","kickoff_local","country","league","season","home","away"].map(k=>[k,r[k]??null])),
    stato_archivio:archivedStatus(r.archived_status),risultato_archivio:archivedScore(r),
    quote_archivio_1x2:archivedOdds(r)
  }))},null,2)));
if("scrollRestoration" in history)history.scrollRestoration="manual";
$("matches").addEventListener("click",e=>{
  if(e.target.closest("a.match-link"))state.scroll=window.scrollY;
});
window.addEventListener("hashchange",()=>{if(location.hash!=="#contenuto")showRoute()});
request("/api/meta").then(meta=>{
  if(meta?.replay_available===true)$("open-replay").hidden=false;
  if(validDay(meta?.first_date)){state.first=meta.first_date;$("first").disabled=false}
  if(validDay(meta?.last_date)){state.last=meta.last_date;$("last").disabled=false}
  state.facets=meta?.facets??null;
  if(state.facets)syncArchiveFilters(state.facets);
}).catch(()=>{});
showRoute();
