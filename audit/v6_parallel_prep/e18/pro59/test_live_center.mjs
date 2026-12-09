import test from "node:test";
import assert from "node:assert/strict";
import {createCenter, ingest, replayCenter, viewCenter} from "./live_center.mjs";

const fixture=(revision,seenAtMs,patch={},opts={})=>({
  source:"feedA",kind:"FIXTURE",fixtureId:"fixtureA",revision,seenAtMs,observedAtMs:seenAtMs,
  payload:{status:"IN_PROGRESS",country:"Italy",competition:"A",home:"Home",away:"Away",
           score:null,kickoffMs:1000,...patch},...opts});
const event=(revision,seenAtMs,payload,opts={})=>({
  source:"feedA",kind:"EVENT",fixtureId:"fixtureA",revision,seenAtMs,observedAtMs:seenAtMs,
  payload:{eventId:"goal1",...payload},...opts});
const goal={state:"REPORTED",eventType:"GOAL",minute:10,side:"HOME"};
const heart=(source,seenAtMs)=>({source,seenAtMs,kind:"HEARTBEAT"});
const add=(s,f)=>ingest(s,f,f.seenAtMs);
const view=(s,asOfMs,filters={})=>viewCenter(s,{asOfMs,...filters});

test("no feed, no invented fixture or score; heartbeat only marks transport",()=>{
  let s=createCenter({staleMs:1000});
  assert.equal(view(s,100).feedHealth,"NO_FEED");
  s=add(s,event(1,100,goal));
  assert.equal(view(s,100).rows.length,0);
  s=add(s,fixture(1,200));
  const first=view(s,200).rows[0];
  assert.equal(first.score,null);
  assert.equal(first.events.length,1);
  assert.equal(first.isInProgress,true);
  s=add(s,heart("feedA",1400));
  const late=view(s,1400).rows[0];
  assert.equal(late.status,"STALE_UNCONFIRMED");
  assert.equal(late.sourceLastSeenAtMs,1400);
  assert.equal(late.reportedStatus,"IN_PROGRESS");
  assert.equal(late.isInProgress,false);
  assert.equal(view(s,3000).feedHealth,"STALE");
});

test("dedupe, cancellation before original, revisions, equal-revision conflict",()=>{
  let s=add(createCenter(),fixture(1,100));
  s=add(s,event(2,120,{state:"CANCELLED"}));
  s=add(s,event(1,130,goal,{observedAtMs:110}));
  assert.deepEqual(view(s,130).rows[0].events,[]);
  s=add(s,event(3,140,goal));
  s=add(s,event(3,150,goal,{observedAtMs:140}));
  assert.equal(view(s,150).rows[0].events.length,1);
  s=add(s,event(3,160,{...goal,side:"AWAY"},{observedAtMs:140}));
  assert.deepEqual(view(s,160).rows[0].events,[]);
  s=add(s,event(4,170,{...goal,side:"AWAY"}));
  assert.equal(view(s,170).rows[0].events[0].side,"AWAY");
  assert.equal(view(s,170).rows[0].score,null);
});

test("FT score comes only from fixture; older revisions and implicit terminal reopening rejected",()=>{
  let s=add(createCenter({staleMs:1000}),fixture(2,100,{status:"FINISHED",score:{home:2,away:1}}));
  s=add(s,fixture(1,200,{status:"IN_PROGRESS",score:{home:1,away:0}},{observedAtMs:90}));
  assert.equal(view(s,3000).rows[0].status,"FINISHED");
  assert.deepEqual(view(s,3000).rows[0].score,{home:2,away:1});
  s=add(s,fixture(3,210));
  assert.equal(view(s,210).rows[0].status,"CONFLICT_UNCONFIRMED");
  assert.equal(view(s,210).rows[0].score,null);
  s=add(s,fixture(4,220,{correctsTerminal:true}));
  assert.equal(view(s,220).rows[0].status,"IN_PROGRESS");
});

test("replay uses identical visible prefix, excludes unseen frames and rejects past state peeks",()=>{
  const frames=[fixture(2,130,{status:"FINISHED",score:{home:3,away:0}}),fixture(1,100),event(1,120,goal)];
  const historical=replayCenter(frames,{asOfMs:115});
  assert.equal(view(historical,115).mode,"HISTORICAL_TEST");
  assert.equal(view(historical,115).rows[0].score,null);
  assert.deepEqual(view(historical,115).rows[0].events,[]);
  const beforeFinish=add(add(createCenter(),frames[1]),frames[2]);
  assert.deepEqual(view(replayCenter(frames,{asOfMs:125}),125).rows,view(beforeFinish,125).rows);
  assert.equal(view(replayCenter(frames,{asOfMs:140}),140).rows[0].status,"FINISHED");
  assert.throws(()=>view(beforeFinish,100),RangeError);
  assert.throws(()=>ingest(beforeFinish,frames[0],110),RangeError);
  assert.throws(()=>add(beforeFinish,fixture(3,99)),RangeError);
});

test("source namespaces, country/league grouping, sorting, and selective focus",()=>{
  let s=add(createCenter(),fixture(1,100,{status:"SCHEDULED"}));
  s=add(s,fixture(1,200,{country:"France",competition:"B"},{source:"feedB"}));
  s=add(s,fixture(2,300,{status:"FINISHED",score:{home:1,away:1}}));
  const both=view(s,300);
  assert.equal(both.rows.length,2);
  assert.equal(both.rows[0].source,"feedB");
  assert.equal(both.groups.length,2);
  assert.equal(view(s,300,{source:"feedC"}).feedHealth,"NO_FEED");
  assert.equal(view(s,300,{country:"Italy",competition:"A",statuses:["FINISHED"]}).rows[0].source,"feedA");
  assert.equal(view(s,300,{groupBy:"flat"}).groups.length,1);
  assert.throws(()=>add(s,fixture(3,400,{score:{home:0,away:-1}})),TypeError);
  assert.throws(()=>add(s,fixture(3,400,{}, {observedAtMs:401})),TypeError);
});

test("explicit feed transition, confirmed zero, and suppress assistant with stable archived evidence",()=>{
  const ctrl=(status,seenAtMs)=>({source:"feedA",kind:"CONNECTION",seenAtMs,payload:{status}});
  const census=(activeCount,seenAtMs)=>({source:"feedA",kind:"CENSUS",seenAtMs,payload:{activeCount,state:"RECONCILED_COMPLETE"}});
  let s=createCenter({staleMs:1000});
  s=add(s,ctrl("OFF",100));
  assert.equal(view(s,100).feeds[0].connection,"OFF");
  assert.equal(view(s,100).assistantStatus,"UNAVAILABLE");
  s=add(s,ctrl("CONNECTING",200));
  assert.equal(view(s,200).feeds[0].activeCount,null);
  s=add(s,ctrl("ONLINE",300));
  assert.equal(view(s,300).feeds[0].connection,"CONNECTING");
  s=add(s,census(0,400));
  assert.equal(view(s,400).feeds[0].confirmedZero,true);
  assert.equal(view(s,400).feeds[0].activeCount,0);
  assert.equal(view(s,400).assistantStatus,"NOT_COMPUTABLE");
  s=add(s,fixture(1,500,{score:{home:0,away:0}}));
  assert.equal(view(s,500).feeds[0].activeCountState,"MISSING");
  assert.deepEqual(view(s,500).rows[0].score,{home:0,away:0});
  s=add(s,ctrl("DISCONNECTED",600));
  const disconnected=view(s,600);
  assert.equal(disconnected.feeds[0].connection,"DISCONNECTED");
  assert.equal(disconnected.feeds[0].lastSeenAtMs,500);
  assert.equal(disconnected.rows[0].status,"FEED_UNAVAILABLE");
  assert.equal(disconnected.rows[0].scoreState,"STALE");
  assert.equal(disconnected.rows[0].isInProgress,false);
  assert.equal(disconnected.suppressAssistant,true);
  s=add(s,ctrl("RECONNECTING",700));
  assert.equal(view(s,700).feeds[0].connection,"RECONNECTING");
  s=add(s,ctrl("ONLINE",800));
  assert.equal(view(s,800).rows[0].isInProgress,false);
  assert.equal(view(s,1600).feeds[0].connection,"STALE");
  s=add(s,fixture(2,1700));
  assert.equal(view(s,1700).rows[0].scoreState,"MISSING");
  assert.equal(view(s,1700).feeds[0].connection,"CONNECTING");
  assert.equal(view(s,1700).assistantStatus,"UNAVAILABLE");
  s=add(s,census(1,1800));
  assert.equal(view(s,1800).feeds[0].connection,"ONLINE");
  assert.equal(view(s,1800).suppressAssistant,true);
});
