"""Simulate static masks using actual resources. Does not emulate Wear OS tap delivery or lifecycle."""
import io, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
apk=zipfile.ZipFile(sys.argv[1])
wf=ET.fromstring(apk.read('res/raw/watchface.xml'))
assets={Path(n).stem:n for n in apk.namelist() if n.endswith(('.png','.webp'))}
def read(name,frame=0):
    with Image.open(io.BytesIO(apk.read(assets[name]))) as im:
        im.seek(frame)
        return im.convert('RGBA')
def opts(parent,key):
    images=parent.find("PartImage[@name='"+key+"']/Images")
    assert images.get("change")=="TAP"
    return [read(i.get('resource')) for i in images]
total=0
for branch in wf.findall('Scene/BooleanConfiguration/BooleanOption/Group/Condition/Compare'):
    branches=branch.findall('Condition')
    if len(branches)!=2:continue
    ctrl,modes=branches
    player=next(p for p in ctrl.iter('PartAnimatedImage') if p.find('AnimationController').get('repeat')=='TRUE')
    assert player.find('AnimationController').get('play')=='ON_VISIBLE'
    gas=player.find('AnimatedImage').get('resource')
    panel=modes.find('Default/Group')
    h=int(panel.get('height'))
    assert panel.find("PartImage[@name='view_control']").get('renderMode')=='MASK'
    clear,solid=opts(panel,'view_control')
    assert panel.find('PartDraw') is None
    masks=[]
    for win in (clear,solid):
        mask=Image.new('L',(438,h),0)
        mask.paste(win.getchannel('A'),(0,0))
        masks.append(mask)
    assert masks[0].crop((1,0,437,243)).getextrema()==(0,0)
    assert masks[1].crop((0,0,438,243)).getextrema()==(255,255)
    under=[]
    dy=int(player.get('y'))-105
    assert 0<=dy<=36
    for f in (0,6):
        bg=Image.new('RGBA',(438,h),'black')
        bg.alpha_composite(read(gas,f).resize((438,243)),(0,dy))
        bg.paste('white',(120,220,318,230)) # stand-in for date
        under.append(bg)
    region=(1,0,437,243)
    assert under[0].crop(region).tobytes()!=under[1].crop(region).tobytes()
    rel,local=opts(panel,'model_control')
    assert rel.tobytes()!=local.tobytes()
    for chart in (rel,local):
        assert chart.size==(438,h) and chart.getextrema()[-1]==(255,255)
        for bg in under:
            opened=Image.composite(chart,bg,masks[1])
            assert opened.crop(region).tobytes()==chart.crop(region).tobytes()
            closed=Image.composite(chart,bg,masks[0])
            assert closed.crop(region).tobytes()==bg.crop(region).tobytes()
            footer=(0,243,438,h)
            assert closed.crop(footer).tobytes()==opened.crop(footer).tobytes()==bg.crop(footer).tobytes()
            assert closed.crop((95,210,340,243)).tobytes()==bg.crop((95,210,340,243)).tobytes()
    start,first,second=opts(modes.find('Compare'),'all_control')
    assert start.tobytes()==clear.tobytes()
    assert first.tobytes()!=second.tobytes()
    for bg in under:
        for i,overlay in enumerate([start,first,second,start]):
            out=Image.alpha_composite(bg.crop((0,0,438,243)),overlay)
            expected=bg if i in (0,3) else overlay
            assert out.crop(region).tobytes()==expected.crop(region).tobytes()
    total+=1
assert total==50
print('PASS. Offline compositing simulation for 25 geometries and two parameter settings, two disk frames each, both models and both navigation modes.')
print('Validated panel coverage, date marker, footer, and restored disk pixels. No device, lifecycle, touch dispatch or battery test.')
