"""Compare the five local time states at fixed spin using actual watch resources."""
from simulate import dial, font, Image, ImageDraw
import sys
bg='#111216'
w,h=1000,2630
out=Image.new('RGB',(w,h),bg)
draw=ImageDraw.Draw(out)
def title(x,y,s,size,color='#fff6e7'):
    draw.text((x,y),s,fill=color,font=font(size),anchor='mm')
title(500,62,'Kerr Motion Edge',58)
title(500,133,'TEST 5     /     LOCAL TIME     /     SPIN 0.998',28,'#dcbd93')
title(262,207,'DISK',29,'#ffa949')
title(738,207,'RELXILL',29,'#ffa949')
mask=Image.new('L',(438,438))
ImageDraw.Draw(mask).ellipse((0,0,437,437),fill=255)
for j,(a,t) in enumerate(zip([20,35,55,72,87],['07:00','10:00','13:00','16:00','19:00'])):
    y=244+475*j
    for x,v in [(43,'disk'),(519,'rel')]:
        out.paste(dial('a998_i'+str(a),view=v,hhmm=t),(x,y),mask)
out.save(sys.argv[1])
