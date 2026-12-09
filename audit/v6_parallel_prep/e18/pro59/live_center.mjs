/** Provider-neutral observer. Does not fetch, publish, schedule, or infer scores. */
const MODES = new Set(["LIVE_OBSERVATION", "HISTORICAL_TEST"]);
const STATUS = new Set(["SCHEDULED","IN_PROGRESS","HALF_TIME","SUSPENDED","FINISHED","CANCELLED","POSTPONED"]);
const CONNECTION = new Set(["OFF","CONNECTING","ONLINE","DISCONNECTED","RECONNECTING"]);
const ACTIVE = new Set(["IN_PROGRESS","HALF_TIME"]);
const TERMINAL = new Set(["FINISHED","CANCELLED"]);
const EVENT_TYPES = new Set(["GOAL","CARD","CORNER","SUBSTITUTION","VAR","PERIOD","OTHER"]);
const ID = /^[A-Za-z0-9_][A-Za-z0-9_.-]{0,79}$/;
const MAX_FIXTURES=5000, MAX_EVENTS=1024, MAX_FRAMES=100000;
const own = (o,k) => Object.hasOwn(o,k);
const plain = o => o !== null && typeof o === "object" && (Object.getPrototypeOf(o) === Object.prototype || Object.getPrototypeOf(o) === null);
const boundedInt = (n,low,high) => Number.isSafeInteger(n) && low<=n && n<=high;
const time = n => boundedInt(n,0,253402300800000);
const cmp=(a,b)=>a<b?-1:a>b?1:0;

function closed(obj, required, optional=[]) {
  if (!plain(obj) || required.some(k=>!own(obj,k)) || Object.keys(obj).some(k=>!required.includes(k) && !optional.includes(k))) {
    throw new TypeError("invalid closed observation shape");
  }
}

function label(v) {
  if (typeof v !== "string" || !v.trim() || v.length>160 || /[\u0000-\u001f]/u.test(v)) {
    throw new TypeError("invalid provider label");
  }
  return v;
}

function identifier(v) {
  if (typeof v !== "string" || !ID.test(v)) throw new TypeError("invalid ID");
  return v;
}

function validScore(v) {
  if (v === null) return null;
  closed(v,["home","away"]);
  if (!boundedInt(v.home,0,99) || !boundedInt(v.away,0,99)) throw new TypeError("invalid explicit score");
  return {home:v.home,away:v.away};
}

function normalized(f) {
  closed(f,["source","seenAtMs","kind"],["fixtureId","revision","observedAtMs","payload"]);
  const source=identifier(f.source);
  if (!time(f.seenAtMs)) throw new TypeError("invalid receipt clock");
  const frame={source,seenAtMs:f.seenAtMs,kind:f.kind};
  if (f.kind==="CONNECTION") {
    closed(f,["source","seenAtMs","kind","payload"]);
    closed(f.payload,["status"]);
    if (!CONNECTION.has(f.payload.status)) throw new TypeError("invalid connection state");
    return {...frame,status:f.payload.status};
  }
  if (f.kind==="CENSUS") {
    closed(f,["source","seenAtMs","kind","payload"]);
    closed(f.payload,["activeCount","state"]);
    if (!boundedInt(f.payload.activeCount,0,MAX_FIXTURES) || f.payload.state!=="RECONCILED_COMPLETE") {
      throw new TypeError("only a reconciled complete inventory may assert active count");
    }
    return {...frame,activeCount:f.payload.activeCount};
  }
  if (f.kind==="HEARTBEAT") {
    closed(f,["source","seenAtMs","kind"]);
    return frame; // Receipts with no fixture content cannot extend any fixture freshness.
  }
  closed(f,["source","seenAtMs","kind","fixtureId","revision","observedAtMs","payload"]);
  if (!boundedInt(f.revision,1,1e9) || !time(f.observedAtMs) || f.observedAtMs>f.seenAtMs) {
    throw new TypeError("invalid revision or observation clock");
  }
  Object.assign(frame,{fixtureId:identifier(f.fixtureId),revision:f.revision,observedAtMs:f.observedAtMs});
  if (f.kind==="FIXTURE") {
    closed(f.payload,["status","country","competition","home","away","score"],
                     ["kickoffMs","correctsTerminal"]);
    const p=f.payload;
    if (!STATUS.has(p.status) || (p.kickoffMs!==undefined && p.kickoffMs!==null && !time(p.kickoffMs))
        || (p.correctsTerminal!==undefined && typeof p.correctsTerminal!=="boolean")) {
      throw new TypeError("invalid fixture snapshot");
    }
    const home=label(p.home),away=label(p.away);
    if (home===away) throw new TypeError("fixture sides must be distinct labels");
    frame.payload={status:p.status,country:label(p.country),competition:label(p.competition),
        home,away,score:validScore(p.score),kickoffMs:p.kickoffMs??null,correctsTerminal:p.correctsTerminal??false};
  } else if (f.kind==="EVENT") {
    closed(f.payload,["eventId","state"],["eventType","minute","side"]);
    const p=f.payload;
    if (p.state==="CANCELLED") {
      closed(p,["eventId","state"]);
      frame.payload={eventId:identifier(p.eventId),state:p.state};
    } else {
      closed(p,["eventId","state","eventType","minute","side"]);
      if (p.state!=="REPORTED" || !EVENT_TYPES.has(p.eventType) ||
         !(p.minute===null || boundedInt(p.minute,0,200)) || ![null,"HOME","AWAY"].includes(p.side)) {
        throw new TypeError("invalid incident");
      }
      frame.payload={eventId:identifier(p.eventId),state:p.state,eventType:p.eventType,minute:p.minute,side:p.side};
    }
  } else throw new TypeError("unknown observation channel");
  return frame;
}

export function createCenter({mode="LIVE_OBSERVATION",staleMs=120000}={}) {
  if (!MODES.has(mode) || !boundedInt(staleMs,1000,86400000)) throw new TypeError("invalid center config");
  return {mode,staleMs,seenAtMs:null,feeds:new Map(),fixtures:new Map()};
}

function record(prior, f) {
  const digest=JSON.stringify([f.observedAtMs,f.payload]);
  if (prior===undefined || f.revision>prior.revision) {
    return {revision:f.revision,observedAtMs:f.observedAtMs,seenAtMs:f.seenAtMs,payload:f.payload,digest,conflict:false};
  }
  if (f.revision<prior.revision || digest===prior.digest || prior.conflict) return prior;
  return {...prior,conflict:true}; // same revision disagrees: do not pick a provider value arbitrarily.
}

export function ingest(state,raw,asOfMs) {
  const f=normalized(raw);
  if (!time(asOfMs) || f.seenAtMs>asOfMs || (state.seenAtMs!==null && f.seenAtMs<state.seenAtMs)) {
    throw new RangeError("receipt is unseen or out of ingestion order");
  }
  const feeds=new Map(state.feeds);
  if (!feeds.has(f.source) && feeds.size>=64) throw new RangeError("source limit");
  const oldFeed=feeds.get(f.source)??{lastSeenAtMs:null, reportedConnection:null,census:null,
                                      inventoryAtMs:null,requiresInventoryAfterMs:null};
  // Connection notifications are never used as evidence receipts.
  const nextFeed=f.kind==="CONNECTION" ?
    {...oldFeed,reportedConnection:f.status,
       census:f.status==="ONLINE"&&oldFeed.reportedConnection==="ONLINE"?oldFeed.census:null,
       requiresInventoryAfterMs:f.status==="ONLINE"&&oldFeed.reportedConnection==="ONLINE"?
         oldFeed.requiresInventoryAfterMs:f.seenAtMs}
    : {...oldFeed,lastSeenAtMs:f.seenAtMs,
       inventoryAtMs:f.kind==="CENSUS"?f.seenAtMs:oldFeed.inventoryAtMs,
       census:f.kind==="CENSUS"?{activeCount:f.activeCount,seenAtMs:f.seenAtMs}
             :f.kind==="FIXTURE"?null:oldFeed.census};
  feeds.set(f.source,nextFeed);
  if (["HEARTBEAT","CONNECTION","CENSUS"].includes(f.kind)) return {...state,feeds,seenAtMs:f.seenAtMs};
  const key=f.source+":"+f.fixtureId;
  const old=state.fixtures.get(key);
  if (!old && state.fixtures.size>=MAX_FIXTURES) throw new RangeError("fixture limit");
  const fixture=old??{key,source:f.source,fixtureId:f.fixtureId,record:undefined,events:new Map()};
  let revised=fixture;
  if (f.kind==="FIXTURE") {
    let next=record(fixture.record,f);
    if (fixture.record && f.revision>fixture.record.revision) {
      // Higher revision can fix an FT/cancel status only with explicit provider correction.
      if (TERMINAL.has(fixture.record.payload.status) && fixture.record.payload.status!==f.payload.status
          && !f.payload.correctsTerminal) {
        next={...fixture.record,revision:f.revision,conflict:true};
      }
    }
    revised={...fixture,record:next};
  } else {
    const events=new Map(fixture.events);
    const id=f.payload.eventId;
    if (!events.has(id) && events.size>=MAX_EVENTS) throw new RangeError("incident limit");
    events.set(id,record(events.get(id),f));
    revised={...fixture,events};
  }
  const fixtures=new Map(state.fixtures);
  fixtures.set(key,revised);
  return {...state,feeds,fixtures,seenAtMs:f.seenAtMs};
}

function receiptHealth(last,now,staleMs) {
  if (last===undefined || last===null) return "NO_FEED";
  return now-last>staleMs ? "STALE" : "RECENT_RECEIPT";
}

function sourceView(source,feed,now,staleMs) {
  const reportedConnection=feed.reportedConnection;
  const health=receiptHealth(feed.lastSeenAtMs,now,staleMs);
  let connection=reportedConnection ?? (health==="NO_FEED"?"OFF":"ONLINE");
  if (connection==="ONLINE" && health==="STALE") connection="STALE";
  if (connection==="ONLINE" && (health==="NO_FEED" || (feed.requiresInventoryAfterMs!==null &&
        (feed.inventoryAtMs===null || feed.inventoryAtMs<feed.requiresInventoryAfterMs)))) connection="CONNECTING";
  const freshCount=connection==="ONLINE" && feed.census!==null &&
                   receiptHealth(feed.census.seenAtMs,now,staleMs)==="RECENT_RECEIPT";
  return {source,lastSeenAtMs:feed.lastSeenAtMs,reportedConnection,connection,health,
          inventoryAtMs:feed.inventoryAtMs,
          activeCount:freshCount?feed.census.activeCount:null,confirmedZero:freshCount&&feed.census.activeCount===0,
          activeCountState:freshCount?"OBSERVED":connection==="STALE"?"STALE":
                           connection==="ONLINE"?"MISSING":"UNAVAILABLE"};
}

function showFixture(f,feeds,now,staleMs) {
  const r=f.record;
  if (!r) return null; // An event alone does not invent a fixture, clock, score, or status.
  if (r.conflict) {
    // All contested labels/score/status are deliberately withheld until a higher revision resolves.
    return {key:f.key,source:f.source,fixtureId:f.fixtureId,country:null,competition:null,
            home:null,away:null,kickoffMs:null,score:null,status:"CONFLICT_UNCONFIRMED",
            observedAtMs:null,sourceLastSeenAtMs:feeds.get(f.source).lastSeenAtMs,
            scoreState:"UNAVAILABLE",suppressAssistant:true,isInProgress:false,events:[]};
  }
  const p=r.payload;
  const currentSource=sourceView(f.source,feeds.get(f.source),now,staleMs);
  const sourceFresh=currentSource.connection==="ONLINE"&&!currentSource.confirmedZero;
  const fixtureFresh=receiptHealth(r.observedAtMs,now,staleMs)==="RECENT_RECEIPT";
  const confirmed=sourceFresh&&fixtureFresh;
  const status=ACTIVE.has(p.status)&&!confirmed ?
    (["OFF","CONNECTING","DISCONNECTED","RECONNECTING"].includes(currentSource.connection) ?
     "FEED_UNAVAILABLE" : "STALE_UNCONFIRMED") : p.status;
  const scoreState=p.score===null?"MISSING":TERMINAL.has(p.status)||confirmed?"OBSERVED":"STALE";
  const events=[...f.events.values()].filter(e=>!e.conflict && e.payload.state==="REPORTED")
    .sort((a,b)=>a.observedAtMs-b.observedAtMs||cmp(a.payload.eventId,b.payload.eventId))
    .map(e=>({...e.payload,revision:e.revision,observedAtMs:e.observedAtMs}));
  return {key:f.key,source:f.source,fixtureId:f.fixtureId,country:p.country,competition:p.competition,
          home:p.home,away:p.away,kickoffMs:p.kickoffMs,score:p.score ? {...p.score}:null,
          status,scoreState,reportedStatus:p.status,observedAtMs:r.observedAtMs,
          sourceLastSeenAtMs:currentSource.lastSeenAtMs,
          suppressAssistant:true,isInProgress:confirmed&&ACTIVE.has(p.status),events};
}

export function viewCenter(state,{asOfMs,source=null,country=null,competition=null, groupBy="country-league",statuses=null}={}) {
  if (!time(asOfMs) || (state.seenAtMs!==null && asOfMs<state.seenAtMs)) throw new RangeError("use replay to query older visibility");
  if (source!==null) identifier(source);
  if (country!==null) label(country);
  if (competition!==null) label(competition);
  if (!["country-league","country","flat"].includes(groupBy)
      || (statuses!==null && (!Array.isArray(statuses) || statuses.some(v=>!STATUS.has(v)&&!["STALE_UNCONFIRMED","CONFLICT_UNCONFIRMED","FEED_UNAVAILABLE"].includes(v))))) {
    throw new TypeError("unsupported filter");
  }
  const feeds=[...state.feeds].filter(([k])=>source===null||source===k)
      .sort(([a],[b])=>cmp(a,b)).map(([key,feed])=>sourceView(key,feed,asOfMs,state.staleMs));
  const rows=[...state.fixtures.values()].map(f=>showFixture(f,state.feeds,asOfMs,state.staleMs))
    .filter(f=>f && (source===null||source===f.source) && (country===null||country===f.country)
               && (competition===null||competition===f.competition) && (statuses===null||statuses.includes(f.status)))
    .sort((a,b)=>(b.isInProgress-a.isInProgress) || (a.kickoffMs??Infinity)-(b.kickoffMs??Infinity)||cmp(a.key,b.key));
  const grouped=new Map();
  for (const row of rows) {
    const dims=groupBy==="flat"?[]:groupBy==="country"?[row.country]:[row.country,row.competition];
    const key=JSON.stringify(dims);
    if (!grouped.has(key)) grouped.set(key,{country:dims[0]??null,competition:dims[1]??null,rows:[]});
    grouped.get(key).rows.push(row);
  }
  return {mode:state.mode,asOfMs,providerAuthenticated:false,operationalLive:false,
          suppressAssistant:true,
          assistantStatus:feeds.some(f=>f.connection==="ONLINE")?"NOT_COMPUTABLE":
                          feeds.some(f=>f.connection==="STALE")?"STALE":"UNAVAILABLE",
          feedHealth:feeds.length===0?"NO_FEED":feeds.some(f=>f.health==="RECENT_RECEIPT")?"RECENT_RECEIPT":"STALE",
          feeds,rows,groups:[...grouped].sort(([a],[b])=>cmp(a,b)).map(([,g])=>g)};
}

export function replayCenter(frames,{asOfMs,staleMs=120000}={}) {
  if (!time(asOfMs) || !Array.isArray(frames) || frames.length>MAX_FRAMES) throw new TypeError("bounded historical prefix required");
  // Visibility follows receipt clock. Stable supplied order only resolves equal receipt time; ID revisions are still validated.
  const seen=frames.map((f,i)=>{
    if (!plain(f) || !time(f.seenAtMs)) throw new TypeError("invalid historical receipt clock");
    return [f,i];
  }).filter(([f])=>f.seenAtMs<=asOfMs).sort(([a,i],[b,j])=>a.seenAtMs-b.seenAtMs||i-j);
  let state=createCenter({mode:"HISTORICAL_TEST",staleMs});
  for (const [f] of seen) state=ingest(state,f,asOfMs);
  return state;
}
