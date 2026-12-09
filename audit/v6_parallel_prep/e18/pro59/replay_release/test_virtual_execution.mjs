import test from "node:test";
import assert from "node:assert/strict";
import {NORMALIZED_BOOK,SCOPE,simulateVirtualOrders,settleVirtualPositions} from "./virtual_execution.mjs";

const level=(liquidityId,priceMilli,sizeMinor,takerSide="BACK",selection="HOME")=>({
  liquidityId,priceMilli,sizeMinor,takerSide,selection,
});
const book=(id,observedAtMs,levels,extra={})=>({id,market:"market",observedAtMs,receivedAtMs:observedAtMs,
  sequence:1,status:"OPEN",levels,...extra});
const order=(id,extra={})=>({id,market:"market",selection:"HOME",side:"BACK",
  signalAtMs:100,latencyMs:0,requestedStakeMinor:100,limitMilli:1900,
  referenceMilli:2000,maxSlippageMilli:100,maxExposureMinor:1000,...extra});
const sim=(snapshots,orders,extra={})=>simulateVirtualOrders({snapshots,orders,asOfMs:1000,bookAttestation:NORMALIZED_BOOK,...extra});

test("observed visibility and latency; equal-time book eligible; stale capture excluded",()=>{
  const snapshots=[book("stale",99,[level("old",2500,100)],{receivedAtMs:110}),
    book("same",100,[level("equal",2000,100)],{receivedAtMs:120}),
    book("next",130,[level("next",1900,100)])];
  assert.equal(sim(snapshots,[order("one")]).results[0].snapshotId,"same");
  assert.equal(sim(snapshots,[order("two",{latencyMs:1})]).results[0].snapshotId,"next");
  assert.equal(sim(snapshots,[order("three")],{asOfMs:119}).results[0].reason,"NO_OBSERVED_ELIGIBLE_SNAPSHOT");
  assert.equal(sim(snapshots,[order("four",{latencyMs:41})],{asOfMs:130}).results[0].reason,"EXECUTION_NOT_YET_VISIBLE");
});

test("BACK high, LAY low, no relaxation of price bands and per-order LAY liability cap",()=>{
  const levels=[level("blow",1900,31),level("bhi",2500,40),level("binvalid",1899,100),
    level("lhi",2400,100,"LAY"),level("llo",2000,20,"LAY"),level("lm",2050,100,"LAY")];
  const result=sim([book("b",100,levels)],[order("back"),order("lay",{
    side:"LAY",limitMilli:2100,maxExposureMinor:50,
  })]).results;
  assert.deepEqual(result[0].fills.map(x=>x.liquidityId),["bhi","blow"]);
  assert.equal(result[0].filledStakeMinor,71);
  assert.deepEqual(result[1].fills.map(x=>[x.liquidityId,x.stakeMinor]),[["llo",20],["lm",28]]);
  assert.equal(result[1].exposureMinor,50);
  assert.equal(result[1].status,"PARTIAL_VIRTUAL_FILL");
});

test("no double use across repeated or inflated stable tranche; distinct tranche can add depth",()=>{
  const books=[book("b1",100,[level("first",2000,120)]),
    book("b2",150,[level("first",2000,200)]),
    book("b3",200,[level("first",2000,200),level("second",1950,90)])];
  const orders=[order("one"),order("two",{latencyMs:50}),order("three",{latencyMs:100})];
  assert.deepEqual(sim(books,orders).results.map(x=>x.filledStakeMinor),[100,20,90]);
  assert.deepEqual(sim(books,orders),sim(books,[...orders].reverse()));
  const conflict=book("conflict",250,[level("first",2001,200)]);
  assert.deepEqual(sim([...books,conflict],orders).results,sim(books,orders).results);
  assert.equal(sim([...books,conflict],[order("four",{latencyMs:150})]).results[0].reason,
    "LIQUIDITY_IDENTITY_CONFLICT");
});

test("zero/liquidity missing, market closed vs unknown, and unattested provider semantics",()=>{
  const o=[order("one")];
  assert.equal(sim([book("b",100,[level("zero",2000,0)])],o).results[0].status,"NON_FILL");
  assert.equal(sim([book("b",100,[level("miss",2000,null)])],o).results[0].status,"NOT_VERIFIABLE");
  assert.equal(sim([book("b",100,null)],o).results[0].reason,"BOOK_DEPTH_MISSING");
  assert.equal(sim([book("b",100,[],{status:"SUSPENDED"})],o).results[0].reason,"MARKET_SUSPENDED");
  assert.equal(sim([book("b",100,[],{status:"UNKNOWN"})],o).results[0].status,"NOT_VERIFIABLE");
  assert.equal(sim([book("b",100,[])],o,{bookAttestation:{...NORMALIZED_BOOK,scope:"REAL"}}).results[0].reason,
    "UNATTESTED_SIZE_SIDE_OR_LIQUIDITY_IDENTITY");
});

test("cohort commission only on positive market net; negative, void and unknown separate",()=>{
  const book0=book("b",100,[level("bach",3000,100),level("lay",2000,100,"LAY")]);
  const orders=[order("back"),order("lay",{side:"LAY",limitMilli:2100})];
  const virtual=sim([book0],orders);
  assert.equal(virtual.scope,SCOPE);
  assert.equal(virtual.observedFills,false);
  const settle=(state,winningSelection,feeBps)=>settleVirtualPositions(virtual,{feeBps,outcomes:[
    {market:"market",state,...(winningSelection?{winningSelection}:{})},
  ]}).markets[0];
  assert.deepEqual(settle("SETTLED","HOME",500),{market:"market",status:"SETTLED_VIRTUAL",grossMinor:100,feeMinor:5,netMinor:95});
  assert.equal(settle("SETTLED","AWAY",500).feeMinor,0);
  assert.equal(settle("VOID",null,500).netMinor,0);
  assert.equal(settle("UNKNOWN",null,500).netMinor,null);
  const lost=sim([book0],[order("lay",{side:"LAY",limitMilli:2100})]);
  assert.deepEqual(settleVirtualPositions(lost,{feeBps:500,outcomes:[
    {market:"market",state:"SETTLED",winningSelection:"HOME"},
  ]}).markets[0],{market:"market",status:"SETTLED_VIRTUAL",grossMinor:-100,feeMinor:0,netMinor:-100});
});
