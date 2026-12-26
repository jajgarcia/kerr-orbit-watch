/* Build the two-dimensional Watch Face Format dial assets from the model table.
   Requires Node, Playwright and Chromium. Run from the project directory. */
const fs = require('node:fs');
const path = require('node:path');
const {chromium}=require('playwright');
const base=path.resolve(__dirname,'..');
const out=path.join(base,'res/drawable-nodpi');
const model=fs.readFileSync(path.join(__dirname,'spectrum.csv'),'utf8').trim().split('\n').slice(1).map(line=>line.split(',').map(Number));
const ttf=fs.readFileSync(path.join(base,'res/font/spacebold.ttf')).toString('base64');
const font='@font-face{font-family:Orbit;src:url(data:font/ttf;base64,'+ttf+') format("truetype");}';
const svg=body=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 438 438" width="438" height="438" font-family="Orbit,sans-serif" text-anchor="middle">${body}</svg>`;
const X=e=>62+Math.log10(e)*159;
const Y=p=>260-(p-0.4)*167;
const dots=(l,r)=>model.filter(m=>m[0]>l&&m[0]<r).reduce((m,v)=>m[2]>v[2]?m:v);
const iron=dots(5,7),hump=dots(15,40);
function curve(x,y){
 return model.map(([e,_,v],i)=>(i?'L':'M')+x(e).toFixed(3)+' '+y(v).toFixed(3)).join(' ');
}
function marks(labelY=382){
 let markup=`<defs><radialGradient id="fade"><stop offset="90%" stop-opacity="0"/><stop offset="100%" stop-opacity=".86"/></radialGradient></defs>
 <circle cx="219" cy="219" r="219" fill="url(#fade)"/>`;
 for(let i=0;i<60;i++){
   const hour=i%5===0, quarter=i%15===0, g=quarter?16:hour?11:5;
   markup+=`<path d="M219 7v${g}" stroke="${quarter?'#ffd088':hour?'#d4be9e':'#71695e'}" stroke-width="${quarter?3.6:hour?2.8:1.45}" transform="rotate(${i*6} 219 219)" />`;
 }
 const logo=curve(e=>147+Math.log10(e)*18,p=>labelY-(p-.4)*24);
 markup+=`<path d="${logo}" fill="none" stroke="#f8b65d" stroke-width="2.35" stroke-linecap="round" stroke-linejoin="round"/><text x="242" y="${labelY}" font-size="20" letter-spacing="3.4" fill="#f5b966">RELXILL</text>`;
 return markup;
}
function spectrum(withMarks=true){
 const d=curve(X,Y);
 let m=`<rect width="438" height="438" fill="black"/>
 <g transform="translate(0 12)">
 <defs>
  <linearGradient id="under" x1="0%" y1="0%" x2="0%" y2="100%">
   <stop stop-color="#ffa530" stop-opacity=".36"/><stop offset=".55" stop-color="#b9610c" stop-opacity=".17"/><stop offset="1" stop-color="#b0490a" stop-opacity=".015"/>
  </linearGradient>
  <linearGradient id="flux"><stop stop-color="#ff912c"/><stop offset=".365" stop-color="#ffca77"/><stop offset=".414" stop-color="#fff7d8"/><stop offset=".52" stop-color="#ffac42"/><stop offset=".70" stop-color="#ffdf92"/><stop offset="1" stop-color="#fa8322"/></linearGradient>
  <filter id="glow" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
 </defs>`;
 for(let e of [1,3,10,30,100]){
    m+=`<path d="M${X(e)} 155 V260" stroke="#383129" stroke-width="1" stroke-dasharray="2 5"/>
    <path d="M${X(e)} 260 v6" stroke="#ac9c85" stroke-width="1.5"/>
    <text x="${X(e)}" y="286" font-size="18" fill="#ede7dc">${e}</text>`;
 }
 for(let i of [1,10]){
    for(let j=2;j<10;j++)if(j!=3)m+=`<path d="M${X(i*j)} 260 v3.5" stroke="#716452"/>`;
 }
 for(let p of [.5,.75,1]){
    m+=`<path d="M62 ${Y(p)} H380" stroke="#40372e" stroke-width="1" stroke-dasharray="3 5"/>`;
 }
 m+=`<path stroke="#9a896c" stroke-width="1.3" fill="none" d="M62 153 V260 H380"/>
   <path d="${d} L380 260 H62 Z" fill="url(#under)"/>
   <g stroke-linecap="round" stroke-linejoin="round" fill="none">
   <path d="${d}" stroke="#ffa83d" stroke-width="5" opacity=".54" filter="url(#glow)"/>
   <path d="${d}" stroke="url(#flux)" stroke-width="3.15"/></g>
   `;
 for(let [datum,desc] of [[iron,'Fe K'],[hump,'Compton']]){
     const x=X(datum[0]), y=Y(datum[2]);
     m+=`<text x="${x}" y="${y-22}" font-size="18" fill="#ffce86">${desc}</text><path d="M${x} ${y-16}v9" stroke="#b78a56" stroke-width="1.35"/><circle cx="${x}" cy="${y}" fill="#fff1ca" stroke="#fbad46" stroke-width="1.25" r="3.35"/>`;
 }
 m+=`<text x="220" y="309" font-size="17" fill="#b6a993">Energy (keV)</text>`;
 return svg(m+'</g>'+(withMarks?marks(360):''));
}
function ambient(){
 return svg(`<g fill="none" stroke-linecap="round" transform="rotate(-6 219 220)">
 <circle cx="219" cy="217" r="66" stroke="#714825" stroke-width="1.5"/>
 <path d="M57 238 C126 238 140 215 153 190 C170 127 269 126 286 193 C301 226 325 238 381 238" stroke="#946339" stroke-width="2.2"/>
 <path d="M52 238 Q218 248 386 238" stroke="#c8833a" stroke-width="2.3"/>
 <path d="M113 241 C179 242 150 288 219 288 C289 287 249 241 329 241" stroke="#644629" stroke-width="1.4"/></g>`);
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--no-sandbox']});
 try{
   const p=await browser.newPage({viewport:{width:438,height:438},deviceScaleFactor:2});
   const layers={indices:svg(marks()),spectrum:spectrum(),ambient:ambient()};
   if(process.env.BACKGROUND_OUT) layers.background=spectrum(false);
   for(let [name,layer] of Object.entries(layers)){
     await p.setContent(`<!doctype html><style>${font}body{margin:0;background:transparent}svg{display:block}</style>${layer}`);
     await p.evaluate(()=>document.fonts.ready);
     await p.screenshot({path:name==='background'?process.env.BACKGROUND_OUT:path.join(out,name+'.png'),omitBackground:true,scale:'css'});
   }
 }finally{await browser.close()}
})();
