"""Build the two fixed alpha windows used by the static screen selector."""
from PIL import Image
from pathlib import Path
d=Path(__file__).parent/'res/drawable-nodpi'
for name, alpha in [('clear',0),('solid',255)]:
    im=Image.new('RGBA',(438,243),(0,0,0,alpha))
    # Retain the original hit box under automatic cropping. Corners are off-dial.
    for x in [0,437]:
        for y in [0,242]:im.putpixel((x,y),(0,0,0,255))
    im.save(d/('window_'+name+'.png'))
