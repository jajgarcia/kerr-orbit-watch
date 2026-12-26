const fs=require('fs'),sharp=require('sharp'),assert=require('assert'),path=require('path');
const dir=path.join(__dirname,'res/drawable-nodpi');
const raw=f=>sharp(path.join(dir,f)).ensureAlpha().raw().toBuffer();
(async()=>{
 let count=0;
 for(const f of fs.readdirSync(dir).filter(f=>f.startsWith('clean_'))){
  const full=await raw(f.slice(6)), cropped=await raw(f);
  assert(full.subarray(0,cropped.length).equals(cropped));
  assert(full.subarray(cropped.length).some((v,k)=>k%4!==3 && v>100));
  count++;
 }
 assert(count===85); console.log('All 85 hidden-parameter layers preserve every pixel above the omitted readout.');
})().catch(e=>{console.error(e);process.exitCode=1});
