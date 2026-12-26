"""Exercise the actual packaged XML without executing Android code. Python 3 standard library."""
from pathlib import Path
import bisect, itertools, re, struct, zipfile, xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
import sys, io
from PIL import Image, ImageChops
package=Path(sys.argv[1])
android='{http://schemas.android.com/apk/res/android}'
def check_dimensions(raw,w,h):
    assert raw[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',raw[16:24])==(w,h)
with zipfile.ZipFile(package) as z:
    assert z.testzip() is None
    packaged=z.read('res/raw/watchface.xml')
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
    assets={Path(f).stem:f for f in z.namelist() if f.endswith(('.png','.webp'))}
    refs={e.get(key) for e in wf.iter() for key in ['resource','icon','thumbnail'] if e.get(key)}
    assert refs|{'preview'}==set(assets),set(assets)^refs
    for name,fn in assets.items():
        assert z.read(fn)==(here/'res/drawable-nodpi'/Path(fn).name).read_bytes()
    for node in wf.findall('UserConfigurations/ListConfiguration/ListOption'):
        check_dimensions(z.read(assets[node.get('icon')]),192,192)
    assert wf.find('UserConfigurations/ListConfiguration[@id="gas"]').get('defaultValue')=='0'
    assert sum(f.endswith('.webp') for f in assets.values())==25
    for name,fn in assets.items():
        if not fn.endswith('.webp'):continue
        im=Image.open(io.BytesIO(z.read(fn)))
        assert im.n_frames==18 and im.size==(216,120)
        frames=[];duration=0
        for i in range(18):
            im.seek(i); im.load()
            duration+=im.info['duration']
            alpha=im.convert('RGBA').getchannel('A')
            assert alpha.crop((0,0,216,102)).getextrema()==(255,255)
            assert alpha.crop((0,105,216,120)).getextrema()==(0,0)
            frames.append(im.convert('L'))
        assert duration==1500
        diffs=[sum(k*n for k,n in enumerate(ImageChops.difference(f,frames[i-1]).histogram())) for i,f in enumerate(frames)]
        assert min(diffs)>0 and diffs[0]<1.7*sum(diffs)/18, (name,diffs)
    print('ZIP integrity, resource references, icons and all 450 animation frames, durations, motion, loop seams and date transparency passed.')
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
            assert taps(direct)==[('model_control',[pre+'rel_'+key,pre+'x_i'+str(i)])]
            for node,iscycle in [(seq,True),(direct,False)]:
                assert node.find('PartText').get('name')=='Date'
                ctl='all_control' if iscycle else 'view_control'
                tail=['plot_curve_'+key,'plot_local_i'+str(i)] if iscycle else ['mask']
                if iscycle:
                    assert node.find('PartImage/Image').get('resource')=='legend_'+key
                    assert bool(node.find('PartImage[@name="Cover"]') is not None)==bool(pre)
                ctrl=node.find('Condition')
                for gas in ['0','1','2']:
                    picked=[el for fn,el in choices(ctrl) if fn({'CONFIGURATION.gas':gas})]
                    assert len(picked)<=1
                    panel=picked[0] if picked else ctrl.find('Default')
                    if gas=='1':
                        assert taps(panel)==[(ctl,['thumb_'+key]+tail)]
                        assert panel.find('PartAnimatedImage') is None
                        continue
                    part=panel.find('PartAnimatedImage')
                    assert part.get('name')==ctl
                    assert part.find('Variant[@mode="AMBIENT"]').get('value')=='0'
                    assert int(part.get('y'))+int(part.get('height'))==348
                    controller=part.find('AnimationController')
                    if gas=='2':
                        assert set(controller.get('play').split())=={'ON_VISIBLE','TAP'}
                        assert controller.get('repeat')=='TRUE'
                        assert controller.get('loopCount') is None
                        assert controller.get('afterPlaying')=='DO_NOTHING'
                    else:
                        assert controller.get('play')=='ON_VISIBLE'
                        assert controller.get('repeat')=='FALSE'
                        assert controller.get('loopCount')=='2' and controller.get('afterPlaying')=='THUMBNAIL'
                    assert part.find('AnimatedImages').get('change')=='TAP'
                    children=part.findall('AnimatedImages/AnimatedImage')
                    assert [c.get('resource') for c in children]==['orbit_'+key]+tail
                    assert children[0].get('thumbnail')=='thumb_'+key
            tested.add(branch)
        assert branch.get('expression')==('clean_' if pre else 'full_')+key
        count+=6
    assert len(tested)==25
print(count,'logical combinations covered using exhaustive hour, charge, inclination and spin selection plus structural checks on every tap mode and motion branch. No on-device test.')
