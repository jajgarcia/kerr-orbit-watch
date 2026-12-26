"""Build the web preview assets from one checkout. Run with Python 3.9 or newer."""
from pathlib import Path
import shutil, json, base64

here = Path(__file__).resolve().parent
root = here.parent / 'Source' / 'res'
res = root / 'drawable-nodpi'
out = here / 'assets'
out.mkdir(exist_ok=True)
for p in [res/'ambient.png', res/'indices.png', root/'font/spacebold.ttf', root/'raw/ofl.txt', *res.glob('x_i*.png')]:
    shutil.copy(p, out/p.name)
for angle in [30,40,50,60,75]:
    for spin in [0,250,500,750,998]:
        tag = f'a{spin}_i{angle}'
        assets = {}
        for key, ext in [('orbit','webp'), ('thumb','png'), ('rel','png'), ('legend','png')]:
            raw = (res/f'{key}_{tag}.{ext}').read_bytes()
            assets[key] = f'data:image/{ext};base64,' + base64.b64encode(raw).decode()
        (out/f'{tag}.json').write_text(json.dumps(assets,separators=(',',':')),encoding='utf-8')
print('Prepared 25 matched views in', out)
