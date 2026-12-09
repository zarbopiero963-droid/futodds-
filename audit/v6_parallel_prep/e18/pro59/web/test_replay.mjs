import {test} from "node:test";
import assert from "node:assert/strict";
import {getRoute,frameQuery,visibleFrame,SPEEDS,stepDelay} from "./replay.mjs";

const route=getRoute("?match=synthetic-case");
const token="synthetic-session-only";
const envelope=()=>{
  return {status:"OK",session:token,fixture:{home:"Home",away:"Away",future_result:"SECRET"},
    frame:{position:0,clock_label:"20:35:12",rel_ms:0,score:{home:0,away:0},
      stats:[{label:"Tiri",value:0},{label:"Finale",value:"1 – 2"},{label:"Dati",value:"full time"}],
      markets:[{label:"1X2",runners:[{label:"1",back:2.6,lay:{odds:2.7}},{label:"X",back:1,lay:"5.0"}]}],
      unobserved:{future_result:"SECRET"}},
    navigation:{max_position:600,can_prev:false,can_next:false}};
};
test("blind first request has no token or cursor; later commands require opaque token",()=>{
  assert.equal(String(frameQuery(route,"start",null,null,-1)),"match=synthetic-case&mode=blind&action=start");
  assert.throws(()=>frameQuery(route,"seek",0,null,0),TypeError);
  const a=frameQuery(route,"seek",0,token,2);
  assert.equal(a.get("session"),token);
  assert.equal(a.get("position"),"0");
  assert.throws(()=>frameQuery(route,"seek",3,token,2),TypeError);
  assert.equal(frameQuery(route,"next",null,token,0).get("position"),null);
  assert.equal(getRoute("?match=https://external.test").match,null);
});
test("blind rendering ignores final scalars and unseen counts, preserving observed zero",()=>{
  const f=visibleFrame(envelope(),"blind","start",-1,null,null);
  assert.equal(f.fullMax,null);
  assert.equal(f.canNext,true);
  assert.deepEqual(f.score,[0,0]);
  assert.deepEqual(f.stats,[{label:"Tiri",value:0}]);
  assert.deepEqual(f.markets,[{label:"1X2",runners:[{label:"1",back:2.6,lay:2.7}]}]);
  assert(!JSON.stringify(f).includes("SECRET"));
});
test("terminal, discontinuous, and stale-session frames are refused",()=>{
  const terminal=envelope();terminal.frame.terminal=true;
  assert.throws(()=>visibleFrame(terminal,"blind","start",-1,null,null),TypeError);
  assert.throws(()=>visibleFrame(envelope(),"blind","next",0,token,null),TypeError);
  assert.throws(()=>visibleFrame(envelope(),"blind","seek",1,"stale-session-token",0),TypeError);
  assert.equal(visibleFrame(envelope(),"full","start",-1,null,null).fullMax,600);
});
test("speed uses completed relative delta, otherwise discrete fallback",()=>{
  assert.deepEqual(SPEEDS,[1,2,5,10,30,60]);
  assert.equal(stepDelay(10,61000,1000),6000);
  assert.equal(stepDelay(2,null,null),600);
  assert.throws(()=>stepDelay(3,2000,0),TypeError);
});
