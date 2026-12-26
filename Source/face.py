"""Generate the WFF 1 definition from explicit choices in the watch face editor."""
from pathlib import Path
import xml.etree.ElementTree as xml
from itertools import product
from copy import deepcopy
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
words={'watch_face_name':'Kerr Orbit','inclination':'Inclination','spin':'Spin',
       'by_time':'Follow local time','by_charge':'Follow watch battery',
       'inc30':'30°','inc60':'60°','inc75':'75°','spin0':'0','spin998':'0.998',
       'parameters':'Show parameters','cycle':'Cycle all views with one tap',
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
for name,opts in [('inclination',['by_time','inc30','inc60','inc75']),('spin',['by_charge','spin0','spin998'])]:
    config=n(cfg,'ListConfiguration',id=name,displayName=name,screenReaderText=name,defaultValue=0)
    for k,opt in enumerate(opts):
        n(config,'ListOption',id=k,displayName=opt,screenReaderText=opt)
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
def date(node,ambient=False):
    item=n(node,'PartText',name='Date',x=14,y=314,width=410,height=34,alpha=0 if ambient else 255)
    dim(item,129 if ambient else 0)
    font=n(n(item,'Text',align='CENTER',maxLines=1),'Font',family='spacebold',size=23,color='#F1E6D6')
    tpl=n(n(font,'Upper'),'Template')
    tpl.text='%s  %s %s'
    for expr in ('[DAY_OF_WEEK_S]','[DAY_Z]','[MONTH_S]'):n(tpl,'Parameter',expression=expr)
def pair(parent,angle,spin):
    tag=f'a{spin}_i{angle}'
    slot=group(parent,tag)
    mode=n(slot,'BooleanConfiguration',id='cycle')
    # Lower hit region extends beyond the top view, so its exposed switch remains reachable.
    touch=group(n(mode,'BooleanOption',id='FALSE'),'Direct '+tag)
    tap(touch,'model_control',['rel_'+tag,'x_i'+str(angle)],105,304)
    date(touch)
    tap(touch,'view_control',['disk_'+tag,'reveal'],0,348)
    # One hit region, no overlapping interactive layers.
    single=group(n(mode,'BooleanOption',id='TRUE'),'Sequence '+tag)
    date(single)
    tap(single,'all_control',['cycle_'+tag,'curve_'+tag,'local_i'+str(angle)],105,304)
ambient=still(scene,'Ambient ring','ambient',alpha=0,**frame())
dim(ambient,255)
date(scene,True)
page=n(scene,'BooleanConfiguration',id='privacy')
active=group(n(page,'BooleanOption',id='FALSE'),'Active display')
dim(active)
inc=n(active,'ListConfiguration',id='inclination')
angles=[30,40,50,60,75]
spins=[0,250,500,750,998]
cutI={30:9,40:12,50:15,60:18}
cutS={0:20,250:40,500:60,750:80}
for j,lock_i in enumerate([None,30,60,75]):
    section=group(n(inc,'ListOption',id=j),f'Inclination {j}')
    sc=n(section,'ListConfiguration',id='spin')
    for k,lock_s in enumerate([None,0,998]):
        container=n(sc,'ListOption',id=k)
        if lock_i is not None and lock_s is not None:
            pair(container,lock_i,lock_s)
            continue
        root=group(container,f'Schedule {j} {k}')
        cond=n(root,'Condition')
        exprs=n(cond,'Expressions')
        # WFF uses the first true Compare. Each ordered row ends with its final spin band.
        for i,a in product(angles if lock_i is None else [lock_i],spins if lock_s is None else [lock_s]):
            predicates=[]
            if lock_i is None and i in cutI:predicates.append(f'([HOUR_0_23] < {cutI[i]})')
            if lock_s is None and a in cutS:predicates.append(f'([BATTERY_PERCENT] < {cutS[a]})')
            if predicates:
                key=f'pick{j}_{k}_{i}_{a}'
                n(exprs,'Expression',name=key).text=' && '.join(predicates)
                state=n(cond,'Compare',expression=key)
            else: state=n(cond,'Default')
            pair(state,i,a)
readout=n(active,'BooleanConfiguration',id='parameters')
still(n(readout,'BooleanOption',id='FALSE'),'Hide readout','mask',x=110,y=374,width=218,height=26)
still(n(readout,'BooleanOption',id='TRUE'),'Show readout','clear',x=0,y=0,width=1,height=1)
still(active,'Indices','indices',**frame())
info=group(n(page,'BooleanOption',id='TRUE'),'Privacy policy')
dim(info)
policy=still(info,'Kerr Orbit privacy policy','policy',**frame())
n(policy,'ScreenReader',stringId='policy_text')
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
