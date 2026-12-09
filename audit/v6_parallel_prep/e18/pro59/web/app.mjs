import {todayRome,validDay,shift,shiftMonth,prettyDay,route,makeHref,isId,clock,archivedScore,archivedStatus,dateWindow,archiveParams,teamMark,displayedDayStrip,archiveRegionFlag,scopedArchivedOdds,archivedGoalBars} from "./ui.mjs";
const $=id=>document.getElementById(id);
const compactScreen=matchMedia("(max-width:560px)");
const searchTools=$("search-tools");
searchTools.open=!compactScreen.matches;
compactScreen.addEventListener("change",e=>{searchTools.open=!e.matches;});
const form=$("filters"), dayInput=$("day"), rangeForm=$("range");
const state={day:todayRome(), end:null, first:null, last:null, month:null, rows:[], groups:[], page:1,total:0,
  favoritesOnly:false, listTask:null, detailTask:null, monthTask:null, listKey:null, scroll:0, facets:null, favoriteRows:[], favoriteTask:null, calendarView:false};
const collapsedGroups=new Set();
let favorites;
try{const data=JSON.parse(localStorage.getItem("matchpilot-pro-favorites-v1") || "[]");
  favorites=new Set(Array.isArray(data)?data.filter(isId).map(String):[]);
}catch{favorites=new Set()}
const ARCHIVE_TABS=[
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
  if(!state.favoritesOnly)$("status").textContent="Caricamento delle partite…";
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
    if(!state.favoritesOnly)$("status").textContent="Dati non disponibili. Riprova tra poco.";
    if(!append&&!state.favoritesOnly)$("matches").replaceChildren();
  }finally{if(!task.signal.aborted)$("more").disabled=false}
}
function favoriteButton(id){
  const key=String(id), selected=favorites.has(key);
  const b=el("button",{type:"button",class:"fav-icon","aria-pressed":selected,
    "aria-label":selected?"Rimuovi dai preferiti":"Aggiungi ai preferiti",text:selected?"★":"☆"});
  b.addEventListener("click",()=>{
    if(favorites.has(key)) favorites.delete(key); else {
      if(favorites.size>=200){
        $("status").textContent="Hai raggiunto il limite di 200 preferiti in questo dispositivo.";
        return;
      }
      favorites.add(key);
    }
    try{localStorage.setItem("matchpilot-pro-favorites-v1",JSON.stringify([...favorites]))}catch{}
    paintList();
    const next=favorites.has(key);
    b.textContent=next?"★":"☆";
    b.setAttribute("aria-pressed",next);
    b.setAttribute("aria-label",next?"Rimuovi dai preferiti":"Aggiungi ai preferiti");
  });
  return b;
}
function disc(label,side){
  return el("span",{class:"team-disc mark-"+side,"aria-hidden":"true",text:teamMark(label)});
}
function visibleRows(){
  return state.favoritesOnly?state.favoriteRows.filter(r=>favorites.has(String(r.row_id))):state.rows;
}
async function loadFavorites(){
  state.favoriteTask?.abort();
  const task=new AbortController();state.favoriteTask=task;
  const ids=[...favorites].slice(0,200);
  if(!ids.length){state.favoriteRows=[];paintList();return;}
  $("status").textContent="Caricamento dei preferiti…";
  const retained= new Map(state.favoriteRows.map(r=>[String(r.row_id),r]));
  if(!retained.size)for(const r of state.rows)if(favorites.has(String(r.row_id)))retained.set(String(r.row_id),r);
  for(let i=0;i<ids.length;i+=6){
    if(task.signal.aborted)return;
    const batch=ids.slice(i,i+6).filter(id=>!retained.has(id));
    await Promise.all(batch.map(async id=>{
      try{
        const r=await request("/api/matches/"+id,task.signal);
        if(String(r?.row_id)===id)retained.set(id,r);
      }catch{}
    }));
  }
  if(task.signal.aborted||!state.favoritesOnly)return;
  state.favoriteRows=ids.flatMap(id=>retained.has(id)?[retained.get(id)]:[])
    .sort((a,b)=>String(a.date).localeCompare(String(b.date))||String(a.kickoff_local).localeCompare(String(b.kickoff_local)));
  paintList();
  const absent=ids.length-state.favoriteRows.length;
  if(absent)$("status").textContent+=` · ${absent} non disponibili`;
}
function paintDayStrip(){
  const short=new Intl.DateTimeFormat("it-IT",{weekday:"short",timeZone:"UTC"});
  const month=new Intl.DateTimeFormat("it-IT",{month:"short",timeZone:"UTC"});
  const strip=$("day-strip");
  strip.replaceChildren(...displayedDayStrip(state.day).map(d=>{
    const stamp=new Date(d+"T12:00:00Z");
    const b=el("button",{class:"day-tile",type:"button","data-day":d,"aria-pressed":d===state.day,
      "aria-label":prettyDay(d)},
      el("span",{class:"day-week",text:short.format(stamp)}),
      el("strong",{text:d.slice(-2)}),el("span",{class:"day-month",text:month.format(stamp)}));
    b.addEventListener("click",()=>setDay(d));
    return b;
  }));
  requestAnimationFrame(()=>{
    const active=strip.querySelector('[aria-pressed="true"]');
    if(active)strip.scrollLeft=Math.max(0,active.offsetLeft+active.offsetWidth/2-strip.clientWidth/2);
  });
}
function paintBottom(){
  const active=location.hash==="#live"?"live":state.favoritesOnly?"favorites":state.calendarView?"calendar":"matches";
  for(const key of ["matches","favorites","calendar","live"]){
    const button=$("bottom-"+key);
    if(key===active)button.setAttribute("aria-current","page");else button.removeAttribute("aria-current");
  }
}
function selectBottom(view){
  if(view==="live"){if(location.hash!=="#live")location.hash="#live";return;}
  if(location.hash==="#live")location.hash=calendarHref();
  state.favoritesOnly=view==="favorites";
  state.calendarView=view==="calendar";
  $("calendar-tools").open=state.calendarView;
  $("calendar").open=state.calendarView;
  if(!state.favoritesOnly)state.favoriteTask?.abort();
  paintBottom();
  if($("dashboard").hidden)location.hash=calendarHref();
  else paintList();
  if(state.favoritesOnly)loadFavorites();
  if(state.calendarView)requestAnimationFrame(()=>{
    if(!$("dashboard").hidden)$("calendar-tools").scrollIntoView({block:"start"});
  });
}
function scoreColumn(score){
  if(!score)return null;
  const [home,away]=score.split(" – ");
  return el("span",{class:"match-marker fixture-score","aria-label":"Risultato d’archivio "+score,title:"Risultato d’archivio"},
    el("strong",{text:home}),el("strong",{text:away}));
}
function fixtureTeam(label,side){
  return el("span",{class:"fixture-team"},disc(label,side),el("span",{class:"team-name",text:nonempty(label)}));
}
const oddsFormat=new Intl.NumberFormat("it-IT",{minimumFractionDigits:2,maximumFractionDigits:4});
function oddsStrip(row){
  const values=scopedArchivedOdds(row);
  if(!values.some(v=>v!==null))return null;
  const title="Quote 1X2 d’archivio, non correnti";
  return el("span",{class:"fixture-odds","aria-label":title,title},
    el("span",{class:"fixture-odds-title",text:"Quote 1X2 d’archivio"}),
    ...["1","X","2"].map((k,i)=>el("span",{class:"fixture-odd"},
      el("small",{text:k}),
      el("strong",{text:values[i]===null?"—":oddsFormat.format(values[i])}))));
}
function flagLabel(country){
  const flag=archiveRegionFlag(country);
  const c=flag?"league-emblem geo-flag":"league-emblem";
  return el("span",{class:c,"aria-hidden":"true",text:flag??teamMark(country)});
}
function paintList(){
  const rows=visibleRows(), groups=new Map();
  for(const r of rows){
    const c=nonempty(r.country), l=nonempty(r.league), date=validDay(r.date)?r.date:state.day;
    const key=JSON.stringify([date,c,l]);
    if(!groups.has(key))groups.set(key,[key,date,c,l,[]]);
    groups.get(key)[4].push(r);
  }
  const ordered=[...groups.values()].sort((a,b)=>a[1].localeCompare(b[1])||a[2].localeCompare(b[2],"it")||a[3].localeCompare(b[3],"it"));
  $("matches").replaceChildren(...ordered.map(([key,date,country,league,matches])=>{
    const area=el("details",{class:"panel matches-section league-group",open:collapsedGroups.has(key)?null:""});
    const count=el("span",{class:"league-count",text:matches.length,"aria-label":`${matches.length} partite caricate`});
    const label=el("span",{class:"league-label"},el("span",{class:"league-country",text:country}),el("strong",{text:league}),
      state.end||state.favoritesOnly?el("time",{datetime:date,text:prettyDay(date)}):null);
    area.append(el("summary",{class:"league-header"},flagLabel(country),label,count,
      el("span",{class:"league-arrow","aria-hidden":"true",text:"⌄"})));
    area.addEventListener("toggle",()=>{if(!area.isConnected)return;if(area.open)collapsedGroups.delete(key);else collapsedGroups.add(key);});
    for(const r of matches){
      const score=archivedScore(r), status=archivedStatus(r.archived_status);
      const time=el("span",{class:"fixture-clock"},el("time",{class:"match-clock",text:clock(r.kickoff_local)}),
        el("small",{text:r.archived_status==="FT"?"FT":r.archived_status?status:"",title:r.archived_status?status:""}));
      area.append(el("div",{class:"match-row"},el("a",{class:"match-link",href:matchHref(r.row_id)},
        time,el("span",{class:"match-names"},fixtureTeam(r.home,"home"),fixtureTeam(r.away,"away")),
        scoreColumn(score)??el("span",{class:"match-marker score-unavailable","aria-label":"Risultato non disponibile",text:"—"}),
        oddsStrip(r)),favoriteButton(r.row_id)));
    }
    return area;
  }));
  $("list-title").textContent=state.favoritesOnly?"I tuoi preferiti":dateTitle();
  $("view-kicker").textContent=state.favoritesOnly?"Salvati sul dispositivo":"Calendario";
  $("status").textContent=rows.length?(state.favoritesOnly ? `${rows.length} ${rows.length===1?"partita salvata":"partite salvate"}` :
    state.total>rows.length?`${rows.length} di ${state.total} partite`:
    rows.length===1?"1 partita":`${rows.length} partite`)
    :(state.favoritesOnly?(favorites.size?"Nessun preferito disponibile.":"Tocca la stella su una partita per salvarla qui."):archiveEmpty());
  $("more").hidden=state.favoritesOnly||state.rows.length>=state.total;
  $("jump-first").hidden=state.favoritesOnly||rows.length>0||!state.first||!state.last||
    !((state.end??state.day)<state.first||state.day>state.last);
  $("jump-last").hidden=$("jump-first").hidden;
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
function observedGoalChart(row){
  const output=archivedGoalBars(row);
  if(!output)return unavailable();
  const names=[nonempty(row.home),nonempty(row.away)];
  return el("figure",{class:"goal-chart"},
    el("figcaption",{text:"Gol nel risultato finale d’archivio"}),
    ...output.values.map((value,i)=>el("div",{class:"goal-chart-row goal-side-"+i},
      el("div",{class:"goal-chart-key"},el("span",{text:names[i]}),el("strong",{text:String(value)})),
      el("meter",{min:"0",max:output.max,value,"aria-label":names[i]+": "+value+" gol"}))),
    el("p",{class:"chart-note",text:"Scala comune per le due squadre. Non mostra occasioni, gol attesi o andamento minuto per minuto."}));
}
const detailByRow=typeof createDetailLoader==="function"?createDetailLoader("/match-details/","5f5f31c8cb7623a670ff5cc6fc25331dbc40098cd290f9b3097d1b912b885c87"):null;
const detailNumber=new Intl.NumberFormat("it-IT",{maximumFractionDigits:3});
const quoteNumber=new Intl.NumberFormat("it-IT",{minimumFractionDigits:2,maximumFractionDigits:4});
function statisticPairs(bundle, row, phase){
  const values=Object.fromEntries(bundle.recorded.fields.map(x=>[x.key,x.value]));
  const acc=Object.fromEntries(bundle.averages.fields.map(x=>[x.key,x.value]));
  const h=row.home??"Casa",a=row.away??"Ospite";
  const f=(v)=>v===null||v===undefined?"—":detailNumber.format(v);
  const section=el("section",{class:"match-detail-extra"});
  function paired(title, pairs, notes){
    const valid=pairs.filter(([,a,b])=>Number.isFinite(a)||Number.isFinite(b));
    if(!valid.length)return;
    const table=el("table",{class:"comparison-table"},
      el("thead",{},el("tr",{},el("th",{scope:"col",text:h}),el("th",{scope:"col",text:title}),el("th",{scope:"col",text:a}))),
      el("tbody",{},...valid.map(([name,home,away])=>el("tr",{},el("td",{text:f(home)}),el("th",{scope:"row",text:name}),el("td",{text:f(away)})))));
    section.append(el("p",{class:"data-scope",text:notes}),table);
  }
  if(phase==="overview"||phase==="stats"){
    const score=archivedScore(row);
    const ht=score&&values.ht_home_goals!==null&&values.ht_away_goals!==null
      ?[values.ht_home_goals,values.ht_away_goals]:[null,null];
    paired("Partita",[
      ["Gol al 45′",...ht],["Corner",values.corners_home,values.corners_away],
      ["Gialli",values.yellow_cards_home,values.yellow_cards_away],
      ["Rossi",values.red_cards_home,values.red_cards_away]
    ],"Valori registrati per questa partita. Gli zeri non sono confermati da una seconda fonte.");
  }
  if(phase==="stats"){
    const selected=[
      ["Gol fatti","home_goals_scored_ft_avg","away_goals_scored_ft_avg"],
      ["Gol subiti","home_goals_conceded_ft_avg","away_goals_conceded_ft_avg"],
      ["Gol attesi (xG)","home_xg_avg","away_xg_avg"],
      ["Tiri","extra_home_shots_for_avg","extra_away_shots_for_avg"],
      ["Tiri in porta","extra_home_shots_on_for_avg","extra_away_shots_on_for_avg"],
      ["Corner","home_corners_ft_avg","away_corners_ft_avg"],
      ["Attacchi pericolosi","extra_home_dangerous_attacks_for_avg","extra_away_dangerous_attacks_for_avg"],
      ["Fuorigioco","extra_home_offsides_for_avg","extra_away_offsides_for_avg"]
    ];
    paired("Medie storiche",selected.map(([n,x,y])=>[n,acc[x],acc[y]]),"Medie storiche delle squadre. Non sono statistiche di questa partita.");
  }
  return section.childElementCount?section:null;
}
function additionalArchiveQuotes(bundle){
  const rows=bundle.quotes.fields.filter(f=>Number.isFinite(f.value)&&f.value>1&&!/^odds_ft_(home|draw|away)$/.test(f.key));
  if(!rows.length)return null;
  const priority=new Map([["Esito del primo tempo",[]],["Entrambe segnano",[]],["Totale gol",[]],["Gol delle squadre",[]],["Doppia chance e rimborso",[]]]);
  for(const f of rows){
    const group=f.key.startsWith("odds_ht_")?"Esito del primo tempo":
      f.key.startsWith("odds_btts_")?"Entrambe segnano":
      /^odds_(home|away)_goals_/.test(f.key)?"Gol delle squadre":
      /^odds_(over|under)_/.test(f.key)?"Totale gol":"Doppia chance e rimborso";
    priority.get(group).push(f);
  }
  return el("div",{class:"market-details"},el("p",{class:"data-scope",text:"Quote registrate in passato. L’orario di rilevazione non è confermato."}),
    ...[...priority].flatMap(([name,entries])=>entries.length?[el("details",{class:"market-group"},
      el("summary",{text:name}),facts(entries.map(f=>[f.label.replace(/(\d)\.(\d)/g,"$1,$2"),quoteNumber.format(f.value)])))]:[]));
}
function paintDetail(row){
  const detail=$("detail");
  const score=archivedScore(row);
  // Don't send the reader into tabs backed only by empty placeholders.
  const allowed=new Set(["overview","quotes","stats","h2h","form","league"]);
  if(archivedGoalBars(row))allowed.add("charts");
  const TABS=ARCHIVE_TABS.filter(([key])=>allowed.has(key));
  const title=el("h1",{tabindex:"-1",class:"detail-match-title"},
    el("span",{class:"detail-team"},disc(row.home,"home"),el("span",{class:"detail-team-name",text:nonempty(row.home)})),
    el("span",{class:"detail-score-box"},el("strong",{text:score??clock(row.kickoff_local)}),
      el("small",{text:score?"Risultato d’archivio":row.archived_status?archivedStatus(row.archived_status):"Ora d’inizio"})),
    el("span",{class:"detail-team"},disc(row.away,"away"),el("span",{class:"detail-team-name",text:nonempty(row.away)})));
  const hero=el("div",{class:"panel detail-hero"},el("p",{class:"kicker",text:"Scheda partita"}),title,
    el("p",{class:"fixture-context"},el("span",{text:nonempty(row.country)+" · "+nonempty(row.league)}),
      el("time",{text:prettyDay(row.date)+" · "+clock(row.kickoff_local)})));
  const nav=el("div",{class:"tabs detail-tabs",role:"tablist","aria-label":"Sezioni della partita"});
  const featured=el("div",{class:"tabs-featured",role:"presentation"});
  nav.append(featured);
  const panel=el("div",{class:"panel tab-panel",role:"tabpanel",tabindex:"0",id:"match-tab-panel"});
  const buttons=[];
  let historyTask=null, sectionSelection=0;
  function select(index, focus=false){
    const revision=++sectionSelection;
    historyTask?.abort();
    if(!Number.isInteger(index)||!TABS[index])return;
    const [key,label]=TABS[index];
    for(const [i,b] of buttons.entries()){b.setAttribute("aria-selected",i===index);b.tabIndex=i===index?0:-1}
    panel.replaceChildren(el("h2",{id:"active-section-title",text:label}));
    panel.setAttribute("aria-labelledby","active-section-title");
    if(key==="overview"){
      panel.append(facts([["Nazione",row.country],["Campionato",row.league],["Stagione",row.season],
        ["Data e ora",prettyDay(row.date)+" · "+clock(row.kickoff_local)],["Risultato finale d’archivio",score]]));
      if(!score)panel.append(unavailable());
    }else if(key==="quotes"){
      const odds=scopedArchivedOdds(row);
      if(odds.some(x=>x!==null)){
        panel.append(el("p",{text:"Quote 1X2 presenti nell’archivio. Non sono quotazioni attuali né pronostici."}));
        panel.append(facts(["1 · Casa","X · Pareggio","2 · Trasferta"].map((x,i)=>[x,
          odds[i]===null?null:new Intl.NumberFormat("it-IT",{minimumFractionDigits:2,maximumFractionDigits:4}).format(odds[i])])));
      }else panel.append(unavailable());
    }else if(key==="stats"){
      if(row.outcome?.descriptive)panel.append(describe(row));
      if(archivedGoalBars(row))panel.append(observedGoalChart(row));
      else if(!row.outcome?.descriptive)panel.append(unavailable());
    }
    else if(key==="charts"){panel.append(observedGoalChart(row))}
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
    if(detailByRow&&["overview","quotes","stats"].includes(key)){
      const target=el("div",{class:"extra-data-slot"});
      panel.append(target);
      detailByRow(Number(row.row_id)).then(bundle=>{
        if(revision!==sectionSelection||!target.isConnected)return;
        const fragment=key==="quotes"?additionalArchiveQuotes(bundle):statisticPairs(bundle,row,key);
        if(fragment)target.replaceChildren(fragment);
      }).catch(()=>{});
    }
    if(focus)buttons[index].focus();
  }
  for(const [i,[key,label]] of TABS.entries()){
    const b=el("button",{type:"button",class:"button",role:"tab",id:"tab-"+key,"aria-controls":"match-tab-panel",text:label});
    b.addEventListener("click",()=>select(i));buttons.push(b);
    featured.append(b);
  }
  nav.addEventListener("keydown",ev=>{
    const current=buttons.indexOf(document.activeElement);
    const move={"ArrowLeft":(current-1+buttons.length)%buttons.length,"ArrowRight":(current+1)%buttons.length,Home:0,End:buttons.length-1};
    if(Object.hasOwn(move,ev.key)){ev.preventDefault();select(move[ev.key],true)}
  });
  detail.replaceChildren(
    el("div",{class:"detail-top"},el("a",{class:"button",href:calendarHref(),text:"← Torna al calendario"}),
      favoriteButton(row.row_id)),hero,nav,panel);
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
  if(location.hash==="#live"){
    state.listTask?.abort();state.detailTask?.abort();state.favoriteTask?.abort();
    $("dashboard").hidden=true;$("detail").hidden=true;$("live-center").hidden=false;
    paintBottom();window.scrollTo(0,0);$("live-title").focus({preventScroll:true});return;
  }
  $("live-center").hidden=true;

  const r=route(location.hash), fresh=r.day??todayRome(), end=r.end??null;
  const changed=fresh!==state.day||end!==state.end, fromDetail=$("dashboard").hidden;
  state.day=fresh;state.end=end;dayInput.value=fresh;
  $("date-from").value=fresh;$("date-to").value=end??fresh;
  $("home-link").href=calendarHref();
  paintDayStrip();paintBottom();
  if(end){$("calendar-tools").open=true;$("range-panel").open=true;}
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
      paintList();
      if(state.calendarView)requestAnimationFrame(()=>$("calendar-tools").scrollIntoView({block:"start"}));
      else restoreListScroll();
    }else{
      loadDay();
      if(state.calendarView)requestAnimationFrame(()=>$("calendar-tools").scrollIntoView({block:"start"}));
      else if(!fromDetail)window.scrollTo(0,0);
    }
  }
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
$("jump-first").addEventListener("click",()=>setDay(state.first));
$("jump-last").addEventListener("click",()=>setDay(state.last));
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
$("calendar").addEventListener("toggle",()=>{
  state.calendarView=$("calendar").open;paintBottom();
  if($("calendar").open)paintMonth(state.day.slice(0,7));
});
$("previous-month").addEventListener("click",()=>paintMonth(shiftMonth(state.month||state.day.slice(0,7),-1)));
$("next-month").addEventListener("click",()=>paintMonth(shiftMonth(state.month||state.day.slice(0,7),1)));
$("more").addEventListener("click",()=>loadDay(true));
$("print").addEventListener("click",()=>{$("site-actions").open=false;window.print()});
document.addEventListener("pointerdown",e=>{
  if($("site-actions").open&&!$("site-actions").contains(e.target))$("site-actions").open=false;
});
$("live-back").addEventListener("click",()=>selectBottom("matches"));
$("bottom-replay").addEventListener("click",()=>location.assign("/replay-pilot.html"));
for(const key of ["matches","favorites","calendar","live"])$("bottom-"+key).addEventListener("click",()=>selectBottom(key));
$("home-link").addEventListener("click",event=>{event.preventDefault();selectBottom("matches");});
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
  if(state.listKey!==null)paintList();
}).catch(()=>{});
showRoute();

