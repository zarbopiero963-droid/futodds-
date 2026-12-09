import {test} from "node:test";
import assert from "node:assert/strict";
import {todayRome, validDay, shift, shiftMonth, route, makeHref, clock, csvRows, fixtureScore, dateWindow, archiveParams, archivedStatus, archivedScore, archivedOdds} from "./ui.mjs";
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

test("range links preserve the dashboard context when opening details",()=>{
  assert.deepEqual(route(makeHref("2024-11-11","0","2024-11-13")),
    {day:"2024-11-11",end:"2024-11-13",id:"0"});
  assert.deepEqual(route(makeHref("2024-11-11",null,"2024-11-13")),
    {day:"2024-11-11",end:"2024-11-13",id:null});
  assert.deepEqual(dateWindow("2024-11-11","2024-11-11"),{day:"2024-11-11",end:null});
  assert.throws(()=>dateWindow("2024-11-11","2024-11-10"),TypeError);
});
test("date range and date use mutually exclusive backend parameters",()=>{
  const filters=new URLSearchParams({season:"2024-2025",status:"FT",hour_from:"0"});
  const range=archiveParams("2024-11-11","2024-11-13",filters,2);
  assert.equal(range.get("date"),null);
  assert.equal(range.get("date_from"),"2024-11-11");
  assert.equal(range.get("date_to"),"2024-11-13");
  assert.equal(range.get("status"),"FT");
  assert.equal(range.get("season"),"2024-2025");
  assert.equal(range.get("hour_from"),"0");
  assert.equal(range.get("page"),"2");
  const day=archiveParams("2024-11-11",null,new URLSearchParams(),1);
  assert.equal(day.get("date_from"),null);
  assert.equal(day.get("date_to"),null);
  assert.equal(day.get("date"),"2024-11-11");
});
test("0–0 counts only as archived FT and bad odds are not rendered",()=>{
  assert.equal(archivedScore({archived_status:"FT",archived_score:[0,0]}),"0 – 0");
  assert.equal(archivedScore({archived_status:"NS",archived_score:[0,0]}),null);
  assert.equal(archivedStatus("NOT_RUN"),"Altro stato d’archivio");
  assert.deepEqual(archivedOdds({archived_odds_1x2:{home:2.1,draw:1,away:"5.3"}}),[2.1,null,null]);
});

test("sports monograms are deterministic and the date strip crosses month boundaries",async()=>{
  const {teamMark,displayedDayStrip}=await import("./ui.mjs");
  assert.equal(teamMark("Équipe Réserve"),"ER");
  assert.equal(teamMark("Roma"),"RO");
  assert.equal(teamMark(null),"•");
  assert.deepEqual(displayedDayStrip("2026-01-01"),[
    "2025-12-29","2025-12-30","2025-12-31","2026-01-01","2026-01-02","2026-01-03","2026-01-04"]);
});

test("geographic flag lookup is exact, with neutral fallback for non-ISO competitions",async()=>{
  const {archiveRegionFlag}=await import("./ui.mjs");
  assert.equal(archiveRegionFlag("Italy"),"🇮🇹");
  assert.equal(archiveRegionFlag("Guatemala"),"🇬🇹");
  assert.equal(archiveRegionFlag("Curaçao"),"🇨🇼");
  assert.equal(archiveRegionFlag("World"),null);
  assert.equal(archiveRegionFlag("Northern Ireland"),null);
  assert.equal(archiveRegionFlag("FR-club"),null);
  assert.equal(archiveRegionFlag("__proto__"),null);
});
test("fixture odds must have the archived scope and retain strict decimal validity",async()=>{
  const {scopedArchivedOdds,ARCHIVED_1X2_SCOPE}=await import("./ui.mjs");
  const row={archived_odds_1x2:{home:2.1,draw:1,away:Infinity}};
  assert.deepEqual(scopedArchivedOdds(row),[null,null,null]);
  assert.deepEqual(scopedArchivedOdds({...row,archived_odds_scope:ARCHIVED_1X2_SCOPE}),[2.1,null,null]);
});
test("observed chart never substitutes a result for a missing or unqualified record",async()=>{
  const {archivedGoalBars}=await import("./ui.mjs");
  const row={archived_status:"FT",archived_score:[0,0],archived_score_scope:"PL10_ARCHIVED_FT_UNAUTHENTICATED"};
  assert.deepEqual(archivedGoalBars(row),{values:[0,0],max:1});
  assert.deepEqual(archivedGoalBars({...row,archived_score:[3,0]}),{values:[3,0],max:3});
  assert.equal(archivedGoalBars({...row,archived_status:"NS"}),null);
  assert.equal(archivedGoalBars({...row,archived_score_scope:"UNQUALIFIED"}),null);
});
