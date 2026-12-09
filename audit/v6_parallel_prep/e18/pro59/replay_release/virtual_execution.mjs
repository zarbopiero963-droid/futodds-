/** Deterministic synthetic book execution. No feeds, credentials, orders or observed fill claims. */
export const SCOPE = "SYNTHETIC_VIRTUAL_EXECUTION_NOT_OBSERVED";
export const NORMALIZED_BOOK = Object.freeze({
  scope:"SYNTHETIC_ONLY", side:"TAKER_CAN_BACK_OR_LAY",
  size:"BACKER_STAKE_MINOR", odds:"DECIMAL_MILLI",
  liquidityIdentity:"STABLE_NONREPLENISHING_TRANCHE", depth:"COMPLETE_SYNTHETIC_CUT",
});
const STATE = new Set(["OPEN","SUSPENDED","CLOSED","UNKNOWN"]);
const SIDE = new Set(["BACK","LAY"]);
const ID = /^[A-Za-z0-9_][A-Za-z0-9_.-]{0,79}$/;
const TIME_MAX=253402300800000, MAX_STAKE=1_000_000_000, MAX_ODDS=1_000_000;
const bounded=(v,a,b)=>Number.isSafeInteger(v)&&a<=v&&v<=b;
const cmp=(a,b)=>a<b?-1:a>b?1:0;
const own=(o,k)=>Object.hasOwn(o,k);
const plain=o=>o!==null&&typeof o==="object"&&(Object.getPrototypeOf(o)===Object.prototype||Object.getPrototypeOf(o)===null);
function fields(o,req,opt=[]){
  if(!plain(o)||req.some(k=>!own(o,k))||Object.keys(o).some(k=>!req.includes(k)&&!opt.includes(k))){
    throw new TypeError("invalid closed synthetic execution record");
  }
}
function identifier(s){
  if(typeof s!=="string"||!ID.test(s)) throw new TypeError("invalid synthetic identifier");
  return s;
}
function clock(t){if(!bounded(t,0,TIME_MAX)) throw new RangeError("invalid logical clock"); return t;}
function stake(s){if(!bounded(s,1,MAX_STAKE)) throw new RangeError("invalid integer stake");}
function price(p){if(!bounded(p,1001,MAX_ODDS)) throw new RangeError("invalid integer decimal price");}
function k(...args){return JSON.stringify(args);}
function attest(x){
  return plain(x)&&Object.keys(x).length===Object.keys(NORMALIZED_BOOK).length &&
    Object.keys(NORMALIZED_BOOK).every(key=>own(x,key)&&x[key]===NORMALIZED_BOOK[key]);
}

function validateOrder(o){
  fields(o,["id","market","selection","side","signalAtMs","latencyMs",
            "requestedStakeMinor","limitMilli","referenceMilli","maxSlippageMilli","maxExposureMinor"]);
  identifier(o.id);identifier(o.market);identifier(o.selection);
  if(!SIDE.has(o.side)) throw new TypeError("invalid order side");
  clock(o.signalAtMs);stake(o.requestedStakeMinor);price(o.limitMilli);price(o.referenceMilli);
  if(!bounded(o.latencyMs,0,86_400_000)||!bounded(o.signalAtMs+o.latencyMs,0,TIME_MAX)
     ||!bounded(o.maxSlippageMilli,0,MAX_ODDS)||!bounded(o.maxExposureMinor,0,MAX_STAKE*1000)){
    throw new RangeError("invalid execution constraints");
  }
  return {...o,eligibleAtMs:o.signalAtMs+o.latencyMs};
}

function prepareSnapshots(snapshots,asOfMs){
  const prefixByMarket=new Map(), seenIDs=new Set(), ticks=new Set();
  for(const s of snapshots){
    // Needed only to determine visibility. Future book payload is never read.
    if(!plain(s)) throw new TypeError("invalid synthetic snapshot envelope");
    const received=clock(s.receivedAtMs);
    if(received>asOfMs) continue;
    fields(s,["id","market","observedAtMs","receivedAtMs","sequence","status","levels"]);
    identifier(s.id);identifier(s.market);
    if(clock(s.observedAtMs)>received||!bounded(s.sequence,0,1e9)||!STATE.has(s.status)){
      throw new TypeError("invalid snapshot time, sequence, or state");
    }
    const tick=k(s.market,s.observedAtMs,s.sequence);
    if(seenIDs.has(s.id)||ticks.has(tick)) throw new TypeError("duplicate or ambiguous synthetic snapshot");
    seenIDs.add(s.id);ticks.add(tick);
    if(s.levels!==null&&(!Array.isArray(s.levels)||s.levels.length>256)) throw new TypeError("invalid synthetic depth");
    const levels=s.levels?.map(x=>{
      fields(x,["liquidityId","selection","takerSide","priceMilli","sizeMinor"]);
      identifier(x.liquidityId);identifier(x.selection);
      if(!SIDE.has(x.takerSide)) throw new TypeError("invalid normalized taker side");
      price(x.priceMilli);
      if(x.sizeMinor!==null&&!bounded(x.sizeMinor,0,MAX_STAKE)) throw new TypeError("invalid level size");
      return {...x};
    })??null;
    if(!prefixByMarket.has(s.market)) prefixByMarket.set(s.market,[]);
    prefixByMarket.get(s.market).push({...s,levels});
  }
  for(const a of prefixByMarket.values()){
    // Validate identities at each receipt prefix, never using a later book
    // to invalidate an already evaluated earlier execution.
    a.sort((x,y)=>x.receivedAtMs-y.receivedAtMs||x.sequence-y.sequence||cmp(x.id,y.id));
    const identities=new Map(), upper=new Map(), unresolved=new Set();
    for(const snapshot of a){
      const ids=new Set();
      for(const l of snapshot.levels??[]){
        const id=l.liquidityId, signature=k(l.selection,l.takerSide,l.priceMilli);
        if(ids.has(id)||identities.has(id)&&identities.get(id)!==signature) unresolved.add(id);
        ids.add(id);identities.set(id,signature);
        if(l.sizeMinor!==null)upper.set(id,Math.min(l.sizeMinor,upper.get(id)??Infinity));
      }
      snapshot.levels=snapshot.levels?.map(l=>({...l,identityConflict:unresolved.has(l.liquidityId),
        conservativeSizeMinor:l.sizeMinor===null?null:upper.get(l.liquidityId)}))??null;
    }
  }
  return prefixByMarket;
}

function ceilLiability(stakeMinor,priceMilli){
  return Number((BigInt(stakeMinor)*BigInt(priceMilli-1000)+999n)/1000n);
}
function affordable(side,cap,p){
  return side==="BACK"?cap:Number(BigInt(cap)*1000n/BigInt(p-1000));
}
function accepts(o,p){
  return o.side==="BACK" ? p>=o.limitMilli&&p>=o.referenceMilli-o.maxSlippageMilli :
    p<=o.limitMilli&&p<=o.referenceMilli+o.maxSlippageMilli;
}

export function simulateVirtualOrders({snapshots,orders,asOfMs,bookAttestation}){
  clock(asOfMs);
  if(!Array.isArray(snapshots)||snapshots.length>10000||!Array.isArray(orders)||orders.length>1000){
    throw new TypeError("bounded input arrays required");
  }
  const normalized=orders.map(validateOrder).sort((a,b)=>a.eligibleAtMs-b.eligibleAtMs||cmp(a.id,b.id));
  if(new Set(normalized.map(o=>o.id)).size!==normalized.length) throw new TypeError("duplicate virtual order ID");
  const attested=attest(bookAttestation);
  const prefixByMarket=attested?prepareSnapshots(snapshots,asOfMs):new Map();
  const used=new Map();
  const pending=normalized.map(o=>({o,book:o.eligibleAtMs<=asOfMs?
    (prefixByMarket.get(o.market)??[]).find(s=>s.observedAtMs>=o.eligibleAtMs):undefined}));
  // Allocate on receipt chronology, then by arrival time and reproducible ID,
  // not by any reported exchange order priority.
  pending.sort((a,b)=>(a.book?.receivedAtMs??Infinity)-(b.book?.receivedAtMs??Infinity)||
    (a.book?.sequence??Infinity)-(b.book?.sequence??Infinity)||a.o.eligibleAtMs-b.o.eligibleAtMs||cmp(a.o.id,b.o.id));
  const results=pending.map(({o,book})=>{
    const base={scope:SCOPE,orderId:o.id,market:o.market,selection:o.selection,side:o.side,
                eligibleAtMs:o.eligibleAtMs,requestedStakeMinor:o.requestedStakeMinor};
    const no=(status,reason,s=null)=>({...base,snapshotId:s?.id??null,
      snapshotObservedAtMs:s?.observedAtMs??null,snapshotReceivedAtMs:s?.receivedAtMs??null,status,reason,
      filledStakeMinor:0,unfilledStakeMinor:o.requestedStakeMinor,exposureMinor:0,fills:[]});
    if(!attested)return no("NOT_VERIFIABLE","UNATTESTED_SIZE_SIDE_OR_LIQUIDITY_IDENTITY");
    if(o.eligibleAtMs>asOfMs)return no("NOT_VERIFIABLE","EXECUTION_NOT_YET_VISIBLE");
    // A book published after arrival but captured before arrival cannot claim arrival-time depth.
    if(!book)return no("NOT_VERIFIABLE","NO_OBSERVED_ELIGIBLE_SNAPSHOT");
    if(book.status==="UNKNOWN")return no("NOT_VERIFIABLE","MARKET_STATE_UNKNOWN",book);
    if(book.status!=="OPEN")return no("NON_FILL",`MARKET_${book.status}`,book);
    if(book.levels===null)return no("NOT_VERIFIABLE","BOOK_DEPTH_MISSING",book);
    const relevant=book.levels.filter(l=>l.selection===o.selection&&l.takerSide===o.side);
    if(relevant.some(l=>l.identityConflict)) {
      return no("NOT_VERIFIABLE","LIQUIDITY_IDENTITY_CONFLICT",book);
    }
    const candidates=relevant.filter(l=>accepts(o,l.priceMilli))
      .sort((a,b)=>(o.side==="BACK"?b.priceMilli-a.priceMilli:a.priceMilli-b.priceMilli)||cmp(a.liquidityId,b.liquidityId));
    if(candidates.some(l=>l.conservativeSizeMinor===null))return no("NOT_VERIFIABLE","ELIGIBLE_SIZE_MISSING",book);
    if(!candidates.length)return no("NON_FILL",relevant.length?"PRICE_OUTSIDE_LIMIT_OR_SLIPPAGE":"NO_MATCHING_BOOK_LEVEL",book);
    let remaining=o.requestedStakeMinor, exposure=0;
    const fills=[];
    for(const l of candidates){
      const key=k(o.market,l.liquidityId);
      const consumed=used.get(key)??0;
      const available=Math.max(0,l.conservativeSizeMinor-consumed);
      const amount=Math.min(remaining,available,affordable(o.side,o.maxExposureMinor-exposure,l.priceMilli));
      if(amount<=0)continue;
      const reserve=o.side==="BACK"?amount:ceilLiability(amount,l.priceMilli);
      exposure+=reserve;remaining-=amount;used.set(key,consumed+amount);
      fills.push({liquidityId:l.liquidityId,priceMilli:l.priceMilli,stakeMinor:amount,exposureMinor:reserve});
      if(!remaining)break;
    }
    if(!fills.length)return no("NON_FILL",o.maxExposureMinor===0?"EXPOSURE_CAP":"CAPACITY_OR_EXPOSURE_EXHAUSTED",book);
    return {...base,status:remaining?"PARTIAL_VIRTUAL_FILL":"VIRTUAL_FILL",
      reason:remaining?"CAPACITY_OR_EXPOSURE_LIMIT":null,
      snapshotId:book.id,snapshotObservedAtMs:book.observedAtMs,snapshotReceivedAtMs:book.receivedAtMs,
      filledStakeMinor:o.requestedStakeMinor-remaining,unfilledStakeMinor:remaining,exposureMinor:exposure,fills};
  });
  return {scope:SCOPE,asOfMs,executionPolicy:"FIRST_RECEIVED_BOOK_OBSERVED_AT_OR_AFTER_ARRIVAL_NO_EXTERNAL_EXECUTION",
          capacityPolicy:"NONREPLENISHING_TRANCHE_CAPACITY",observedFills:false,results};
}

function safe(n){const v=Number(n);if(!Number.isSafeInteger(v))throw new RangeError("minor-unit result overflow");return v;}
function floorDiv(n,d){return n>=0n?n/d:-((-n+d-1n)/d);}

export function settleVirtualPositions(simulation,{outcomes,feeBps}){
  if(!plain(simulation)||simulation.scope!==SCOPE||simulation.observedFills!==false||
     !Array.isArray(simulation.results)||simulation.results.length>1000||
     !Array.isArray(outcomes)||outcomes.length>1000||!bounded(feeBps,0,10000)){
    throw new TypeError("bounded synthetic settlement required");
  }
  const states=new Map();
  for(const r of outcomes){
    fields(r,["market","state"],["winningSelection"]);
    const market=identifier(r.market);
    if(states.has(market)||!["SETTLED","VOID","UNKNOWN"].includes(r.state)||
       (r.state==="SETTLED")!==own(r,"winningSelection")) throw new TypeError("invalid synthetic outcome");
    if(r.state==="SETTLED")identifier(r.winningSelection);
    states.set(market,r);
  }
  const positions=new Map();
  for(const o of simulation.results){
    if(o.scope!==SCOPE||!Array.isArray(o.fills)||o.fills.length>256)throw new TypeError("unapproved virtual fills");
    if(!o.fills.length)continue;
    const market=identifier(o.market),selection=identifier(o.selection);
    if(!SIDE.has(o.side))throw new TypeError("invalid virtual fill side");
    if(!positions.has(market))positions.set(market,[]);
    for(const f of o.fills){stake(f.stakeMinor);price(f.priceMilli);
      positions.get(market).push({...f,side:o.side,selection});
    }
  }
  const markets=[];
  for(const [market,fills] of [...positions].sort(([a],[b])=>cmp(a,b))){
    const state=states.get(market);
    if(!state||state.state==="UNKNOWN"){
      markets.push({market,status:"NOT_VERIFIABLE",grossMinor:null,feeMinor:null,netMinor:null});
      continue;
    }
    if(state.state==="VOID"){markets.push({market,status:"VOID",grossMinor:0,feeMinor:0,netMinor:0});continue;}
    let grossMilliMinor=0n;
    for(const f of fills){
      const wins=f.selection===state.winningSelection;
      const back=wins?BigInt(f.stakeMinor)*BigInt(f.priceMilli-1000):-BigInt(f.stakeMinor)*1000n;
      grossMilliMinor+=f.side==="BACK"?back:-back;
    }
    // Compute fees only on strictly positive market net, not winning individual bets.
    const gross=floorDiv(grossMilliMinor,1000n);
    const fee=gross>0n?(gross*BigInt(feeBps)+9999n)/10000n:0n;
    markets.push({market,status:"SETTLED_VIRTUAL",grossMinor:safe(gross),feeMinor:safe(fee),netMinor:safe(gross-fee)});
  }
  return {scope:SCOPE,feePolicy:"POSITIVE_MARKET_NET_ROUND_MINOR_CONSERVATIVELY",markets};
}
