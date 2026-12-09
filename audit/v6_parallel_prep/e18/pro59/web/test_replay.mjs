import {test} from "node:test";
import assert from "node:assert/strict";
import {getRoute,frameQuery,visibleFrame,SPEEDS,stepDelay,virtualPaperScenario,formatPaperAmount,normalizePaperPreferences} from "./replay.mjs";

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


test("virtual BACK and LAY use exact manual odds, liability and commission on positive scenarios only",()=>{
  const base={market:"TOTAL_25",outcome:"OVER_25",odds:"2,40",stake:"10,00",commission:"5",side:"BACK"};
  const back=virtualPaperScenario(base);
  assert.equal(formatPaperAmount(back.netIfOccurs),"+13,30");
  assert.equal(formatPaperAmount(back.netIfNotOccurs),"−10,00");
  assert.equal(formatPaperAmount(back.netIfVoid),"0,00");
  assert.equal(formatPaperAmount(back.exposure),"+10,00");
  const lay=virtualPaperScenario({...base,side:"LAY"});
  assert.equal(formatPaperAmount(lay.exposure),"+14,00");
  assert.equal(formatPaperAmount(lay.netIfOccurs),"−14,00");
  assert.equal(formatPaperAmount(lay.netIfNotOccurs),"+9,50");
  assert.equal(formatPaperAmount(lay.netIfVoid),"0,00");
});
test("manual virtual amount validations are strict; currencies, precision and markets are not inferred",()=>{
  const base={market:"BTTS",outcome:"NO",odds:"1.50",stake:"0.01",commission:"0",side:"BACK"};
  assert.equal(formatPaperAmount(virtualPaperScenario(base).netIfOccurs),"+0,01");
  assert.equal(formatPaperAmount(-50000000n),"−0,01");
  for(const entry of [{odds:""},{odds:2.1},{odds:"1"},{odds:"2e3"},{odds:"2.00001"},
    {stake:"0"},{stake:"0.001"},{stake:"€10"},{commission:"100.01"},{commission:"-1"},
    {market:"__proto__"},{outcome:"OVER_25"},{side:"BUY"}]){
    assert.throws(()=>virtualPaperScenario({...base,...entry}));
  }
});
test("local virtual preferences never persist stakes, odds, fixture, outcome results or account data",()=>{
  const v=normalizePaperPreferences({market:"BTTS",outcome:"NO",side:"LAY",commission:"3,8",
    odds:"3.00",stake:"999",fixture:"sensitive",session:"sensitive",result:"future",balance:"unauthorized"});
  assert.deepEqual(v,{market:"BTTS",outcome:"NO",side:"LAY",commission:"3,8"});
  assert.deepEqual(normalizePaperPreferences({market:"prototype",outcome:"bad",commission:"invalid"}),
    {market:"MATCH_ODDS",outcome:"HOME",side:"BACK",commission:"0"});
});
