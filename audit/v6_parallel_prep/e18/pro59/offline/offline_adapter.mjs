/* Standalone archive transport. No outgoing network requests or live calls. */
const __archive = (() => {
  let load;
  const fail=()=>new Response(null,{status:404});
  const reply=body=>new Response(JSON.stringify(body),{headers:{"Content-Type":"application/json"}});
  const cmp=(a,b)=>a[0]-b[0]||a[1]-b[1];
  async function index() {
    const s=document.getElementById("snapshot").textContent;
    const c=Uint8Array.from(atob(s),x=>x.charCodeAt(0));
    const blob=new Blob([c]);
    const raw=await new Response(blob.stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    const view=new DataView(raw), stride=66;
    if(view.getUint32(0)!==0x4d505231)throw new Error("archive format");
    const start=12+view.getUint32(4,true),count=view.getUint32(8,true);
    const d=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,12,start-12)));
    if(count!==272119 || d.days.length!==744 || start+count*stride!==raw.byteLength)throw new Error("archive mismatch");
    const pos=i=>start+i*stride, tick=i=>view.getInt32(pos(i),true);
    const dayIndex=new Map(d.days.map((x,i)=>[x,i])),byDay=d.days.map(()=>[]),byScope=new Map();
    const scope=(j)=>[10,14,18].map(o=>view.getInt32(j+o,true)).join(",");
    for(let i=0;i<count;i++){
      const j=pos(i);byDay[view.getUint16(j+4,true)].push(i);
      if(view.getUint8(j+34)===1){
        const k=scope(j);
        if(!byScope.has(k))byScope.set(k,[]);
        byScope.get(k).push(i);
      }
    }
    const ids=d.days.slice().sort(), byClock=(i,j)=>tick(i)-tick(j)||i-j;
    byDay.forEach(a=>a.sort(byClock));byScope.forEach(a=>a.sort(byClock));
    const bool=v=>v<0?null:Boolean(v);
    function row(i){
      const o=pos(i), n=[10,14,18,22,26,30].map(k=>view.getInt32(o+k,true));
      const goal=(k,nullable=-128)=>view.getInt8(o+k)===nullable?null:view.getInt8(o+k);
      return [tick(i),view.getUint16(o+4,true),view.getUint16(o+6,true),view.getInt16(o+8,true),...n,view.getUint8(o+34),
              goal(35,-1),goal(36,-1),...([37,45,53].map(j=>view.getFloat64(o+j,true)||null)),goal(61),goal(62),
              ["HOME","DRAW","AWAY"][view.getInt8(o+63)]??null,bool(view.getInt8(o+64)),bool(view.getInt8(o+65))];
    }
    return {d,count,row,dayIndex,byDay,byScope,ids,byClock};
  }
  async function offline(path,options){
    if(options?.signal?.aborted)throw new DOMException("Aborted","AbortError");
    load??=index();
    const {d,count,row,dayIndex,byDay,byScope,ids,byClock}=await load;
    const u=new URL(String(path),"https://archive.invalid");
    if(u.origin!=="https://archive.invalid"||!u.pathname.startsWith("/api/"))return fail();
    const p=u.searchParams, asLabel=(n,k)=>d.dicts[k][n]??null;
    const fmt=(a)=>String(a).padStart(2,"0");
    function card(i){
      const r=row(i), off=r[3], local=d.days[r[1]]+"T"+fmt(Math.floor(r[2]/60))+":"+fmt(r[2]%60)+":00"+
        (off<0?"-":"+")+fmt(Math.floor(Math.abs(off)/60))+":"+fmt(Math.abs(off)%60);
      return {row_id:String(i),date:d.days[r[1]],kickoff_local:local,
        country:asLabel(r[4],0),league:asLabel(r[5],1),season:asLabel(r[6],2),home:asLabel(r[7],3),away:asLabel(r[8],4),
        archived_status:asLabel(r[9],5),archived_odds_scope:"PL10_ARCHIVED_1X2_NO_CURRENT_PRICE_NO_PIT",archived_score_scope:"PL10_ARCHIVED_FT_UNAUTHENTICATED",identity_state:r[10]?"PROVISIONAL_CERTAIN_SINGLETON_SOURCE":"PROVISIONAL_UNQUALIFIED_SOURCE",
        archived_score:r[11]===null?null:[r[11],r[12]],
        archived_odds_1x2:{home:r[13],draw:r[14],away:r[15]}};
    }
    if(u.pathname==="/api/meta")return reply({first_date:ids[0],last_date:ids.at(-1),timezone:"Europe/Rome",rows:count,days:ids.length,offline:true,facets:{season:d.dicts[2],status:d.dicts[5],seasons:d.dicts[2],statuses:d.dicts[5]}});
    if(u.pathname==="/api/calendar"){
      const month=p.get("month")||ids[0].slice(0,7);
      return reply({month,timezone:"Europe/Rome",days:ids.filter(x=>x.startsWith(month+"-")).map(date=>({date,total:byDay[dayIndex.get(date)].length}))});
    }
    if(u.pathname==="/api/matches"){
      const start=p.get("date_from")||p.get("date")||ids[0],end=p.get("date_to")||start;
      const page=Math.max(1,parseInt(p.get("page")||1)),limit=Math.min(200,Math.max(1,parseInt(p.get("limit")||100)));
      const lo=parseInt(p.get("hour_from")||0),hi=parseInt(p.get("hour_to")||23);
      const q=(p.get("q")||"").toLocaleLowerCase("it").trim().split(/\s+/).filter(Boolean).slice(0,16);
      const exact=["country","league","season","status"].map(k=>p.get(k));
      const shown=[],groups=new Map();
      for(const date of ids){
        if(date<start||date>end)continue;
        for(const i of byDay[dayIndex.get(date)]){
          const r=row(i), hour=Math.floor(r[2]/60);
          if(hour<lo||hour>hi)continue;
          const values=[asLabel(r[4],0),asLabel(r[5],1),asLabel(r[6],2),asLabel(r[9],5)];
          if(exact.some((x,k)=>x&&x!==values[k]))continue;
          if(q.length){
            const hay=[...values,asLabel(r[7],3),asLabel(r[8],4)].join(" ").toLocaleLowerCase("it");
            if(!q.every(x=>hay.includes(x)))continue;
          }
          const g=r[4]+","+r[5],old=groups.get(g);
          if(old)old.total++;
          else groups.set(g,{country:values[0],league:values[1],total:1});
          shown.push(i);
        }
      }
      return reply({date:start===end?start:null,date_from:start,date_to:end,page,limit,total:shown.length,
        groups:[...groups.values()],rows:shown.slice((page-1)*limit,page*limit).map(card)});
    }
    const m=/^\/api\/matches\/(\d{1,7})(?:\/(h2h|form))?$/.exec(u.pathname);
    if(!m||Number(m[1])>=count)return fail();
    const i=Number(m[1]),r=row(i);
    if(m[2]){
      const group=r[10]===1&&r.slice(4,9).every(x=>x>=0)?byScope.get(r.slice(4,7).join(","))||[]:[];
      const selected=new Map(),home=r[7],away=r[8];
      let h=0,a=0;
      for(let j=group.length-1;j>=0;j--){
        const id=group[j], t=row(id);
        if(t[0]>=r[0])continue;
        const hash=(t[7]===home&&t[8]===away)||(t[7]===away&&t[8]===home);
        if(m[2]==="h2h"){if(hash)selected.set(id,card(id));if(selected.size>=10)break}
        else {
          const hm=(t[7]===home||t[8]===home)&&h<5,aw=(t[7]===away||t[8]===away)&&a<5;
          if(hm||aw)selected.set(id,card(id));
          if(hm)h++;if(aw)a++;if(h>=5&&a>=5)break;
        }
      }
      return reply({row_id:m[1],status:selected.size?"SCOPED_ARCHIVE_LABEL_MATCH":"NO_SCOPED_ARCHIVE_HISTORY",
        canonical_identity:false,rows:[...selected.values()]});
    }
    const view=card(i), score=view.archived_score;
    return reply({...view,prediction_state:"NOT_RUN",quality:null,
      outcome:{state:score?"ARCHIVED_FT_UNAUTHENTICATED":"UNAVAILABLE_ARCHIVED",archived_score:score,
        descriptive:score?Object.fromEntries(["total_goals","home_goal_difference","observed_1x2","observed_btts","observed_over_2_5"].map((x,k)=>[x,r[16+k]])):null,
        provider_authenticated:false}});
  }
  return offline;
})();
const fetch=__archive;
