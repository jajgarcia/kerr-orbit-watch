// Build exact numeric watch-editor option icons and strip readout rows for the hidden state.
const sharp=require('sharp'),fs=require('node:fs'),path=require('node:path');
const dir=path.join(__dirname,'res/drawable-nodpi'),out=id=>path.join(dir,id+'.png');
const ring='<circle cx="96" cy="96" r="94" fill="#100f10" stroke="#4d4134" stroke-width="3"/>';
const clock='<circle cx="96" cy="65" r="33"/><path d="M96 44V65L112 74"/>';
const battery='<rect x="55" y="43" width="76" height="42" rx="7"/><path d="M139 58v12"/><path d="M66 54h42v20H66z" stroke="none" fill="#ffbd65"/>';
const label=(s,size)=>'<text x="96" y="145" font-family="DejaVu Sans" font-weight="bold" font-size="'+size+'" fill="#fff2dd" text-anchor="middle">'+s+'</text>';
async function icon(id,s,shape,size=41) {
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192">'+ring+'<g fill="none" stroke="#ffbd65" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">'+shape+'</g>'+label(s,size)+'</svg>';
 await sharp(Buffer.from(svg)).png().toFile(out('pick_'+id));
}
(async()=>{
 await icon('by_time','Auto',clock,36);
 await icon('by_charge','Auto',battery,36);
 for(const i of [30,60,75]){
 const h=Math.round(34*Math.cos(i*Math.PI/180));
 await icon('inc'+i,i+'°','<ellipse cx="96" cy="66" rx="52" ry="'+h+'"/><circle cx="96" cy="66" r="14" fill="#090809" stroke-width="4"/>');
 }
 const orbit='<path d="M126 76A32 32 0 1 1 126 52"/><path d="M111 50l17 5 1-17"/>';
 await icon('spin0','0','<circle cx="96" cy="65" r="31"/><circle cx="96" cy="65" r="5" fill="#ffbd65"/>');
 await icon('spin998','0.998',orbit,37);
 for(const f of fs.readdirSync(dir).filter(f=>/^(rel_|x_i|cycle_|curve_|local_i).*\.png$/.test(f))){
  await sharp(path.join(dir,f)).extract({top:0,left:0,width:438,height:269}).png().toFile(path.join(dir,'clean_'+f));
 }
 for(const id of ['clear','mask'])if(fs.existsSync(out(id)))fs.unlinkSync(out(id));
})().catch(e=>{console.error(e);process.exitCode=1});
