"""Check the tap/replay wiring under a persistent parent. This models events, not Samsung firmware."""
import sys
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
def wf(f):
    with ZipFile(f) as z:return ET.fromstring(z.read("res/raw/watchface.xml"))
def returns(root):
    count=restart=0
    for part in root.iter('PartAnimatedImage'):
        ctl=part.find('AnimationController')
        if ctl.get('repeat')!='TRUE':continue
        group=part.find('AnimatedImages')
        views=group.findall('AnimatedImage')
        assert group.get('change')=='TAP'
        assert views[0].get('format')=='WEBP'
        assert len(views) in [2,3] and all(v.get('format')=='IMAGE' for v in views[1:])
        triggers=ctl.get('play').split()
        assert 'ON_VISIBLE' in triggers
        # Parent remains visible. Replacing the child drops its animation state.
        i=0
        for tap in range(8*len(views)):
            i=(i+1)%len(views)
            if i==0:
                count+=1
                if 'TAP' in triggers:restart+=1
    return restart,count
new=wf(sys.argv[1])
assert returns(new)==(800,800)
print('Event model requests playback on all 800 returns across 100 continuous-mode branches.')
if len(sys.argv)>2:
    old=wf(sys.argv[2])
    assert returns(old)==(0,800)
    for a,b in zip(old.iter('AnimationController'),new.iter('AnimationController')):
        if a.get('repeat')=='TRUE':a.attrib=b.attrib.copy()
    assert ET.tostring(new)==ET.tostring(old)
    with ZipFile(sys.argv[1]) as z,ZipFile(sys.argv[2]) as prev:
        assets=lambda f:{k:f.read(k) for k in f.namelist() if k.startswith('res/') and k!='res/raw/watchface.xml'}
        assert assets(z)==assets(prev)
    print('Baseline had zero tap replay requests. All non-controller XML and other packaged res/ assets match test1.')
