"""Encode 1.5 second periodic animations from the offline ray renderer."""
from pathlib import Path
from PIL import Image, ImageFilter
import sys,concurrent.futures
assets=Path(__file__).resolve().parent/'res/drawable-nodpi'
def encode(src):
    raw=src.read_bytes()
    n=438*209*3
    assert len(raw)==n*18
    frames=[]
    for j in range(18):
        disk=Image.frombytes('RGB',(438,209),raw[j*n:j*n+n])
        frame=Image.new('RGBA',(438,243))
        frame.paste(disk,(0,0))
        if j==0: frame.save(assets/('thumb_'+src.stem+'.png'))
        small=frame.resize((216,120),Image.Resampling.LANCZOS)
        rgb=small.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.1,percent=105,threshold=2))
        rgb.putalpha(small.getchannel('A').point(lambda a: 255 if a>=128 else 0))
        frames.append(rgb)
    durations=[round((j+1)*1000/12)-round(j*1000/12) for j in range(18)]
    dest=assets/('orbit_'+src.stem+'.webp')
    frames[0].save(dest,save_all=True,append_images=frames[1:],duration=durations,quality=95,method=3,loop=1,allow_mixed=False)
    print(src.stem,dest.stat().st_size,flush=True)
if __name__=='__main__':
    with concurrent.futures.ProcessPoolExecutor(5) as p:list(p.map(encode,Path(sys.argv[1]).glob('*.rgb')))
