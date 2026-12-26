const sharp=require('sharp'),path=require('path'),fs=require('fs');
const files=path.join(__dirname,'res/drawable-nodpi');
(async()=>{
 const parts=[];
 const text=(x,y,label,size=30,color='#ffeede')=>'<text x="'+x+'" y="'+y+'" font-family="DejaVu Sans" font-weight="bold" font-size="'+size+'" fill="'+color+'">'+label+'</text>';
 let svg='<svg width="850" height="910" xmlns="http://www.w3.org/2000/svg">'+text(43,63,'Kerr Orbit',39)+text(570,60,'3.0.1   /   Preview',24,'#ffbe70');
 svg+=text(43,126,'Inclination')+text(283,125,'Auto follows local time',23,'#c8c0ba');
 svg+=text(43,380,'Spin')+text(283,379,'Auto follows watch battery',23,'#c8c0ba');
 svg+=text(43,636,'Tap to cycle 3 views')+text(43,880,'Black hole',24)+text(324,880,'RELXILL',24)+text(587,880,'XILLVER',24);
 svg+='<path stroke="#cda16f" fill="none" stroke-width="4" d="M255 752h34m-12-12 12 12-12 12M525 752h34m-12-12 12 12-12 12"/></svg>';
 const overlay={input:Buffer.from(svg),top:0,left:0};
 for(const [j,row] of [['by_time','inc30','inc60','inc75'],['by_charge','spin0','spin998']].entries()){
   for(const [k,id] of row.entries())parts.push({input:await sharp(path.join(files,'pick_'+id+'.png')).resize(169,169).png().toBuffer(),top:151+254*j,left:43+198*k});
 }
 for(const [i,src] of ['cycle_a998_i75','curve_a998_i75','local_i75'].entries()){
    parts.push({input:await sharp(path.join(files,'clean_'+src+'.png')).resize(244).png().toBuffer(),top:684,left:12+270*i});
 }
 await sharp({create:{width:850,height:910,channels:3,background:'#070709'}}).composite([...parts,overlay]).png().toFile(path.join(__dirname,'../Review/KerrOrbit-3.0.1-Controls.png'));
})().catch(e=>{console.error(e);process.exitCode=1});
