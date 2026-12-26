// Render the paired scientific plots, dial layers and listing previews from the same resources.
const path=require('node:path'),fs=require('node:fs'),{chromium}=require('playwright');
const img=path.join(__dirname,'res/drawable-nodpi'),data=path.join(__dirname,'../Science/data'),
      store=path.join(__dirname,'../Store'),review=path.join(__dirname,'../Review');
const read=p=>fs.readFileSync(p).toString('base64');
const pairs={},charts={};
for(const i of [30,40,50,60,75]){
 for(const a of [0,250,500,750,998,null]){
  const key=(a===null?'x':'a'+a)+'_i'+i;
  const table=fs.readFileSync(path.join(data,key+'.csv'),'utf8').trim().split('\n').slice(1).map(r=>r.split(',').map(Number));
  const j=table.findIndex(([e])=>e>=3),[x,y]=table[j-1],[u,v]=table[j],ref=y+(3-x)*(v-y)/(u-x);
  const curve=table.map(z=>[z[0],z[1]/ref]);
  if(curve.length!==1000||curve.some(([e,v])=>e<1||e>100||!(v>.48&&v<4.4)))throw Error(key);
  charts[key]={a,i,curve};
  if(a!==null)pairs[key]=read(path.join(data,'disk_'+key+'.png'));
 }
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||undefined,args:['--no-sandbox']});
 try{
  const p=await browser.newPage();
  await p.exposeFunction('write',async (dest,file,png)=>{
    if(!/^[a-z0-9_]+\.png$/.test(file))throw Error(file);
    const bytes=Buffer.from(png.split(',')[1],'base64');
    const rgb=dest==='wear'||file==='feature_1024x500.png';
    fs.writeFileSync(path.join({img,store,wear:path.join(store,'Wear'),review}[dest],file),rgb?await require('sharp')(bytes).removeAlpha().png().toBuffer():bytes)
  });
  const stats=await p.evaluate(async ({pairs,charts,font,amb})=>{
   const ff=await new FontFace('Orbit','url(data:font/ttf;base64,'+font+')',{weight:'700'}).load();document.fonts.add(ff);
   const canvas=(w=438,h=438)=>{let b=document.createElement('canvas');b.width=w;b.height=h;return b};
   const load=async raw=>{const im=new Image();im.src='data:image/png;base64,'+raw;await im.decode();return im};
   const exportTo=(cv,file,dest='img')=>window.write(dest,file+'.png',cv.toDataURL());
   const colors={white:'#fff6e7',wheat:'#f1e6d6',gold:'#ffc46d'};
   const text=(c,s,x,y,sz,col=colors.white,ls=0)=>{c.fillStyle=col;c.font='700 '+sz+'px Orbit, sans-serif';c.textAlign='center';c.letterSpacing=ls+'px';c.fillText(s,x,y);c.letterSpacing='0px'};
   function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()}
   function line(c,x,y,X,Y,col,w=1){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.lineWidth=w;c.strokeStyle=col;c.stroke()}
   function fill(c,x,y,w,h,col='#000'){c.fillStyle=col;c.fillRect(x,y,w,h)}
   const indices=canvas(),b=indices.getContext('2d');
   for(let k=0;k<60;k++){
     const t=k*Math.PI/30,dx=Math.sin(t),dy=-Math.cos(t),m=k%5===0,q=k%15===0,r=q?196:m?201:207;
     line(b,219+212*dx,219+212*dy,219+r*dx,219+r*dy,q?'#ffd088':m?'#d4be9e':'#71695e',q?3.6:m?2.8:1.5);
   }
   await exportTo(indices,'indices');
   const policy=canvas(),pr=policy.getContext('2d');fill(pr,0,0,438,438);pr.drawImage(indices,0,0);
   text(pr,'Kerr Orbit',219,138,18,'#edcea0',1);
   text(pr,'Privacy policy',219,169,28,colors.gold);
   const lines=['Time, date, battery and settings','are used on this watch only.','This face collects, stores and','shares no personal data.','Wear OS manages settings.'];
   lines.forEach((s,i)=>text(pr,s,219,201+25*i,20));
   text(pr,'Contact the developer via',219,340,18,colors.gold);
   text(pr,'App support on Google Play',219,363,17,colors.gold);
   await exportTo(policy,'policy');text(pr,'10:08',219,104,74);
   await exportTo(policy,'policy_preview','review');
   let clear=canvas(1,1);await exportTo(clear,'clear');
   const mask=canvas(218,26);fill(mask.getContext('2d'),0,0,218,26);await exportTo(mask,'mask');
   const reveal=canvas(438,348);fill(reveal.getContext('2d'),0,314,438,34);await exportTo(reveal,'reveal');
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
     for(const [name,lo,hi] of [['Fe K',5.5,8.9],['Compton',15,40]]){
       const [e,v]=curve.filter(([e,v],j)=>e>lo&&e<hi&&v>=curve[j-1][1]&&v>curve[j+1][1]).sort((a,b)=>b[1]-a[1])[0];
       const x=X(e),y=Y(v),ty=Math.min(y-17,173);
       text(c,name,x,ty,18,'#ffca80');const w=c.measureText(name).width;
       if(x-w/2<last+3||ty<120)throw Error('Peak annotation collision at '+e);
       last=x+w/2;line(c,x,ty+5,x,y-6,'#b78a56',1.4);dot(c,x,y,4,'#ffa534');dot(c,x,y,2.8,'#fff6d8');
       best.push(e);
     }
     text(c,'Energy (keV)',219,309,17,'#d0c1a5');c.restore();return best
   }
   function signature(c,rel,a,i,cycle){
     const m=rel?'RELXILL':'XILLVER';
     if(cycle)text(c,m,219,366,21,colors.gold,2);
     else {
       text(c,m,186,366,21,rel?colors.gold:'#f4dfbd',1.9);
       c.fillStyle=rel?'#ffb755':'#645448';c.beginPath();c.roundRect(250,349,53,25,13);c.fill();
       dot(c,rel?290:263,361.5,9.4,rel?'#221000':'#fff1d7');
     }
     text(c,rel?'a∗ = '+(a/1000)+'   ·   i = '+i+'°':'i = '+i+'°',219,393,17,'#dac4a9')
   }
   const live={},disk={},seq={},alt={};
   for(const [k,{i,a,curve}] of Object.entries(charts)){
     const spectrum=canvas(438,304),s=spectrum.getContext('2d');s.translate(0,-105);fill(s,0,105,438,304);
     peaks.push([k,...linePlot(s,curve)]);
     const solo=canvas(438,304),f=solo.getContext('2d');f.drawImage(spectrum,0,0);f.translate(0,-105);
     signature(s,a!==null,a,i,false);signature(f,a!==null,a,i,true);
     live[k]=spectrum;alt[k]=solo;
     await exportTo(spectrum,a===null?k:'rel_'+k);
     await exportTo(solo,a===null?'local_i'+i:'curve_'+k);
     if(a===null)continue;
     const d=canvas(438,348),t=d.getContext('2d'),pic=await load(pairs[k]);
     fill(t,0,0,438,314);
     t.drawImage(pic,0,110,438,209,0,105,438,209);
     const fade=t.createLinearGradient(0,300,0,314);fade.addColorStop(0,'#0000');fade.addColorStop(1,'#000');
     fill(t,0,300,438,14,fade);
     disk[k]=d;await exportTo(d,'disk_'+k);
     const cyc=canvas(438,304),z=cyc.getContext('2d');z.translate(0,-105);z.drawImage(d,0,0);
     fill(z,0,348,438,61);text(z,'KERR ORBIT',219,366,19,colors.gold,2.5);text(z,'a∗ = '+(a/1000)+'   ·   i = '+i+'°',219,393,17,'#dac4a9');
     seq[k]=cyc;await exportTo(cyc,'cycle_'+k)
   }
   const ambient=await load(amb);
   function dial(key,view,hm='18:08',sec=49,cycle=false,params=true){
     const cv=canvas(),c=cv.getContext('2d'),index=view==='x'?'x_i'+charts[key].i:key;
     const date=()=>text(c,'FRI  25 DEC',219,339,23,colors.wheat);
     fill(c,0,0,438,438);
     if(view==='ambient'){c.drawImage(ambient,0,0);c.globalAlpha=129/255;date();c.globalAlpha=149/255}
     else {
       if(cycle){date();c.drawImage(view==='disk'?seq[key]:alt[index],0,105)}
       else{c.drawImage(live[index],0,105);date();c.drawImage(view==='disk'?disk[key]:reveal,0,0)}
       if(!params)c.drawImage(mask,110,374);
       c.drawImage(indices,0,0);
       c.save();c.translate(219,219);c.rotate(sec*Math.PI/30);dot(c,0,-208,7,'#160b04');dot(c,0,-208,5.5,'#ffa638');dot(c,0,-208,3,'#fff0bc');c.restore()
     }
     text(c,hm,219,104,74);return cv
   }
   const key='a998_i75';
   const icon=dial(key,'disk','18:08',49,false,false);
   await exportTo(icon,'preview');
   const large=canvas(512,512),l=large.getContext('2d');
   l.imageSmoothingQuality='high';l.beginPath();l.arc(256,256,256,0,2*Math.PI);l.clip();l.drawImage(icon,0,0,512,512);
   await exportTo(large,'icon_512','store');
   const samples=[['01_disk',icon],['02_relxill',dial(key,'rel')],['03_xillver',dial(key,'x')],['04_morning',dial('a250_i30','disk','08:23',8)],['05_noon',dial('a500_i50','disk','12:34',42)],['06_manual',dial('a0_i60','rel','10:08',54,true)],['07_ambient',dial(key,'ambient','18:08')]];
   for(const [id,cv] of samples)await exportTo(cv,id,'wear');
   const all=canvas(1350,450),ct=all.getContext('2d');fill(ct,0,0,1350,450);
   for(let j=0;j<3;j++)ct.drawImage(samples[j][1],6+450*j,6);
   await exportTo(all,'overview','review');
   const graphic=canvas(1024,500),g=graphic.getContext('2d');fill(g,0,0,1024,500,'#060505');
   const glow=g.createRadialGradient(711,250,0,711,250,376);glow.addColorStop(0,'#421e0b');glow.addColorStop(1,'#08060400');fill(g,0,0,1024,500,glow);
   g.save();g.beginPath();g.arc(706,250,202,0,Math.PI*2);g.clip();g.imageSmoothingQuality='high';g.drawImage(icon,504,48,404,404);g.restore();text(g,'Kerr Orbit',281,237,65);text(g,'B L A C K   H O L E   W A T C H   F A C E',281,283,15,'#ffbc68');
   await exportTo(graphic,'feature_1024x500','store');
   let worst=0;
   for(let m=0;m<1440;m+=10){
     const h=String(Math.floor(m/60)).padStart(2,'0'),mins=String(m%60).padStart(2,'0');
     const d=dial(key,'ambient',h+':'+mins).getContext('2d').getImageData(0,0,438,438).data;
     let total=0;for(let i=0;i<d.length;i+=4)total+=Math.max(d[i],d[i+1],d[i+2]);
     worst=Math.max(worst,100*total/(Math.PI*219*219*255))
   }
   if(worst>15)throw Error('Ambient exceeds 15%');
   return {peaks,estimatedPeakAmbientPercent:worst}
  },{pairs,charts,font:read(path.join(__dirname,'res/font/spacebold.ttf')),amb:read(path.join(img,'ambient.png'))});
  fs.writeFileSync(path.join(review,'render.json'),JSON.stringify(stats,null,2));
  console.log('Plotted',stats.peaks.length,'curves. Estimated ambient max %',stats.estimatedPeakAmbientPercent)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
