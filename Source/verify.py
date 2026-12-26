"""Check the 12 watch editor combinations and image references in a source tree and its APK."""
from pathlib import Path
from itertools import product
from xml.etree import ElementTree as et
from zipfile import ZipFile
import sys
from hashlib import sha256
base=Path(__file__).resolve().parent
wf=(base/'res/raw/watchface.xml').read_bytes()
doc=et.fromstring(wf)
assert et.parse(base/'res/xml/watch_face_info.xml').find('Editable').attrib['value']=='true'
assert {x.get('id'):x.get('defaultValue') for x in doc.find('UserConfigurations')}=={'inclination':'2','spin':'1','show_parameters':'TRUE'}
def active(el,opts):
    if el.tag in ('BooleanConfiguration','ListConfiguration'):
        picked=[child for child in el if child.get('id')==opts[el.get('id')]]
        assert len(picked)==1
        return active(picked[0],opts)
    if el.tag in ('ListOption','BooleanOption','Scene','Group'):
        return [leaf for child in el for leaf in active(child,opts)]
    return [el]
def images(opts):
    stack=active(doc.find('Scene'),opts)
    assert [q.tag for q in stack]==['PartImage','PartImage','PartText','PartImage','DigitalClock','PartDraw']
    ambient,disk,date,tap,clock,sec=stack
    assert date.get('name')=='Date' and clock.find('TimeText').get('hourFormat')=='SYNC_TO_DEVICE'
    assert ambient.get('alpha')=='0' and ambient.find('Variant').get('value')=='255'
    assert all(e.find('Variant').get('value')=='0' for e in (disk,tap,sec))
    assert tap.find('Images').get('change')=='TAP'
    return [disk.find('Image').get('resource')]+[i.get('resource') for i in tap.find('Images')]
charts=set()
for (j,angle),(k,a),flag in product(enumerate((30,60,75)),enumerate(('a0','a998')),('TRUE','FALSE')):
    opts=dict(inclination=str(j),spin=str(k),show_parameters=flag)
    names=images(opts)
    pair=f'{a}_i{angle}'
    assert names==['disk_'+pair,'indices',('chart_' if flag=='TRUE' else 'plain_')+pair]
    charts.add(names[-1])
    print(pair,flag,names[-1])
assert len(charts)==12
with ZipFile(sys.argv[1]) as apk:
    assert apk.testzip() is None
    assert wf==apk.read('res/raw/watchface.xml')
    assert not any(f.endswith('.dex') for f in apk.namelist())
    refs={i.get('resource') for i in doc.iter('Image')}|{'preview'}
    bitmaps=set()
    for name in refs:
        im=apk.read('res/drawable-nodpi-v4/'+name+'.png')
        assert im==(base/('res/drawable-nodpi/'+name+'.png')).read_bytes()
        assert int.from_bytes(im[16:20],'big')==438==int.from_bytes(im[20:24],'big')
        bitmaps.add(sha256(im).digest())
    assert len(bitmaps)==len(refs)==21
print('Verified the 12 choices, 21 assets, live time, date layer, two tap states and ambient variants in the compiled package.')
