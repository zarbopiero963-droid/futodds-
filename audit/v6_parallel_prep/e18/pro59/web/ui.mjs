export const ROME = "Europe/Rome";
export const ISO = /^\d{4}-\d{2}-\d{2}$/;
const formatter = new Intl.DateTimeFormat("it-IT", {timeZone:ROME, year:"numeric",month:"2-digit",day:"2-digit"});
export function todayRome(now = new Date()) {
  const values = Object.fromEntries(formatter.formatToParts(now).map(x => [x.type,x.value]));
  return `${values.year}-${values.month}-${values.day}`;
}
export function validDay(value) {
  if(typeof value !== "string" || !ISO.test(value)) return false;
  const d = new Date(value+"T12:00:00Z");
  return Number.isFinite(+d) && d.toISOString().slice(0,10) === value;
}
export function shift(value, delta) {
  if (!validDay(value)||!Number.isInteger(delta)) throw new TypeError("Invalid calendar");
  const d=new Date(value+"T12:00:00Z");
  d.setUTCDate(d.getUTCDate()+delta);
  return d.toISOString().slice(0,10);
}
export function shiftMonth(value, delta) {
  if(!validDay(value+"-01")||!Number.isInteger(delta)) throw new TypeError("Invalid month");
  const d=new Date(value+"-01T12:00:00Z");
  d.setUTCMonth(d.getUTCMonth()+delta);
  return d.toISOString().slice(0,7);
}
export const prettyDay = (v) => validDay(v)
  ? new Intl.DateTimeFormat("it-IT",{dateStyle:"full",timeZone:"UTC"}).format(new Date(v+"T12:00:00Z"))
  : "Data non disponibile";
export function route(hash) {
  const p=new URLSearchParams(hash.replace(/^#/,""));
  const day=p.get("data"), id=p.get("partita"), end=p.get("fino");
  const result={day:validDay(day) ? day : null, id:isId(id)?id:null};
  if(result.day && validDay(end) && end>result.day)result.end=end;
  return result;
}
export function isId(id) { return /^[0-9]{1,14}$/.test(String(id)); }
export function makeHref(date, rowId, end=null) {
  const p=new URLSearchParams();
  if(validDay(date)) p.set("data",date);
  if(validDay(date)&&validDay(end)&&end>date)p.set("fino",end);
  if(isId(rowId)) p.set("partita",String(rowId));
  return "#"+p.toString();
}
export function clock(value) {
  return typeof value==="string" ? (value.match(/(?:^|T|\s)([0-2]\d:[0-5]\d)/)?.[1]??"—") : "—";
}
export function csvCell(value) {
  let s=String(value??"");
  if(/^[\s\u0000-\u0020]*[=+@-]/.test(s)||/^[\t\r\n]/.test(s)) s="'"+s;
  return '"'+s.replaceAll('"','""')+'"';
}
export function csvRows(rows) {
  return [["Data","Orario","Nazione","Campionato","Stagione","Casa","Trasferta","Stato d’archivio",
    "Risultato d’archivio","Quota 1 d’archivio","Quota X d’archivio","Quota 2 d’archivio"],
    ...rows.map(r=>[r.date,r.kickoff_local,r.country,r.league,r.season,r.home,r.away,archivedStatus(r.archived_status),
      archivedScore(r),...archivedOdds(r)])].map(r=>r.map(csvCell).join(",")).join("\r\n");
}
export function fixtureScore(outcome) {
  const score=outcome?.archived_score;
  return outcome?.state==="ARCHIVED_FT_UNAUTHENTICATED" && Array.isArray(score)
    && score.length===2 && score.every(x=>Number.isSafeInteger(x)&&x>=0)
    ? score.join(" – ") : null;
}

export function dateWindow(start,end) {
  if(!validDay(start)||!validDay(end)||end<start)throw new TypeError("Invalid date interval");
  return {day:start,end:start===end?null:end};
}
export function archiveParams(day,end,filter,page) {
  const params=new URLSearchParams(filter);
  if(end){const w=dateWindow(day,end);params.set("date_from",w.day);params.set("date_to",end)}
  else{if(!validDay(day))throw new TypeError("Invalid calendar");params.set("date",day)}
  params.set("page",String(page));
  params.set("limit","200");
  return params;
}
const ARCHIVED_LABELS={FT:"Conclusa",NS:"Non iniziata",TIMED:"In programma",PST:"Rinviata",
  ABD:"Interrotta",CANC:"Annullata",SUSP:"Sospesa",AWD:"Assegnata",WO:"Forfait",HT:"Intervallo",
  AET:"Dopo supplementari",PEN:"Dopo rigori",LIVE:"In corso nell’archivio",SCHEDULED:"In programma",
  FINISHED:"Conclusa",POSTPONED:"Rinviata",CANCELED:"Annullata",CANCELLED:"Annullata",
  ABANDONED:"Interrotta",TBD:"Orario non disponibile"};
export function archivedStatus(value){
  return typeof value==="string"&&Object.hasOwn(ARCHIVED_LABELS,value)
    ? ARCHIVED_LABELS[value]:value?"Altro stato d’archivio":"Stato non disponibile";
}
export function archivedScore(row){
  const nested=fixtureScore(row?.outcome);
  if(nested)return nested;
  const x=row?.archived_score;
  return row?.archived_status==="FT"&&Array.isArray(x)&&x.length===2
    &&x.every(v=>Number.isSafeInteger(v)&&v>=0)?x.join(" – "):null;
}
export function archivedOdds(row){
  const o=row?.archived_odds_1x2;
  return ["home","draw","away"].map(k=>typeof o?.[k]==="number"&&Number.isFinite(o[k])&&o[k]>1?o[k]:null);
}

export function teamMark(value){
  if(typeof value!=="string")return "•";
  const words=value.normalize("NFKD").replace(/\p{M}/gu,"").match(/[\p{L}\p{N}]+/gu)||[];
  if(!words.length)return "•";
  const marks=words.length>1?[Array.from(words[0])[0],Array.from(words[1])[0]]:Array.from(words[0]).slice(0,2);
  return marks.join("").toLocaleUpperCase("it-IT");
}
export function displayedDayStrip(day){
  if(!validDay(day))throw new TypeError("Invalid calendar");
  return Array.from({length:7},(_,i)=>shift(day,i-3));
}
