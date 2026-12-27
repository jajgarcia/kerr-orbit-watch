"""Render a sample of the watch design directly from the packaged resources."""
from pathlib import Path
from layout import DISK_DOWN
from PIL import Image, ImageDraw, ImageFont
import math,sys
d=Path(__file__).parent/'res/drawable-nodpi'
def font(n):return ImageFont.truetype(str(d.parent/'font/spacebold.ttf'),n)
def layer(name):return Image.open(d/(name+'.png')).convert('RGBA')
def dial(tag='a998_i87',frame=None,sec=49,view='disk',hhmm='18:08',params=True):
    c=Image.new('RGBA',(438,438),'black')
    g=ImageDraw.Draw(c)
    if view=='disk':
        if frame is None: img=layer('thumb_'+tag)
        else:
            a=Image.open(d/('orbit_'+tag+'.webp'))
            a.seek(frame)
            img=a.convert('RGBA').resize((438,243),Image.Resampling.BILINEAR)
        c.alpha_composite(img,(0,105+DISK_DOWN[int(tag.split('_i')[1])]))
        g.text((219,339),'SAT  26 DEC',anchor='ms',font=font(23),fill='#f1e6d6')
    else:
        model='rel_'+tag if view!='local' else 'x_'+tag.split('_')[1]
        c.alpha_composite(layer(model).crop((0,0,438,243)),(0,105))
    if params:c.alpha_composite(layer('legend_'+tag),(0,348))
    c.alpha_composite(layer('indices'))
    g.text((219,104),hhmm,font=font(74),anchor='ms',fill='#fff6e7')
    x=219+208*math.sin(sec*math.pi/30)
    y=219-208*math.cos(sec*math.pi/30)
    for r,col in [(7,'#160b04'),(5.5,'#ffa638'),(2.5,'#fff0bc')]:
        g.ellipse((x-r,y-r,x+r,y+r),fill=col)
    return c.convert('RGB')
if __name__=='__main__':
    if len(sys.argv)==1:
        dial().save(d/'preview.png')
    else:
        for t in range(12*12):
            k=t//48; j=t%48
            img=dial(['a998_i87','a0_i20','a998_i55'][k],j%18 if j<36 else None,36+t//12)
            sys.stdout.buffer.write(img.tobytes())
