const fs=require('fs'), path=require('path');
const {chromium}=require('playwright');
const dest='res/drawable-nodpi/';
const read=f=>fs.readFileSync(f).toString('base64');
const pic=n=>'data:image/png;base64,'+read(dest+n+'.png');
const css=`
@font-face{font-family:Orbit;src:url('data:font/ttf;base64,${read('res/font/spacebold.ttf')}') format("truetype");font-weight:700}
*{box-sizing:border-box}body{margin:0;background:#101011;color:#fff6e7;font-family:Orbit,Arial,sans-serif}button{font:inherit;color:inherit;-webkit-tap-highlight-color:transparent}
.dial{font-weight:700;display:block;position:relative;background-color:#000;aspect-ratio:1;width:100%;padding:0;border:none;border-radius:50%;overflow:hidden;container-type:inline-size;touch-action:manipulation;cursor:pointer;user-select:none}
.dial>*{pointer-events:none;display:block;position:absolute;left:0;top:0;width:100%;height:100%}
.dial .time,.dial .date{letter-spacing:0;font-variant-numeric:normal;display:flex;justify-content:center;align-items:center;white-space:pre}
.dial .time{font-size:16.895cqw;line-height:1;top:5.708%;height:24.658%;color:#fff6e7}
.dial .date{font-size:5.70776cqw;line-height:1;top:72.146%;height:10.502%;color:#f1e6d6}
.dot{transform:rotate(54deg)}
.dial .spectrum,.sci .horizon,.dial .ambient,.sleep .indices,.sleep .spectrum,.sleep .horizon,.sleep .dot{display:none}
.dial.sci:not(.sleep) .spectrum,.dial.sleep .ambient{display:block}
.sleep .time,.sleep .date{opacity:.58}
.bezel{border-radius:50%;width:470px;aspect-ratio:1;padding:16px;background:linear-gradient(140deg,#3a3a3c,#19191a 39%,#080808 65%,#333336);position:relative;isolation:isolate;box-shadow:0 0 0 2px #050505,0 0 0 3px #494848,0 18px 34px #000b}
.bezel:before,.bezel:after{content:'';position:absolute;border-radius:50%;z-index:-1}
.bezel:before{inset:2px;background:repeating-conic-gradient(#09090999 0deg .45deg,transparent .7deg 1.55deg),conic-gradient(#595854,#aeaca4,#212122,#787976,#151515,#131313,#7b7a74,#383836,#d0ccc0,#595854)}
.bezel:after{inset:7px;border:2px solid #0d0d0c;background:linear-gradient(140deg,#444441,#0f0f0f 68%,#232422);box-shadow:0 0 0 1px #61615e,inset 0 0 0 1px #92918b}
.dial:focus-visible{outline:2px solid #ffb142;outline-offset:5px}
`;
const dot='<svg viewBox="0 0 438 438" class="dot"><circle cx="219" cy="11" r="7" fill="#160b04"/><circle cx="219" cy="11" r="5.5" fill="#ffa638"/><circle cx="219" cy="11" r="3" fill="#fff0bc"/></svg>';
const pair=(tag,mode='disk',time='10:08')=>'<div class="bezel"><div class="dial">'+
'<img src="'+pic('disk_'+tag)+'"><span class="date">FRI  25 DEC</span>'+
'<img src="'+pic(mode==='disk'?'indices':mode+'_'+tag)+'"><span class="time">'+time+'</span>'+dot+'</div></div>';
const tags=['a0','a998'].flatMap(a=>[30,60,75].map(i=>a+'_i'+i));
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--no-sandbox']});
 try{
 const p=await b.newPage({viewport:{width:1512,height:1200},deviceScaleFactor:1});
 const style=css+'body{background:radial-gradient(ellipse at 50% 0%,#302921 0%,#171618 48%,#0b0b0d 96%);color:#fff6e7}header{display:flex;align-items:baseline;padding:28px 33px 0;font-size:41px;letter-spacing:-1.4px}header div{margin-left:auto;font-size:24px;color:#efba77;letter-spacing:1.8px}main{display:grid;grid-template-columns:repeat(3,470px);gap:24px 24px;justify-content:center;padding-top:24px}article{text-align:center}h2{font-weight:700;font-size:26px;color:#f9dec0;margin:0 auto 12px}h2 span{color:#e6ad63;font-size:24px;letter-spacing:.25px}.dot{transform:rotate(294deg)}';
 const render=async (extra,markup)=>{
   await p.setContent('<!doctype html><meta charset="utf-8"><style>'+style+extra+'</style>'+markup);
   await p.evaluate(async()=>{await Promise.all(Array.from(document.images,i=>i.decode()));await document.fonts.ready});
 };
 for(const [mode,label] of [['disk','KERR DISKS'],['chart','RELXILL  /  1–100 keV']]){
   await render('', '<header>Kerr Orbit 2.0<div>'+label+'</div></header><main>'+tags.map(t=>'<article><h2>'+t.split('_i')[1]+'° <span>· a<sub>∗</sub> = '+(t.startsWith('a998')?'0.998':'0')+'</span></h2>'+pair(t,mode)+'</article>').join('')+'</main>');
   await p.screenshot({path:'build/'+mode+'.png'});
 }
 await p.setViewportSize({width:1060,height:552});
 await render('body{display:flex;align-items:center;justify-content:space-evenly;height:100vh}',pair('a998_i75')+pair('a998_i75','chart'));
 await p.screenshot({path:'build/KerrOrbit-2.0.png'});
 await p.addStyleTag({content:'.bezel:before,.bezel:after{display:none}.bezel,body{box-shadow:none;background:#000}.dial{border-radius:0}.dot{transform:rotate(54deg)}'});
 await p.locator('.dial').first().screenshot({path:dest+'preview.png'});
 }finally{await b.close()}
})();
