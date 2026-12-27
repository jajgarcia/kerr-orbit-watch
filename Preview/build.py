"""Assemble the browser preview from the approved watch resources."""
from pathlib import Path
import shutil, json, base64, struct, sys
here = Path(__file__).resolve().parent
root = here.parent / 'Source' / 'res'
sys.path.insert(0, str(root.parent))
from layout import DISK_DOWN
res = root / 'drawable-nodpi'
out = here / 'assets'
out.mkdir(exist_ok=True)

def web_loop(raw):
    """Change only the WebP ANIM loop count. WFF controls repetition on Wear OS."""
    if raw[:4] != b'RIFF' or raw[8:12] != b'WEBP' or len(raw) != 8+int.from_bytes(raw[4:8],'little'):
        raise ValueError('Invalid WebP container')
    pos=12
    while pos+8 <= len(raw):
        name,size=struct.unpack_from('<4sI',raw,pos)
        if pos+8+size>len(raw):
            raise ValueError('Truncated WebP chunk')
        if name==b'ANIM' and size==6:
            return raw[:pos+12]+b'\0\0'+raw[pos+14:]
        pos+=8+size+(size%2)
    raise ValueError('Animated WebP required')

for p in [res/'ambient.png', res/'indices.png', root/'font/spacebold.ttf', root/'raw/ofl.txt', *res.glob('x_i*.png'), *res.glob('plot_local_i*.png')]:
    shutil.copy(p, out/p.name)
for angle, down in DISK_DOWN.items():
    for spin in [0,250,500,750,998]:
        tag = f'a{spin}_i{angle}'
        assets = dict(down=down)
        for key, ext in [('orbit','webp'), ('thumb','png'), ('rel','png'), ('legend','png'), ('plot_curve','png')]:
            raw = (res/f'{key}_{tag}.{ext}').read_bytes()
            if key=='orbit':
                raw=web_loop(raw)
            assets[key] = f'data:image/{ext};base64,' + base64.b64encode(raw).decode()
        (out/f'{tag}.json').write_text(json.dumps(assets,separators=(',',':')),encoding='utf-8')
print('Prepared 25 matched views in', out)
