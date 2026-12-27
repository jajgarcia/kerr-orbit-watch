"""Offline dial previews from approved watch face assets; not hardware screenshots."""
from pathlib import Path
from PIL import Image, ImageDraw
from simulate import dial, layer, font
out=Path(__file__).resolve().parent.parent/'Store'
out.mkdir(exist_ok=True)
sc=out/'simulated-screenshots'; sc.mkdir(exist_ok=True)
items=[('01-disk-high',dial('a998_i87')),('02-disk-low',dial('a0_i20',frame=7,hhmm='08:08',sec=8)),('03-relxill',dial('a998_i87',view='rel')),('04-xillver',dial('a998_i87',view='local')),('05-disk-middle',dial('a500_i55',frame=12,hhmm='12:08',params=False))]
c=Image.new('RGBA',(438,438),'black')
c.alpha_composite(layer('ambient'))
g=ImageDraw.Draw(c)
g.text((219,104),'18:08',font=font(74),anchor='ms',fill='#959088')
g.text((219,339),'SAT  26 DEC',font=font(23),anchor='ms',fill='#7a756e')
items.append(('06-ambient',c.convert('RGB')))
for name,im in items: im.save(sc/(name+'.png'))
# Artwork for store icon and feature banner only; screenshot files are unframed.
items[0][1].crop((7,7,431,431)).resize((512,512),Image.Resampling.LANCZOS).convert('RGBA').save(out/'icon-512.png')
banner=Image.new('RGB',(1024,500),'#080706')
g=ImageDraw.Draw(banner)
# Three smaller native dial renderings, no hardware mockups.
g.text((512,56),'KERR MOTION EDGE',font=font(41),anchor='mm',fill='#fff6e7')
for k,(_,im) in enumerate([items[0],items[2],items[3]]):
 x=64+k*308
 tile=im.resize((280,280),Image.Resampling.LANCZOS)
 mask=Image.new('L',(280,280),0)
 ImageDraw.Draw(mask).ellipse((0,0,279,279),fill=255)
 banner.paste(tile,(x,113),mask)
 g.ellipse((x,113,x+279,392),outline='#52331c',width=2)
 g.text((x+140,419),['Kerr disk','RELXILL','XILLVER'][k],anchor='mm',font=font(24),fill='#eab46d')
banner.save(out/'feature-1024x500.png')
