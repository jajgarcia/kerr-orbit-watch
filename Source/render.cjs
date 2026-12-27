// Render the watch spectra and disk parameters with the bundled Space Grotesk font.
const path=require('node:path'),fs=require('node:fs'),{chromium}=require('playwright');
const img=path.join(__dirname,'res/drawable-nodpi'),data=path.join(__dirname,'../Science/data'),
      review=path.join(__dirname,'../Tests');
const read=p=>fs.readFileSync(p).toString('base64');
const charts={};
for(const i of [20,35,55,72,87]){
 for(const a of [0,250,500,750,998,null]){
  const key=(a===null?'x':'a'+a)+'_i'+i;
  const table=fs.readFileSync(path.join(data,key+'.csv'),'utf8').trim().split('\n').slice(1).map(r=>r.split(',').map(Number));
  const j=table.findIndex(([e])=>e>=3),[x,y]=table[j-1],[u,v]=table[j],ref=y+(3-x)*(v-y)/(u-x);
  const curve=table.map(z=>[z[0],z[1]/ref]);
  if(curve.length!==1000||curve.some(([e,v])=>e<1||e>100||!(v>.48&&v<4.4)))throw Error(key);
  charts[key]={a,i,curve};

 }
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||undefined,args:['--no-sandbox']});
 try{
  const p=await browser.newPage();
  await p.exposeFunction('write',async (dest,file,png)=>{
    if(!/^[a-z0-9_]+\.png$/.test(file))throw Error(file);
    const bytes=Buffer.from(png.split(',')[1],'base64');
    fs.writeFileSync(path.join(img,file),bytes);
  });
  const stats=await p.evaluate(async ({charts,font})=>{
   const ff=await new FontFace('Orbit','url(data:font/ttf;base64,'+font+')',{weight:'700'}).load();document.fonts.add(ff);
   const canvas=(w=438,h=438)=>{let b=document.createElement('canvas');b.width=w;b.height=h;return b};
   const load=async raw=>{const im=new Image();im.src='data:image/png;base64,'+raw;await im.decode();return im};
   const exportTo=(cv,file,dest='img')=>window.write(dest,file+'.png',cv.toDataURL());
   const colors={white:'#fff6e7',wheat:'#f1e6d6',gold:'#ffc46d'};
   const text=(c,s,x,y,sz,col=colors.white,ls=0)=>{c.fillStyle=col;c.font='700 '+sz+'px Orbit, sans-serif';c.textAlign='center';c.letterSpacing=ls+'px';c.fillText(s,x,y);c.letterSpacing='0px'};
   function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
   function line(c,x,y,X,Y,col,w=1){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.lineWidth=w;c.strokeStyle=col;c.stroke()}
   const X=e=>62+159*Math.log10(e),Y=v=>265-116*Math.log(v/.48)/Math.log(4.4/.48),peaks=[];
   function linePlot(c,curve){
     c.save();c.setLineDash([2,5]);
     for(let e of [1,3,10,30,100])line(c,X(e),150,X(e),266,'#46372b',1.15);
     for(let v of [.65,1,2,4])line(c,62,Y(v),380,Y(v),'#463728',1.12);
     c.setLineDash([]);line(c,62,148,62,265,'#a88b65',1.45);line(c,62,265,380,265,'#a88b65',1.45);
     for(let e of [1,3,10,30,100]){line(c,X(e),265,X(e),271,'#bca483',1.5);text(c,e+'',X(e),290,18,'#f7ebd9')}
     for(let j=2;j<=9;j++)if(j!==3)for(let e of [j,j*10])line(c,X(e),265,X(e),269,'#886c49');
     const path=new Path2D();
     curve.forEach(([e,v],i)=>i?path.lineTo(X(e),Y(v)):path.moveTo(X(e),Y(v)));
     const shade=new Path2D(path);shade.lineTo(380,265);shade.lineTo(62,265);shade.closePath();
     const fade=c.createLinearGradient(0,154,0,265);fade.addColorStop(0,'#ffac3960');fade.addColorStop(1,'#ec72060b');c.fillStyle=fade;c.fill(shade);
     const g=c.createLinearGradient(62,0,380,0);g.addColorStop(0,'#ff922b');g.addColorStop(.41,'#fff2cb');g.addColorStop(.55,'#ffaf43');g.addColorStop(.7,'#ffdf92');g.addColorStop(1,'#ff8621');
     c.lineCap='round';c.lineJoin='round';c.strokeStyle=g;c.lineWidth=3;c.shadowBlur=11;c.shadowColor='#ff8c1e';c.stroke(path);c.shadowBlur=0;
     let last=0;const best=[];
     for(const [name,lo,hi] of [['Fe K',5.5,9.0],['Compton',15,40]]){
       const [e,v]=curve.filter(([e,v],j)=>e>lo&&e<hi&&v>=curve[j-1][1]&&v>curve[j+1][1]).sort((a,b)=>b[1]-a[1])[0];
       const x=X(e),y=Y(v),ty=Math.min(y-17,173);
       text(c,name,x,ty,18,'#ffca80');const w=c.measureText(name).width;
       if(x-w/2<last+3||ty<120)throw Error('Peak annotation collision at '+e);
       last=x+w/2;line(c,x,ty+5,x,y-6,'#b78a56',1.4);dot(c,x,y,4,'#ffa534');dot(c,x,y,2.8,'#fff6d8');
       best.push(e);
     }
     text(c,'Energy (keV)',219,309,17,'#d0c1a5');c.restore();return best
   }

   for(const [k,{i,a,curve}] of Object.entries(charts)){
     const cv=canvas(438,304),c=cv.getContext('2d');
     c.fillStyle='#000';c.fillRect(0,0,438,304);c.translate(0,-105);
     // Keep all plot components together, with extra headroom for the narrow Fe K peak.
     const lift=(a===null && i<=55) ? 8 : 14;
     peaks.push([k,...linePlot(c,curve)]);
     const pixels=c.getImageData(0,lift,438,211-lift);
     c.fillStyle="#000";c.fillRect(0,105,438,211);c.putImageData(pixels,0,0);
     const m=a===null?'XILLVER':'RELXILL';
     const cycle=canvas(438,243),b=cycle.getContext('2d');
     b.drawImage(cv,0,0);
     text(b,m,219,233,21,colors.gold,1.8);
     await exportTo(cycle,a===null?'plot_local_i'+i:'plot_curve_'+k);
     text(c,m,177,337,20,a===null?'#f4dfbd':colors.gold,1.5);
     c.fillStyle=a===null?'#645448':'#ffb755';c.beginPath();c.roundRect(238,318,50,24,12);c.fill();
     dot(c,a===null?250:276,330,9,a===null?'#fff1d7':'#221000');
     line(c,298,328,305,335,'#ffbe6a',2.5);line(c,305,335,312,328,'#ffbe6a',2.5);
     await exportTo(cv,a===null?k:'rel_'+k);
     if(a===null)continue;
     const label=canvas(438,52),g=label.getContext('2d');
     text(g,'a∗ = '+(a/1000)+'   ·   i = '+i+'°',219,30,18,'#dfc8aa');
     await exportTo(label,'legend_'+k);
   }
   return peaks;
  },{charts,font:read(path.join(__dirname,'res/font/spacebold.ttf'))});
  fs.writeFileSync(path.join(review,'peaks.json'),JSON.stringify(stats,null,2));
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
