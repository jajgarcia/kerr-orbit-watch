"""Exercise the actual packaged XML without executing Android code. Python 3 standard library."""
from pathlib import Path
import bisect, itertools, re, struct, zipfile, xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
package=here.parent/'Bundle/KerrOrbit-unsigned.aab'
android='{http://schemas.android.com/apk/res/android}'
def check_dimensions(raw,w,h):
    assert raw[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',raw[16:24])==(w,h)
with zipfile.ZipFile(package) as z:
    assert z.testzip() is None
    packaged=z.read('base/res/raw/watchface.xml')
    assert packaged==(here/'res/raw/watchface.xml').read_bytes()
    assert not any(f.endswith(('.dex','.so','.jks','.p12')) for f in z.namelist())
    wf=ET.fromstring(packaged)
    png={Path(f).stem:f for f in z.namelist() if f.endswith('.png')}
    strings={val.attrib['name'] for val in ET.parse(here/'res/values/strings.xml').getroot()}
    for node in wf.iter():
        for attr in ('displayName','screenReaderText','stringId'):
            if attr in node.attrib:assert node.attrib[attr] in strings
    seen=set()
    for item in wf.iter('PartImage'):
        w,h=[int(item.attrib[k]) for k in ['width','height']]
        for child in item.iter('Image'):
            img=child.attrib['resource']
            if (img,w,h) not in seen:
                stored=z.read(png[img])
                assert stored==(here/'res/drawable-nodpi'/(img+'.png')).read_bytes()
                check_dimensions(stored,w,h)
                seen.add((img,w,h))
    assert set(png)=={t[0] for t in seen}|{'preview'}
    print(len(png),'packaged graphics. All referenced resources present with matching dimensions.')
manifest=ET.parse(here.parent/'Review/bundle-manifest.xml').getroot()
assert manifest.find('application').get(android+'hasCode')=='false' and manifest.find('uses-permission') is None
assert manifest.find('uses-feature').get(android+'name')=='android.hardware.type.watch'
print('No executable code or requested permissions in the watch package.')
scene=wf.find('Scene')
section=scene.find('./BooleanConfiguration[@id="privacy"]/BooleanOption[@id="FALSE"]/Group')
assert section.find('./Variant[@mode="AMBIENT"]').get('value')=='0'
assert section.find('./BooleanConfiguration[@id="parameters"]/BooleanOption[@id="FALSE"]/PartImage/Image').get('resource')=='mask'
assert scene.find('./BooleanConfiguration[@id="privacy"]/BooleanOption[@id="TRUE"]/Group/PartImage/Image').get('resource')=='policy'
def parse_expr(text):
    checks=[]
    for term in text.split(' && '):
        m=re.fullmatch(r'\(\[(HOUR_0_23|BATTERY_PERCENT)\] < (\d+)\)',term)
        assert m
        checks.append((int(m[1]=='BATTERY_PERCENT'),int(m[2])))
    return checks
def names(item): return [img.get('resource') for img in item.findall('Images/Image')]
count=0
tested=set()
for mi,ms in itertools.product(range(4),range(3)):
    option=section.find(f'./ListConfiguration[@id="inclination"]/ListOption[@id="{mi}"]/Group/ListConfiguration[@id="spin"]/ListOption[@id="{ms}"]/Group')
    cond=option.find('Condition')
    branches=[]
    if cond is not None:
        terms={node.get('name'):parse_expr(node.text) for node in cond.find('Expressions')}
        branches=[(terms[key.get('expression')],key.find('Group')) for key in cond.findall('Compare')]
        branches.append(([],cond.find('Default/Group')))
    else: branches=[([],option)]
    for hour,charge in itertools.product(range(24),range(101)):
        values=(hour,charge)
        i=[(30,40,50,60,75)[bisect.bisect_right([9,12,15,18],hour)],30,60,75][mi]
        a=[(0,250,500,750,998)[min(charge//20,4)],0,998][ms]
        tag=f'a{a}_i{i}'
        branch=next(layer for rule,layer in branches if all(values[p]<v for p,v in rule))
        assert branch.get('name')==tag
        if branch not in tested:
            def panels(k):return branch.findall('./BooleanConfiguration[@id="cycle"]/BooleanOption[@id="'+k+'"]/Group/PartImage')
            bottom,top=panels('FALSE')
            assert names(top)==['disk_'+tag,'reveal']
            assert names(bottom)==['rel_'+tag,'x_i'+str(i)]
            assert int(top.get('height'))==348
            assert int(bottom.get('height'))+int(bottom.get('y'))==409
            assert names(panels('TRUE')[0])==['cycle_'+tag,'curve_'+tag,'local_i'+str(i)]
            tested.add(branch)
        count+=1
assert count==29088 and len(tested)==56
print(count,'clock, charge and manual choice combinations matched. All',len(tested),'branches reference the expected images in both tap modes.')
store=here.parent/'Store'
for f in (store/'Wear').glob('*.png'):check_dimensions(f.read_bytes(),438,438)
check_dimensions((store/'icon_512.png').read_bytes(),512,512)
check_dimensions((store/'feature_1024x500.png').read_bytes(),1024,500)
print('Listing dimensions checked. Physical tap behavior and device appearance require device testing.')
