"""Generate the WFF 1 definition from explicit choices in the watch face editor."""
from pathlib import Path
from layout import DISK_DOWN
import xml.etree.ElementTree as xml
from itertools import product
home=Path(__file__).resolve().parent
def n(parent,kind,**attrs):
    return xml.SubElement(parent,kind,{a:str(b) for a,b in attrs.items()})
def frame(y=0,h=438): return dict(x=0,y=y,width=438,height=h)
def group(parent,title):
    return n(parent,'Group',name=title,**frame())
def dim(obj,a=0): n(obj,'Variant',mode='AMBIENT',target='alpha',value=a)
def save(node,fn):
    xml.indent(node,space='  ')
    xml.ElementTree(node).write(home/'res'/fn,encoding='utf-8',xml_declaration=True)
words={'watch_face_name':'Kerr Motion Edge','gas':'Gas motion · Test 5','quiet':'Off','wake':'On wake · 3 seconds','loop':'Continuous while active','inclination':'Inclination','spin':'Spin',
       'by_time':'Follow local time','by_charge':'Follow watch battery',
       'inc20':'20°','inc55':'55°','inc87':'87°','spin0':'0','spin998':'0.998',
       'parameters':'Show parameters','cycle':'Tap to cycle 3 views',
       'model_control':'Switch between RELXILL and XILLVER',
       'view_control':'Switch between black hole and spectrum',
       'all_control':'Cycle through black hole, RELXILL and XILLVER',
       'privacy':'Read privacy policy',
       'policy_text':'Kerr Orbit privacy policy. Time, date, charge and settings are used on the watch. The face collects, stores and shares no personal data. Wear OS manages settings. Contact the developer via App support on Google Play.'}
resources=xml.Element('resources')
for key,val in words.items(): n(resources,'string',name=key).text=val
save(resources,'values/strings.xml')
face=xml.Element('WatchFace',width='438',height='438')
for key,value in [('CLOCK_TYPE','DIGITAL'),('PREVIEW_TIME','18:08:49')]:
    n(face,'Metadata',key=key,value=value)
cfg=n(face,'UserConfigurations')
for name,opts in [('inclination',['by_time','inc20','inc55','inc87']),('spin',['by_charge','spin0','spin998']),('gas',['wake','quiet','loop'])]:
    config=n(cfg,'ListConfiguration',id=name,displayName=name,screenReaderText=name,defaultValue=0,icon="pick_"+opts[0])
    for k,opt in enumerate(opts):
        n(config,'ListOption',id=k,displayName=opt,screenReaderText=opt,icon="pick_"+opt)
for name,default in [('parameters','TRUE'),('cycle','FALSE'),('privacy','FALSE')]:
    n(cfg,'BooleanConfiguration',id=name,displayName=name,screenReaderText=name,defaultValue=default)
scene=n(face,'Scene',backgroundColor='#000000')
def still(node,t,img,**attrs):
    item=n(node,'PartImage',name=t,**attrs)
    n(item,'Image',resource=img)
    return item
def tap(node,t,res,y,h):
    item=n(node,'PartImage',name=t,**frame(y,h))
    dim(item)
    n(item,'ScreenReader',stringId=t)
    images=n(item,'Images',change='TAP')
    for img in res: n(images,'Image',resource=img)
    return item
def date(node,ambient=False):
    item=n(node,'PartText',name='Date',x=14,y=314,width=410,height=34,alpha=0 if ambient else 255)
    dim(item,129 if ambient else 0)
    font=n(n(item,'Text',align='CENTER',maxLines=1),'Font',family='spacebold',size=23,color='#F1E6D6')
    tpl=n(n(font,'Upper'),'Template')
    tpl.text='%s  %s %s'
    for expr in ('[DAY_OF_WEEK_S]','[DAY_Z]','[MONTH_S]'):n(tpl,'Parameter',expression=expr)

def branch(cond,key,expr):
    n(cond.find('Expressions'),'Expression',name=key).text=expr
    return n(cond,'Compare',expression=key)
def choose(node):
    c=n(node,'Condition')
    n(c,'Expressions')
    return c
def match(setting,code):
    return f'[CONFIGURATION.{setting}] == "{code}"'
def level(key,setting,auto,manual,idx):
    rules=[match(setting,0)]
    if idx:rules.append(f'[{key}] >= {auto[idx-1]}')
    if idx<len(auto):rules.append(f'[{key}] < {auto[idx]}')
    a='('+' && '.join(rules)+')'
    if idx in manual:a='('+match(setting,manual[idx])+' || '+a+')'
    return a
ambient=still(scene,'Ambient ring','ambient',alpha=0,**frame())
dim(ambient,255)
date(scene,True)
# Keep a single native configuration at scene level. No child configuration elements.
readout=n(scene,'BooleanConfiguration',id='parameters')
for visible in ['TRUE','FALSE']:
    suff='full' if visible=='TRUE' else 'clean'
    root=group(n(readout,'BooleanOption',id=visible),'Active '+suff)
    dim(root)
    c=choose(root)
    info=branch(c,'policy_'+suff,match('privacy','TRUE'))
    policy=still(info,'Kerr Orbit privacy policy','policy',**frame())
    n(policy,'ScreenReader',stringId='policy_text')
    for ii,ss in product(range(5),range(5)):
        angle=[20,35,55,72,87][ii]
        spin=[0,250,500,750,998][ss]
        tag=f'a{spin}_i{angle}'
        key=suff+'_'+tag
        i=level('HOUR_0_23','inclination',[9,12,15,18],{0:1,2:2,4:3},ii)
        a=level('BATTERY_PERCENT','spin',[20,40,60,80],{0:1,4:2},ss)
        layer=branch(c,key,i+' && '+a)
        # Keep the disk permanently mounted. Taps affect only ordinary PNGs.
        # One instance of the player per geometry, shared by both navigation modes.
        switch=choose(layer)
        stopped=branch(switch,'off_'+key,match('gas',1))
        disk_y=105+DISK_DOWN[angle]
        still(stopped,'Disk','thumb_'+tag,**frame(disk_y,243))
        loop=branch(switch,'loop_'+key,match('gas',2))
        wake=n(switch,'Default')
        for parent,continuous in [(wake,False),(loop,True)]:
            part=n(parent,'PartAnimatedImage',name='Gas flow',**frame(disk_y,243))
            dim(part)
            opts=dict(repeat='TRUE') if continuous else dict(repeat='FALSE',loopCount=2,afterPlaying='THUMBNAIL')
            n(part,'AnimationController',play='ON_VISIBLE',resumePlayBack='FALSE',
                beforePlaying='FIRST_FRAME',**opts)
            n(part,'AnimatedImage',resource='orbit_'+tag,format='WEBP',thumbnail='thumb_'+tag)
        date(layer)
        modes=choose(layer)
        seq=branch(modes,'cycle_'+key,match('cycle','TRUE'))
        tap(seq,'all_control',['window_clear','plot_curve_'+tag,'plot_local_i'+str(angle)],105,243)
        direct=n(modes,'Default')
        # Spectrum and model badge share the same 243-pixel clipping mask.
        # A separate lower tap strip selects the model. It has no visible ink on the disk.
        panel=n(direct,'Group',name='Spectrum panel',**frame(105,304))
        tap(panel,'model_control',['rel_'+tag,'x_i'+str(angle)],0,304)
        top=tap(panel,'view_control',['window_clear','window_solid'],0,243)
        top.set('renderMode','MASK')
        if visible=='TRUE':still(layer,'Readout','legend_'+tag,**frame(348,52))
        still(layer,'Indices','indices',**frame())
clock=n(scene,'DigitalClock',**frame(25,108))
dim(clock,149)
time=n(clock,'TimeText',format='hh:mm',hourFormat='SYNC_TO_DEVICE',align='CENTER',**frame(0,108))
n(time,'Font',family='spacebold',size=74,color='#FFF6E7')
dot=n(scene,'PartDraw',name='Orbital seconds',pivotX='0.5',pivotY='0.5',**frame())
dim(dot)
n(dot,'Transform',target='angle',value='[SECOND] * 6')
for x,y,w,color in [(212,4,14,'#160B04'),(213.5,5.5,11,'#FFA638'),(216,8,6,'#FFF0BC')]:
    n(n(dot,'Ellipse',x=x,y=y,width=w,height=w),'Fill',color=color)
save(face,'raw/watchface.xml')
