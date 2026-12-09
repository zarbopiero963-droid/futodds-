import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
const html=await readFile(process.argv[2],"utf8");
const m=/<script id="snapshot" type="application\/octet-stream">([A-Za-z0-9+/=]+)<\/script>/.exec(html);
assert(m);
globalThis.document={getElementById:(k)=>k==="snapshot"?{textContent:m[1]}:null};
const a=await readFile(new URL("./offline_adapter.mjs",import.meta.url),"utf8");
const blob=Buffer.from(a+"\nexport {__archive};").toString("base64");
const {__archive:fetch}=await import("data:text/javascript;base64,"+blob);
const mStart=performance.now();
const get=async path=>{const r=await fetch(path);assert.equal(r.status,200);return r.json()};
const meta=await get("/api/meta");
assert.equal(meta.first_date,"2024-11-11");
assert.equal(meta.last_date,"2026-12-01");
assert.equal(meta.rows,272119);
assert.equal(meta.days,744);
const first=await get("/api/matches?date=2024-11-11&limit=200");
assert.equal(first.total,113);
assert.equal(first.rows.length,113);
assert.equal(new Set(first.rows.map(x=>x.row_id)).size,113);
assert.equal(first.groups.length,69);
assert.equal(new Set(first.groups.map(x=>x.country)).size,44);
const item=await get("/api/matches/"+first.rows[0].row_id);
assert.equal(item.outcome.predictive,undefined);
assert.equal(item.outcome.provider_authenticated,false);
assert.equal(item.prediction_state,"NOT_RUN");
assert(item.outcome.archived_score?.length===2);
const no=await get("/api/matches?date=2026-12-09&limit=200");
assert.equal(no.total,0);
const narrowed=await get("/api/matches?date=2024-11-11&limit=200&hour_from=1&hour_to=1&country="+encodeURIComponent(first.rows[0].country));
assert(narrowed.total>0);
assert(narrowed.rows.every(x=>x.kickoff_local.includes("T01:")&&x.country===first.rows[0].country));
const range=await get("/api/matches?date_from=2024-11-11&date_to=2024-11-12&limit=200");
assert(range.total>113);
const later=await get("/api/matches?date=2026-11-27&limit=80");
for(const mode of ["h2h","form"]){
  let found=false;
  for(const row of later.rows){
    const hist=await get("/api/matches/"+row.row_id+"/"+mode);
    if(hist.rows.length){
      assert(hist.rows.every(x=>x.kickoff_local<row.kickoff_local&&x.season===row.season));
      assert.equal(hist.canonical_identity,false);
      await get("/api/matches/"+hist.rows[0].row_id);
      found=true;break;
    }
  }
  assert(found);
}
assert.equal((await fetch("https://example.test/api/meta")).status,404);
console.log(JSON.stringify({first:113,groups:69,nations:44,civil_dates:744,rows:272119,blank_today:true,range_and_filters:true,h2h_and_form_qualified_links:true,network_denied:true,ms:Math.round(performance.now()-mStart),peak_rss_mib:Math.round(process.resourceUsage().maxRSS/1024*10)/10}));
