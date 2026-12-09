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
  const day=p.get("data"), id=p.get("partita");
  return {day:validDay(day) ? day : null, id:isId(id)?id:null};
}
export function isId(id) { return /^[0-9]{1,14}$/.test(String(id)); }
export function makeHref(date, rowId) {
  const p=new URLSearchParams();
  if(validDay(date)) p.set("data",date);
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
  const fields=["date","kickoff_local","country","league","home","away"];
  return [["Data","Orario","Nazione","Campionato","Casa","Trasferta"],
    ...rows.map(r=>fields.map(k=>r[k]??""))].map(r=>r.map(csvCell).join(",")).join("\r\n");
}
export function fixtureScore(outcome) {
  const score=outcome?.archived_score;
  return outcome?.state==="ARCHIVED_FT_UNAUTHENTICATED" && Array.isArray(score)
    && score.length===2 && score.every(x=>Number.isSafeInteger(x)&&x>=0)
    ? score.join(" – ") : null;
}
