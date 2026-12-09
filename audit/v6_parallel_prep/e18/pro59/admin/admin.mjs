const $=id=>document.getElementById(id);
const day=$("day"),status=$("status"),form=$("export");
const originFetch=globalThis.fetch.bind(globalThis);
let archiveLoad;
async function loadArchive(){
  const asset=await originFetch("/",{credentials:"same-origin",redirect:"error",cache:"no-store"});
  if(!asset.ok)throw Error("Archivio non disponibile.");
  const node=new DOMParser().parseFromString(await asset.text(),"text/html")
    .querySelector('script#snapshot[type="application/octet-stream"]');
  if(!node||!node.textContent||node.textContent.length>8_000_000)throw Error("Archivio non disponibile.");
  document.head.append(node);
}
function download(data,extension){
  const u=URL.createObjectURL(new Blob([data],{type:extension==="csv"?"text/csv;charset=utf-8":"application/json"}));
  const link=document.createElement("a");
  link.href=u;link.download="matchpilot-"+day.value+"."+extension;link.click();setTimeout(()=>URL.revokeObjectURL(u),2000);
}
form.addEventListener("submit",async e=>{
  e.preventDefault();
  const format=e.submitter?.value;
  if(!["csv","json"].includes(format)||!validDay(day.value))return;
  for(const button of form.querySelectorAll("button"))button.disabled=true;
  status.textContent="Preparazione in corso…";
  try{
    archiveLoad??=loadArchive().catch(err=>{archiveLoad=undefined;throw err});
    await archiveLoad;
    let page=1,total,output=[];
    do {
      const q=new URLSearchParams({date:day.value,limit:"200",page:String(page++)});
      const r=await __archive("/api/matches?"+q);
      if(!r.ok||page>21)throw Error("Esportazione non disponibile.");
      const d=await r.json();total=d.total;output.push(...d.rows);
      if(!d.rows.length)break;
    }while(output.length<total);
    if(!output.length){status.textContent="Nessuna partita per questa giornata.";return;}
    if(output.length!==total)throw Error("Esportazione non disponibile.");
    const select=r=>({date:r.date,kickoff_local:r.kickoff_local,country:r.country,league:r.league,season:r.season,home:r.home,away:r.away,
      stato_archivio:archivedStatus(r.archived_status),risultato_archivio:archivedScore(r),quote_archivio_1x2:archivedOdds(r)});
    download(format==="csv"?csvRows(output):JSON.stringify({scope:"Partite d’archivio",timezone:"Europe/Rome",rows:output.map(select)},null,2),format);
    status.textContent=output.length+" partite esportate.";
  }catch{status.textContent="Esportazione non disponibile. Riprova tra poco.";}
  finally{for(const button of form.querySelectorAll("button"))button.disabled=false;}
});
function drawDiagnostic(){
  const v=window.visualViewport,d=document.documentElement;
  $("diagnostic").textContent=JSON.stringify({
    layout:window.innerWidth,client:d.clientWidth,scrollWidth:d.scrollWidth,
    screenWidth:screen.width,visualWidth:v?.width??null,scale:v?.scale??null,DPR:devicePixelRatio,
    embedded:window.top!==window.self,coarse:matchMedia("(pointer:coarse)").matches,
    hover:matchMedia("(hover:hover)").matches,max680:matchMedia("(max-width:680px)").matches,
    bodyFont:getComputedStyle(document.body).fontSize
  },null,2);
}
window.addEventListener("resize",drawDiagnostic,{passive:true});
window.visualViewport?.addEventListener("resize",drawDiagnostic,{passive:true});
const x=new URLSearchParams(location.search);
if(x.get("display")==="1")$("display").open=true;
if(validDay(x.get("data")))day.value=x.get("data");
drawDiagnostic();
