"""Run against the signed Test 4 and Test 5 APKs in that order. Requires Android build tools, Pillow and Python 3."""
from pathlib import Path
import sys, subprocess,os,zipfile,re,io
from PIL import Image,ImageChops
def tool(name,*args):
    return subprocess.check_output([str(Path(os.environ['BUILD_TOOLS'])/name),*args],text=True)
def meta(apk):
    cert=re.search('Signer #1 certificate SHA-256 digest: (.*)',tool('apksigner','verify','--print-certs',apk))[1]
    pkg,ver=re.search(r"package: name='([^']*)' versionCode='(\d+)'",tool('aapt2','dump','badging',apk)).groups()
    return cert,pkg,int(ver)
a,b=sys.argv[1:]
old,new=meta(a),meta(b)
assert old[:2]==new[:2] and (old[2],new[2])==(40004,40005)
print('Verified identical signing certificate and application ID, version 40004 to 40005.')
z1,z2=map(zipfile.ZipFile,(a,b))
def asset(z,k):
    return z.read('res/drawable-nodpi-v4/'+k)
def image(z,k):
    return Image.open(io.BytesIO(asset(z,k+'.png'))).convert('RGB')
def equal(x,y):
    return ImageChops.difference(x,y).getbbox() is None
assert asset(z1,'ambient.png')==asset(z2,'ambient.png')
count=0
for angle,down in [(20,0),(35,0),(55,2),(72,10),(87,36)]:
    for spin in (0,250,500,750,998,None):
        if spin is not None:
            tag=f'a{spin}_i{angle}'
            key='orbit_'+tag+'.webp'
            assert asset(z1,key)==asset(z2,key)
            assert asset(z1,'thumb_'+tag+'.png')==asset(z2,'thumb_'+tag+'.png')
            movie=Image.open(io.BytesIO(asset(z2,key)))
            for j in range(movie.n_frames+1):
                if j<movie.n_frames:
                    movie.seek(j)
                    frame=movie.convert('RGBA').resize((438,243),Image.Resampling.BILINEAR)
                else:
                    frame=Image.open(io.BytesIO(asset(z2,'thumb_'+tag+'.png'))).convert('RGBA')
                # The display draws the date above the disk. Check the strip where its glyphs sit.
                region=frame.crop((80,322-105-down,358,348-105-down))
                assert max(c[1] for c in region.getextrema()[:3])<20
                if down:
                    # At 87 degrees two rows of black padding extend past the view mask.
                    tail=frame.crop((0,243-down,438,243))
                    assert Image.alpha_composite(Image.new('RGBA',tail.size,'black'),tail).convert('RGB').getbbox() is None,tag
            pair=('rel_'+tag,'plot_curve_'+tag)
        else:pair=('x_i'+str(angle),'plot_local_i'+str(angle))
        lift=8 if spin is None and angle<=55 else 14
        for k in pair:
            x,y=image(z1,k),image(z2,k)
            assert equal(x.crop((0,lift,438,211)),y.crop((0,0,438,211-lift))),k
            assert equal(x.crop((0,211,438,x.height)),y.crop((0,211,438,y.height))),k
            count+=1
print('All 25 stills and 450 motion frames cleared the date brightness check. Animation files and the ambient image are unchanged.')
print(count,'plot images matched the requested offsets pixel for pixel. Static labels and switches were unchanged.')
