import {test} from "node:test";
import assert from "node:assert/strict";
import {getRoute} from "./replay.mjs";
import {assistantAnswer,localAssessmentURL,INTENTS} from "./replay_assistant.mjs";

const current = {position:2,fixture:{home:"Home",away:"Away",future_result:"SECRET"},
  clock:"20:35:12",score:[0,0],stats:[{label:"Tiri",value:0}],
  markets:[{label:"1X2",runners:[{label:"1",back:2.6,lay:2.7}]}]};
const qualified = () => ({position:2,scope:"LIVE_ASSISTANT_READ_ONLY_REPLAY",status:"QUALIFIED_ARTIFACT",
  pit_certified:true,probability:{market:"Mercato",selection:"Casa",value_exact:"19/40"},
  evidence:{current_frame_sha256:"a".repeat(64)}});

test("canned answers preserve observed zero and never reconstruct unknown values",()=>{
  assert.equal(INTENTS.length,6);
  assert(assistantAnswer("situation",current).facts.some(x=>x.value==="0 – 0"));
  assert.deepEqual(assistantAnswer("statistics",current).facts,[{label:"Tiri",value:"0"}]);
  assert.match(assistantAnswer("quotes",current).message,/non rappresentano probabilità/i);
  assert(!JSON.stringify(assistantAnswer("situation",current)).includes("SECRET"));
  assert.deepEqual(assistantAnswer("statistics",{...current,stats:null}).facts,[]);
  assert.throws(()=>assistantAnswer("invent",current),TypeError);
});
test("no qualified probability exists without exact current-frame custody and PIT",()=>{
  assert.deepEqual(assistantAnswer("probability",current).facts,[]);
  const a=qualified();a.position=1;
  assert.deepEqual(assistantAnswer("probability",current,a).facts,[]);
  const b=qualified();b.pit_certified=false;
  assert.deepEqual(assistantAnswer("probability",current,b).facts,[]);
  assert.deepEqual(assistantAnswer("probability",current,qualified()).facts,[{label:"Mercato · Casa",value:"47,50%"}]);
  const c=qualified();c.probability.value_exact="2/0";
  assert.deepEqual(assistantAnswer("probability",current,c).facts,[]);
});
test("assistant requests cannot seek, send a cutoff, or use external input as a route",()=>{
  const url=localAssessmentURL(getRoute("?match=synthetic-case&position=999"),"synthetic-session-only");
  const parsed=new URL(url,"http://127.0.0.1:8000");
  assert.equal(parsed.pathname,"/api/replay/assistant");
  assert.deepEqual([...parsed.searchParams.keys()],["match","mode","session"]);
  assert.equal(parsed.searchParams.get("mode"),"blind");
  assert.equal(localAssessmentURL(getRoute("?match=https://external.test"),"synthetic-session-only"),null);
});
test("alerts require explicit current binding and an allowlisted factual kind",()=>{
  const digest="a".repeat(64), a=qualified();
  a.alerts=[{kind:"ARCHIVED_SCORE_FIELD_CHANGED",position:2,evidence_sha256:digest},
    {kind:"ARCHIVED_SCORE_FIELD_CHANGED",position:1,evidence_sha256:digest},
    {kind:"Future payout",position:2,evidence_sha256:digest},
    {kind:"LONG_ARCHIVE_INTERVAL",position:2,evidence_sha256:"b".repeat(64)},
    {kind:"ARCHIVED_SCORE_FIELD_CHANGED",position:2,evidence_sha256:"unverified"}];
  assert.deepEqual(assistantAnswer("alerts",current,a).facts,[{label:"Osservazione",value:"Registrazione del punteggio cambiata"}]);
});
