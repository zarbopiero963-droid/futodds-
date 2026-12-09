import assert from "node:assert/strict";
import {createHash,webcrypto} from "node:crypto";
import {readFileSync} from "node:fs";
import {gunzipSync} from "node:zlib";
import {checkIndex,openBlock,createDetailLoader} from "./detail_block_decode.mjs";
import {openDetail} from "./detail_decode.mjs";
Object.defineProperty(globalThis,"location",{value:new URL("https://archive.invalid/")});
if(!globalThis.crypto)Object.defineProperty(globalThis,"crypto",{value:webcrypto});
const indexBytes=readFileSync(new URL("./blocks/index.json",import.meta.url));
const sha=x=>createHash("sha256").update(x).digest("hex");
const pin=sha(indexBytes);
assert.equal(pin,"5f5f31c8cb7623a670ff5cc6fc25331dbc40098cd290f9b3097d1b912b885c87");
const index=checkIndex(JSON.parse(indexBytes));
const labels=["recorded","quotes","averages"], examples=[0,4095,4096,110000,272118];
const expect=new Map(examples.map(x=>[x,{}]));
for(const name of labels){
 const v=openDetail(gunzipSync(readFileSync(process.argv[2]+"/"+name+".bin.gz")),name);
 for(const row of examples)expect.get(row)[name]=v.get(row);
}
let n=0;
for(const meta of index.blocks){
 const bytes=readFileSync(new URL("./blocks/"+meta.file,import.meta.url));
 assert.equal(sha(bytes),meta.sha256);
 const v=openBlock(gunzipSync(bytes),meta);
 assert.throws(()=>v.get(meta.start-1));
 assert.throws(()=>v.get(meta.start+meta.rows));
 assert.throws(()=>openBlock(gunzipSync(bytes),{...meta,start:meta.start+1}));
 for(const row of examples.filter(x=>x>=meta.start&&x<meta.start+meta.rows)){
   const actual=v.get(row);
   for(const g of labels) {
     const f=Object.fromEntries(actual[g].fields.map(x=>[x.key,x.value]));
     assert.deepEqual(f,expect.get(row)[g]);
     n+=Object.keys(f).length;
   }
 }
}
const seen=[];
const read=(url)=>{
 const name=new URL(url).pathname.split("/").pop();
 seen.push(name);
 return new Response(readFileSync(new URL("./blocks/"+name,import.meta.url)));
};
const load=createDetailLoader("/details/",pin,read);
assert.equal((await load(0)).recorded.fields.length,10);
await load(4095);
await load(4096);
await load(0);
assert.deepEqual(seen,["index.json","detail-0000.bin.gz","detail-0001.bin.gz","detail-0000.bin.gz"]);
const tamper=createDetailLoader("/details/",pin,url=>{
 const name=new URL(url).pathname.split("/").pop(), bytes=readFileSync(new URL("./blocks/"+name,import.meta.url));
 if(name.endsWith(".gz"))bytes[bytes.length>>1]^=1;
 return new Response(bytes);
});
await assert.rejects(tamper(0),/integrity/);
assert.throws(()=>createDetailLoader("https://other.invalid/details/",pin,read),/asset base/);
console.log(JSON.stringify({blocksIntegrity:index.blocks.length,exact_scalar_null_comparisons:n,selectedFileReads:seen.length-1,oneBlockCacheAndTamper:"PASS"}));
