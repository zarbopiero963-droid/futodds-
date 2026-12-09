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

// Exact geographic lookup using bundled ISO 3166 alpha-2 data and explicitly reviewed aliases.
// Transnational competition labels and non-ISO sporting labels remain neutral.
const ARCHIVE_REGION_CODES=Object.freeze({"albania":"AL","algeria":"DZ","andorra":"AD","angola":"AO","antigua and barbuda":"AG","argentina":"AR","armenia":"AM","aruba":"AW","australia":"AU","austria":"AT","azerbaijan":"AZ","bahrain":"BH","bangladesh":"BD","barbados":"BB","belarus":"BY","belgium":"BE","belize":"BZ","benin":"BJ","bermuda":"BM","bhutan":"BT","bolivia":"BO","bosnia and herzegovina":"BA","botswana":"BW","brasile":"BR","brazil":"BR","british virgin islands":"VG","brunei":"BN","bulgaria":"BG","burkina faso":"BF","burundi":"BI","cambodia":"KH","cameroon":"CM","canada":"CA","cayman islands":"KY","cechia":"CZ","chile":"CL","china":"CN","colombia":"CO","cook islands":"CK","costa rica":"CR","cote d’ivoire":"CI","croatia":"HR","cuba":"CU","curacao":"CW","cyprus":"CY","czech republic":"CZ","denmark":"DK","djibouti":"DJ","dominican republic":"DO","ecuador":"EC","egypt":"EG","el salvador":"SV","estonia":"EE","ethiopia":"ET","faroe islands":"FO","fiji":"FJ","finland":"FI","france":"FR","francia":"FR","french guiana":"GF","gabon":"GA","gambia":"GM","georgia":"GE","germania":"DE","germany":"DE","ghana":"GH","gibraltar":"GI","grecia":"GR","greece":"GR","grenada":"GD","guadeloupe":"GP","guatemala":"GT","honduras":"HN","hong kong":"HK","hungary":"HU","iceland":"IS","india":"IN","indonesia":"ID","iran":"IR","iraq":"IQ","israel":"IL","italia":"IT","italy":"IT","ivory coast":"CI","jamaica":"JM","japan":"JP","jordan":"JO","kazakhstan":"KZ","kenya":"KE","kuwait":"KW","kyrgyzstan":"KG","laos":"LA","latvia":"LV","lebanon":"LB","lesotho":"LS","liberia":"LR","libya":"LY","lithuania":"LT","luxembourg":"LU","macau":"MO","macedonia":"MK","madagascar":"MG","malawi":"MW","malaysia":"MY","maldives":"MV","mali":"ML","malta":"MT","martinique":"MQ","mauritania":"MR","mauritius":"MU","mexico":"MX","micronesia":"FM","moldova":"MD","mongolia":"MN","montenegro":"ME","morocco":"MA","mozambique":"MZ","myanmar":"MM","nepal":"NP","netherlands":"NL","new zealand":"NZ","nicaragua":"NI","nigeria":"NG","north macedonia":"MK","norway":"NO","oman":"OM","paesi bassi":"NL","palestine":"PS","panama":"PA","paraguay":"PY","peru":"PE","philippines":"PH","poland":"PL","portogallo":"PT","portugal":"PT","puerto rico":"PR","qatar":"QA","repubblica ceca":"CZ","republic of ireland":"IE","republic of the congo":"CG","reunion":"RE","romania":"RO","russia":"RU","rwanda":"RW","saint kitts and nevis":"KN","san marino":"SM","saudi arabia":"SA","senegal":"SN","serbia":"RS","sierra leone":"SL","singapore":"SG","slovakia":"SK","slovenia":"SI","solomon islands":"SB","somalia":"SO","south africa":"ZA","south korea":"KR","spagna":"ES","spain":"ES","suriname":"SR","svizzera":"CH","swaziland":"SZ","sweden":"SE","switzerland":"CH","syria":"SY","taiwan":"TW","tajikistan":"TJ","tanzania":"TZ","thailand":"TH","togo":"TG","trinidad and tobago":"TT","tunisia":"TN","turkey":"TR","turkiye":"TR","turkmenistan":"TM","turks and caicos islands":"TC","uganda":"UG","ukraine":"UA","united arab emirates":"AE","united kingdom":"GB","united states":"US","uruguay":"UY","uzbekistan":"UZ","venezuela":"VE","vietnam":"VN","zambia":"ZM","zimbabwe":"ZW"});
export function archiveRegionFlag(label){
  if(typeof label!=="string")return null;
  const key=label.normalize("NFKD").replace(/\p{M}/gu,"").trim().toLowerCase();
  if(!Object.hasOwn(ARCHIVE_REGION_CODES,key))return null;
  const code=ARCHIVE_REGION_CODES[key];
  return Array.from(code,c=>String.fromCodePoint(0x1F1E6+c.charCodeAt(0)-65)).join("");
}
export const ARCHIVED_1X2_SCOPE="PL10_ARCHIVED_1X2_NO_CURRENT_PRICE_NO_PIT";
export function scopedArchivedOdds(row){
  return row?.archived_odds_scope===ARCHIVED_1X2_SCOPE?archivedOdds(row):[null,null,null];
}
export function archivedGoalBars(row){
  if(row?.archived_score_scope!=="PL10_ARCHIVED_FT_UNAUTHENTICATED"&&
      row?.outcome?.state!=="ARCHIVED_FT_UNAUTHENTICATED")return null;
  const shown=archivedScore(row);
  if(!shown)return null;
  const values=shown.split(" – ").map(Number);
  if(values.length!==2||!values.every(x=>Number.isSafeInteger(x)&&x>=0))return null;
  return {values,max:Math.max(1,...values)};
}
