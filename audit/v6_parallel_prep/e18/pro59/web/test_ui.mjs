import {test} from "node:test";
import assert from "node:assert/strict";
import {todayRome, validDay, shift, shiftMonth, route, makeHref, clock, csvRows, fixtureScore} from "./ui.mjs";
test("Today is Rome civil date, increment is independent of DST",()=>{
  assert.equal(todayRome(new Date("2024-11-10T23:10:00Z")),"2024-11-11");
  assert.equal(shift("2025-03-30",1),"2025-03-31");
  assert.equal(shift("2025-10-27",-1),"2025-10-26");
  assert.equal(shiftMonth("2025-01",-1),"2024-12");
  assert.equal(validDay("2025-02-29"),false);
});
test("safe deep links and IT clock",()=>{
  assert.deepEqual(route(makeHref("2024-11-11","0")),{day:"2024-11-11",id:"0"});
  assert.deepEqual(route("#data=bad&partita=%3Cimg%3E"),{day:null,id:null});
  assert.equal(clock("2024-11-11T01:00:00+01:00"),"01:00");
});
test("archived score must be explicitly classified and numeric",()=>{
  assert.equal(fixtureScore({state:"ARCHIVED_FT_UNAUTHENTICATED",archived_score:[0,0]}),"0 – 0");
  assert.equal(fixtureScore({state:"MISSING",archived_score:[0,0]}),null);
});
test("CSV output does not activate formula strings",()=>{
  assert.match(csvRows([{home:" =x",away:'a"b'}]),/"' =x","a""b"/);
});
