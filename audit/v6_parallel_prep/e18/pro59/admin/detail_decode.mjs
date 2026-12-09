const PIN="220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea";
export function openDetail(uncompressed, expectedGroup) {
  const x = uncompressed instanceof Uint8Array ? uncompressed : new Uint8Array(uncompressed);
  if (x.byteLength < 12) throw new Error("Missing detail header");
  const v=new DataView(x.buffer,x.byteOffset,x.byteLength), length=v.getUint32(4,true), rows=v.getUint32(8,true);
  if(v.getUint32(0)!==0x4d504431 || !length || length>20000 || rows!==272119 || 12+length>x.byteLength)throw new Error("Invalid detail shape");
  const h=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(x.subarray(12,12+length)));
  if(h.source_sha256!==PIN || h.source_rows!==rows || h.schema!=="MATCHPILOT_PL10_DETAIL_V1" ||
     h.ordinal!=="PHYSICAL_ZERO_BASED_MATCHES_PREPARED" || h.layout!=="COLUMN_MAJOR_LITTLE_ENDIAN" ||
     h.group!==expectedGroup || !["recorded","quotes","averages"].includes(h.group) ||
     !Array.isArray(h.fields) || h.fields.length<1 || h.fields.length>60)throw new Error("Detail provenance mismatch");
  const count=h.group==="recorded", width=count?2:8, start=12+length;
  if(h.kind!==(count?"i16":"f64") || start+width*h.fields.length*rows!==x.byteLength)throw new Error("Detail byte length mismatch");
  const keys=new Set();
  for(const f of h.fields) {
    if(typeof f.key!=="string" || !/^[a-z0-9._]+$/.test(f.key) || keys.has(f.key) ||
      typeof f.label!=="string" || f.label.length>200)throw new Error("Invalid detail field");
    keys.add(f.key);
  }
  return {fields:h.fields,scope:h.scope,rows,get(row){
    if(!Number.isSafeInteger(row)||row<0||row>=rows)throw new RangeError("Invalid archive ordinal");
    return Object.fromEntries(h.fields.map((f,c)=>{
      const off=start+width*(c*rows+row);
      const n=count?v.getInt16(off,true):v.getFloat64(off,true);
      return [f.key,Number.isFinite(n) && (h.group==="quotes"?n>1:n>=0)?n:null];
    }));
  }};
}
