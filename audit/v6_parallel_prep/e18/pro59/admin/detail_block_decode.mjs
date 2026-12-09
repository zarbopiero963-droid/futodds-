const PIN="220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea";
const ROWS=272119, STEP=4096, MAX_Z=1024**2, MAX_BYTES=3*1024**2, ORDER=["recorded","quotes","averages"];
const dec=new TextDecoder("utf-8",{fatal:true});
export function checkIndex(h) {
  if(h.schema!=="MATCHPILOT_PL10_BLOCK_INDEX_V1"||h.source_sha256!==PIN||h.source_rows!==ROWS||
     h.max_block_rows!==STEP||!Array.isArray(h.blocks)||h.blocks.length!==Math.ceil(ROWS/STEP))throw Error("Invalid detail index");
  let sum=0;
  h.blocks.forEach((b,i)=>{
    const start=i*STEP, rows=Math.min(ROWS-start,STEP);
    if(b.start!==start||b.rows!==rows||b.file!=="detail-"+String(i).padStart(4,"0")+".bin.gz"||
       !/^[a-f0-9]{64}$/.test(b.sha256)||!Number.isSafeInteger(b.gzip_bytes)||b.gzip_bytes<20||b.gzip_bytes>MAX_Z||
       !Number.isSafeInteger(b.expanded_bytes)||b.expanded_bytes<12||b.expanded_bytes>MAX_BYTES)throw Error("Invalid detail block descriptor");
    sum+=b.gzip_bytes;
  });
  if(sum>25_000_000)throw Error("Detail index exceeds asset budget");
  return h;
}
export function openBlock(uncompressed,b) {
  const x = uncompressed instanceof Uint8Array ? uncompressed : new Uint8Array(uncompressed);
  if(x.byteLength!==b.expanded_bytes||x.byteLength<12||x.byteLength>MAX_BYTES)throw Error("Invalid detail byte length");
  const v=new DataView(x.buffer,x.byteOffset,x.byteLength), length=v.getUint32(4,true), rows=v.getUint32(8,true);
  if(v.getUint32(0)!==0x4d504232||!length||length>20000||rows!==b.rows||12+length>x.byteLength)throw Error("Invalid detail binary header");
  const h=JSON.parse(dec.decode(x.subarray(12,12+length)));
  if(h.schema!=="MATCHPILOT_PL10_BLOCK_V2"||h.source_sha256!==PIN||h.source_rows!==ROWS||
     h.source_kind!=="PREMATCH_CSV_DERIVED_PL10"||h.ordinal!=="PHYSICAL_ZERO_BASED_MATCHES_PREPARED"||
     h.layout!=="COLUMN_MAJOR_LITTLE_ENDIAN"||h.start!==b.start||h.block_rows!==b.rows||
     JSON.stringify(h.order)!==JSON.stringify(ORDER))throw Error("Invalid detail anchor");
  let end=12+length;
  const catalog=Object.create(null);
  for(const name of ORDER){
    const g=h.groups[name], int=name==="recorded";
    if(g.kind!==(int?"i16":"DICT_U16_F64_BITS_SHUFFLED")||!Array.isArray(g.fields)||g.fields.length<1||g.fields.length>60||
       typeof g.scope!=="string")throw Error("Invalid group");
    const keys=new Set(), columns=[];
    for(const f of g.fields){
      if(typeof f.key!=="string"||!/^[a-z0-9._]+$/.test(f.key)||keys.has(f.key)||typeof f.label!=="string"||
         f.label.length>200)throw Error("Invalid detail field");
      keys.add(f.key);
      if(int) {
        columns.push({start:end});end+=rows*2;
      } else {
        if(end+2>x.byteLength)throw Error("Truncated detail dictionary");
        const len=v.getUint16(end,true),table=end+2,idx=table+len*8;
        if(len>rows || idx+rows*2>x.byteLength)throw Error("Malformed detail dictionary");
        for(let i=0;i<rows;i++){
          if((x[idx+i]|x[idx+rows+i]<<8)>len)throw Error("Out-of-range detail dictionary index");
        }
        columns.push({len,table,idx});end=idx+rows*2;
      }
    }
    catalog[name]={fields:g.fields,scope:g.scope,columns,int};
  }
  if(end!==x.byteLength)throw Error("Unexpected detail padding");
  return {start:b.start,rows,get(row){
    if(!Number.isSafeInteger(row)||row<b.start||row>=b.start+rows)throw new RangeError("Invalid archive ordinal");
    const bits=new Uint8Array(8),float=new DataView(bits.buffer);
    return Object.fromEntries(ORDER.map(name=>{
      const c=catalog[name], pos=row-b.start;
      const fields=c.fields.map((f,i)=>{
        const col=c.columns[i];
        let n;
        if(c.int) n=v.getInt16(col.start+2*pos,true);
        else {
          const code=x[col.idx+pos]|x[col.idx+rows+pos]<<8;
          if(!code) n=NaN;
          else {
            for(let byte=0;byte<8;byte++) bits[byte]=x[col.table+byte*col.len+code-1];
            n=float.getFloat64(0,true);
          }
        }
        return {...f,value:Number.isFinite(n)&&(name==="quotes"?n>1:n>=0)?n:null};
      });
      return [name,{scope:c.scope,fields}];
    }));
  }};
}
async function digest(bytes) {
  const d=await crypto.subtle.digest("SHA-256",bytes);
  return [...new Uint8Array(d)].map(n=>n.toString(16).padStart(2,"0")).join("");
}
async function readBounded(stream,size,exact=true){
  const reader=stream.getReader(), out=new Uint8Array(size);
  let length=0;
  try {
    for(;;){
      const {done,value}=await reader.read();
      if(done)break;
      if(length+value.length>size)throw Error("Oversized detail asset");
      out.set(value,length); length+=value.length;
    }
  } catch(e) { await reader.cancel(); throw e; }
  finally { reader.releaseLock(); }
  if(exact&&length!==size)throw Error("Truncated detail asset");
  return out.subarray(0,length);
}
export function createDetailLoader(basePath, indexSha256, get=globalThis.fetch.bind(globalThis)) {
  if(!/^[a-f0-9]{64}$/.test(indexSha256))throw Error("Missing detail index pin");
  const at=new URL(basePath,globalThis.location.href);
  if(at.origin!==globalThis.location.origin || !at.pathname.endsWith("/") || at.search || at.hash)throw Error("Invalid detail asset base");
  let indexPending=null, cached=null, blockPending=null;
  const read=async file=>{
    const response=await get(new URL(file,at),{cache:"force-cache"});
    if(!response.ok||!response.body)throw Error("Missing detail asset");
    return response.body;
  };
  return async row=>{
    if(!Number.isSafeInteger(row)||row<0||row>=ROWS)throw new RangeError("Invalid archive ordinal");
    indexPending??=(async()=>{
      const bytes=await readBounded(await read("index.json"),32768,false);
      if(await digest(bytes)!==indexSha256)throw Error("Detail index integrity check");
      return checkIndex(JSON.parse(dec.decode(bytes)));
    })().catch(e=>{indexPending=null;throw e;});
    const index=await indexPending, which=Math.floor(row/STEP), b=index.blocks[which];
    if(cached?.which===which)return cached.block.get(row);
    // Single in-flight decoded block; discard any previous block before loading.
    if(blockPending && blockPending.which!==which){try{await blockPending.promise;}catch{}}
    if(cached?.which===which)return cached.block.get(row);
    if(!blockPending || blockPending.which!==which){
      cached=null;
      const pending={which};
      pending.promise=(async()=>{
        const compressed=await readBounded(await read(b.file),b.gzip_bytes);
        if(await digest(compressed)!==b.sha256)throw Error("Detail block integrity check");
        const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream("gzip"));
        const block=openBlock(await readBounded(stream,b.expanded_bytes),b);
        cached={which,block};return block;
      })().finally(()=>{if(blockPending===pending)blockPending=null;});
      blockPending=pending;
    }
    const block=await blockPending.promise;
    return block.get(row);
  };
}
