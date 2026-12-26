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
    icons=[o.get('icon') for o in wf.findall('UserConfigurations/ListConfiguration/ListOption')]
    assert icons==['pick_by_time','pick_inc30','pick_inc60','pick_inc75','pick_by_charge','pick_spin0','pick_spin998']
    for icon in icons:check_dimensions(z.read(png[icon]),192,192)
    assert set(png)=={t[0] for t in seen}|{'preview'}|set(icons)
    print(len(png),'packaged graphics. Seven choice icons and all image dimensions verified.')
manifest=ET.parse(here.parent/'Review/bundle-manifest.xml').getroot()
assert manifest.get('package')=='org.kerrorbit.wear' and manifest.get(android+'versionCode')=='30002'
assert manifest.find('application').get(android+'hasCode')=='false' and manifest.find('uses-permission') is None
assert manifest.find('uses-feature').get(android+'name')=='android.hardware.type.watch'
print('Version 30002, no executable code or requested permissions.')
scene=wf.find('Scene')
assert [o.get('id') for o in scene.iter() if o.tag.endswith('Configuration')]==['parameters']
def read_expr(s):
    # Small, restricted parser for the literal comparisons and logical operators in this file.
    tokens=iter(re.findall(r'\[[\w.]+\]|"\w+"|\d+|>=|<|==|\(|\)|&&|\|\|',s))
    pos=next(tokens)
    def advance():
        nonlocal pos
        prev=pos
        pos=next(tokens,None)
        return prev
    def atom():
        if pos=='(':
            advance()
            check=or_test()
            assert advance()==')'
            return check
        name=advance()[1:-1]
        op=advance()
        val=advance()
        if op=='==':
            assert val.startswith('"')
            return lambda ctx:ctx[name]==val[1:-1]
        if op=='>=':return lambda ctx:ctx[name]>=int(val)
        assert op=='<'
        return lambda ctx:ctx[name]<int(val)
    def and_test():
        terms=[atom()]
        while pos=='&&':
            advance()
            terms.append(atom())
        if len(terms)==1:return terms[0]
        return lambda ctx:all(t(ctx) for t in terms)
    def or_test():
        terms=[and_test()]
        while pos=='||':
            advance()
            terms.append(and_test())
        if len(terms)==1:return terms[0]
        return lambda ctx:any(t(ctx) for t in terms)
    rule=or_test()
    assert pos is None
    return rule
def choices(c):
    expr={n.get('name'):read_expr(n.text) for n in c.find('Expressions')}
    return [(expr[o.get('expression')],o) for o in c.findall('Compare')]
def show(item):return [img.get('resource') for img in item.findall('Images/Image')]
def taps(el):return [(n.get('name'),show(n)) for n in el.findall('PartImage')]
count=0
for visible in ['TRUE','FALSE']:
    group=scene.find(f'BooleanConfiguration/BooleanOption[@id="{visible}"]/Group')
    assert group.find('Variant').get('value')=='0'
    pre='' if visible=='TRUE' else 'clean_'
    rules=choices(group.find('Condition'))
    privacy,panels=rules[0],rules[1:]
    assert privacy[0]({'CONFIGURATION.privacy':'TRUE'}) and not privacy[0]({'CONFIGURATION.privacy':'FALSE'})
    assert privacy[1].find('PartImage/Image').get('resource')=='policy'
    assert len(panels)==25
    tested=set()
    for hour,batt,mi,ms in itertools.product(range(24),range(101),range(4),range(3)):
        ctx={'HOUR_0_23':hour,'BATTERY_PERCENT':batt,'CONFIGURATION.inclination':str(mi),'CONFIGURATION.spin':str(ms)}
        selected=[p for ok,p in panels if ok(ctx)]
        assert len(selected)==1,ctx
        branch=selected[0]
        i=[(30,40,50,60,75)[bisect.bisect_right([9,12,15,18],hour)],30,60,75][mi]
        a=[(0,250,500,750,998)[min(batt//20,4)],0,998][ms]
        key=f'a{a}_i{i}'
        if branch not in tested:
            c=branch.find('Condition')
            (mode,seq),=choices(c)
            direct=c.find('Default')
            assert mode({'CONFIGURATION.cycle':'TRUE'}) and not mode({'CONFIGURATION.cycle':'FALSE'})
            assert taps(seq)==[('all_control',[pre+'cycle_'+key,pre+'curve_'+key,pre+'local_i'+str(i)])]
            assert taps(direct)==[('model_control',[pre+'rel_'+key,pre+'x_i'+str(i)]),('view_control',['disk_'+key,'reveal'])]
            for obj in [seq,direct]:
                assert obj.find('PartText').get('name')=='Date'
                first=obj.find('PartImage')
                assert int(first.get('y'))+int(first.get('height'))==(374 if pre else 409)
                assert all(child.get('change')=='TAP' for child in obj.iter('Images'))
            tested.add(branch)
        assert show(branch.find('Condition/Compare/PartImage'))[0]==pre+'cycle_'+key
        count+=2
    assert len(tested)==25
print(count,'hour, battery, manual, parameter and tap mode combinations verified against the packaged XML. Physical Samsung testing pending.')
