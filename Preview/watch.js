'use strict';
const $ = id=>document.getElementById(id);
const cache=new Map();
let state, active='', requested='', playing=false, timer, generation=0;
const pad=n=>String(n).padStart(2,'0');
const hhmm=n=>pad(Math.floor(n/60))+':'+pad(n%60);
const minutes=()=>{let d=new Date();return d.getHours()*60+d.getMinutes()};
const initial=()=>({inc:'auto',spin:'auto',gas:matchMedia('(prefers-reduced-motion: reduce)').matches?'off':'wake',
  rel:true,params:true,cycle:false,view:'disk',sleep:false,live:true,minutes:minutes(),charge:85});
function geometry(){
  const i=state.inc==='auto'?[20,35,55,72,87][[9,12,15,18].filter(h=>state.minutes>=h*60).length]:+state.inc;
  const a=state.spin==='auto'?[0,250,500,750,998][Math.min(4,Math.floor(state.charge/20))]:+state.spin;
  return {i,a,key:'a'+a+'_i'+i};
}
function fetchArt(key,i){
  if(!cache.has(key)){
    const url='assets/x_i'+i+'.png';
    const promise=fetch('assets/'+key+'.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(async data=>{
      data.local=url;
      data.localCycle='assets/plot_local_i'+i+'.png';
      await Promise.all([data.thumb,data.orbit,data.rel,data.legend,data.local,data.plot_curve,data.localCycle].map(src=>{const img=new Image();img.src=src;return img.decode()}));
      return data;
    });
    cache.set(key,promise);
    promise.catch(()=>cache.delete(key));
    if(cache.size>5)cache.delete(cache.keys().next().value);
  }
  return cache.get(key);
}
function stop(){
  clearTimeout(timer);
  $('motion').hidden=true;
  $('motion').removeAttribute('src');
  playing=false;
}
function start(){
  stop();
  if(!active || state.sleep || state.gas==='off'||document.hidden)return;
  // A fresh URL starts frame zero even on repeated wakes from a cached view.
  $('motion').src=art.orbit+'#'+(++playbackId);
  $('motion').hidden=false;
  playing=true;
  if(state.gas==='wake')timer=setTimeout(stop,3000);
}
let art, playbackId=0;
function updateDial(){
  const disk=state.view==='disk',sleep=state.sleep,cycle=state.cycle;
  const name=state.rel?'RELXILL':'XILLVER';
  $('dial').classList.toggle('asleep',sleep);
  const ring=sleep?'assets/ambient.png':'assets/indices.png';
  if($('ring').getAttribute('src')!==ring)$('ring').src=ring;
  $('seconds').hidden=sleep;
  $('model').hidden=sleep||cycle;
  $('model').setAttribute('aria-label','Switch to '+(state.rel?'XILLVER':'RELXILL'));
  $('date').hidden=!sleep&&!disk;
  $('overlay').hidden=sleep||disk;
  // Only the top 243 px of the panel are visible. Each tap mode has its own badge.
  $('overlay').style.clipPath='inset(0 0 '+(61/304*100)+'% 0)';
  $('legend').hidden=sleep||!state.params;
  $('still').hidden=sleep;
  if(art){
    const src=cycle?(state.rel?art.plot_curve:art.localCycle):(state.rel?art.rel:art.local);
    if($('chart').getAttribute('src')!==src)$('chart').src=src;
    $('chart').alt=disk?'':name+' reflection spectrum from 1 to 100 keV';
  }
  const next=sleep?'wake the watch':disk?'see the '+(cycle?'RELXILL':name)+' spectrum':cycle&&state.rel?'see the XILLVER spectrum':'return to the disk';
  $('tap').setAttribute('aria-label',next[0].toUpperCase()+next.slice(1));
  $('hint').textContent='Tap the '+(sleep?'watch':disk?'disk':'spectrum')+' to '+next+'.'+
    (!sleep&&!disk&&!cycle?' Tap below '+name+' to change models.':'');
}
async function render(restart=false){
  const {i,a,key}=geometry();
  $('angle').value=i+'°';
  $('spinval').value=a?(a/1000).toFixed(3):'0';
  $('hour').value=state.minutes;
  $('time').textContent=$('clock').value=hhmm(state.minutes);
  $('charge').value=state.charge;
  $('percent').value=state.charge+'%';
  for(const name of ['rel','cycle','params'])$(name).checked=state[name];
  for(const name of ['inc','spin','gas','views']){
    const selected=name==='views'?(state.sleep?'ambient':state.view):state[name];
    for(const b of $(name).children)b.setAttribute('aria-pressed',String(b.dataset.value===selected));
  }
  updateDial();
  if(state.sleep||state.gas==='off')stop();
  if(key===active){requested=key;if(restart)start();return}
  requested=key;
  const gen=++generation;
  $('hint').textContent='Loading the disk and spectrum…';
  try{
    const data=await fetchArt(key,i);
    if(key!==requested||generation!==gen)return;
    art=data;active=key;
    $('content').style.setProperty('--disk-top',((105+data.down)/438*100)+'%');
    $('still').src=art.thumb;
    $('legend').src=art.legend;
    updateDial();start();
  }catch(err){
    if(key===requested&&generation===gen){
      $('hint').textContent='Could not load this view. Tap Wake to retry.';
      $('content').hidden=true;active='';
    }
    return;
  }
  $('content').hidden=false;
}
function wake(){state.sleep=false;render(true)}
function tap(){
  if(state.sleep)return wake();
  if(state.view==='disk'){state.view='spectrum';if(state.cycle)state.rel=true}
  else if(state.cycle&&state.rel)state.rel=false;
  else{state.view='disk';if(state.cycle)state.rel=true}
  render();
}
$('tap').onclick=tap;
$('model').onclick=()=>{state.rel=!state.rel;render()};
for(const id of ['spin','gas','inc','views'])$(id).onclick=e=>{
  const v=e.target.dataset.value;if(!v)return;
  const wasAsleep=state.sleep;
  if(id==='views'){
    state.sleep=v==='ambient';
    if(!state.sleep)state.view=v;
  }else state[id]=v;
  render(id==='gas'||(wasAsleep&&!state.sleep));
};
for(const id of ['params','rel','cycle'])$(id).onchange=e=>{
  state[id]=e.target.checked;
  if(id==='rel'&&state.cycle){state.sleep=false;state.view='spectrum'}
  if(id==='cycle'&&state.cycle&&state.view==='disk')state.rel=true;
  render(!state.sleep&&id==='rel'&&state.cycle&&state.gas==='loop'&&!playing);
};
$('hour').oninput=e=>{state.minutes=+e.target.value;state.live=false;state.inc='auto';render()};
$('charge').oninput=e=>{state.charge=+e.target.value;state.spin='auto';render()};
$('now').onclick=()=>{state.live=true;state.minutes=minutes();state.inc='auto';render()};
$('replay').onclick=wake;
function tick(){
  const now=new Date();
  $('date').textContent=(now.toLocaleDateString('en-US',{weekday:'short'})+'  '+pad(now.getDate())+' '+now.toLocaleDateString('en-US',{month:'short'})).toUpperCase();
  $('seconds').style.transform='rotate('+(now.getSeconds()*6)+'deg)';
  if(state.live&&state.minutes!==minutes()){state.minutes=minutes();render()}
}
function reset(){state=initial();tick();render(true)}
$('reset').onclick=reset;
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();else{tick();start()}});
reset();setInterval(tick,1000);
