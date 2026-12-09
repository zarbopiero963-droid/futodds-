import {test} from "node:test";
import {observedQuoteSeries} from "./replay.mjs";
import assert from "node:assert/strict";
import {getRoute,frameQuery,visibleFrame,SPEEDS,stepDelay,virtualPaperScenario,formatPaperAmount,normalizePaperPreferences,archivedWallClock,observedPaperQuote,compareObservedPaperScenario} from "./replay.mjs";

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


const archived=(position=0,back=2.4,lay=2.4)=>({
  token,position,clock:"2026-09-16T18:35:12.123456",archivedQuoteEligible:true,
  markets:[{label:"Over/Under 2,5",runners:[{label:"OVER_25",back,lay},{label:"UNDER_25",back:1.55,lay:1.61}]}],
});
const observedIntent={market:"TOTAL_25",outcome:"OVER_25",side:"LAY"};

test("archive wall-clock localizes without inventing timezone, date or precision",()=>{
  assert.equal(archivedWallClock("2026-09-16T18:35:12.123456"),
    "16/09/2026 · 18:35:12,123456 · fuso non attestato");
  assert.equal(archivedWallClock("2024-02-29T23:59:59+01:00"),
    "29/02/2024 · 23:59:59 · fuso riportato +01:00");
  assert.equal(archivedWallClock("20:35:12"),"20:35:12 · fuso non attestato");
  for(const s of ["2026-02-29T10:00:00","2026-11-31T10:00:00","23:59:60","10:00","FT","00:00:00+10:75"]){
    assert.equal(archivedWallClock(s),null);
  }
});
test("observed quotes only bind a matching currently revealed market, runner, side and timestamp",()=>{
  assert.equal(observedPaperQuote(archived(),observedIntent)?.odds,"2.4");
  assert.equal(observedPaperQuote(archived(0,2.4,null),observedIntent),null);
  assert.equal(observedPaperQuote(archived(0,2.4,2.40001),observedIntent),null);
  assert.equal(observedPaperQuote({...archived(),clock:"Finale"},observedIntent),null);
  assert.equal(observedPaperQuote({...archived(),archivedQuoteEligible:false},observedIntent),null);
  const x=archived(); x.markets.push(x.markets[0]);
  assert.equal(observedPaperQuote(x,observedIntent),null);
  const wrong=archived();wrong.markets[0].runners[0].label="over probably 2.5";
  assert.equal(observedPaperQuote(wrong,observedIntent),null);
});
test("premium quote comparisons are separate same-side scenarios and never use a future opening",()=>{
  const opening={quote:observedPaperQuote(archived(3),observedIntent),params:{stake:"10",commission:"5"}};
  const improved=compareObservedPaperScenario(opening,archived(4,2.51,2.6));
  assert.equal(improved.currentQuote.odds,"2.6"); // LAY, not visible BACK at 2.51.
  assert.equal(formatPaperAmount(improved.deltaIfOccurs),"−2,00");
  assert.equal(formatPaperAmount(improved.deltaIfNotOccurs),"0,00");
  assert.equal(compareObservedPaperScenario(opening,archived(4,2.51,null)),null);
  assert.equal(compareObservedPaperScenario(opening,archived(3)),null);
  assert.equal(compareObservedPaperScenario(opening,archived(2)),null);
  assert.equal(compareObservedPaperScenario(opening,{...archived(4),token:"other-verified-session"}),null);
});

test("the observed price chart never receives data past the visible playhead",()=>{
  const base={token,clock:"20:35:12",archivedQuoteEligible:true,markets:[{label:"1X2",runners:[{label:"Casa",back:2.6,lay:2.7}]}]};
  const a={...base,position:0,relMs:100}, b={...base,position:1,relMs:120};
  const b2={...b,markets:[{label:"1X2",runners:[{label:"Casa",back:99}]}]};
  const request={market:"MATCH_ODDS",outcome:"HOME"};
  assert.deepEqual(observedQuoteSeries([a,b],0,request),observedQuoteSeries([a,b2],0,request));
  const rows=observedQuoteSeries([a,b2],1,request);
  assert.equal(Number(rows[1].back),99);
  assert.equal(rows[1].lay,null);
});
