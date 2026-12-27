import numpy as np,ctypes as ct,os
from astropy.io import fits
from pathlib import Path
src=Path(os.environ["RELXILL_SRC"])/"test/refdata/refdata_localModels"
Path('data').mkdir(exist_ok=True)
def ref(model):
    with fits.open(src/model/f'{model}_defparam_refdat_0001.fits') as f:
        print(dict(zip(f['MODEL'].data['name'], f['MODEL'].data['value'].tolist())))
        return tuple(np.array(f['DATA'].data[k], dtype='float64') for k in ('bin_lo','bin_hi','value'))
lo,hi,r=ref('relxill')
xl,xh,x=ref('xillver')
assert np.allclose(lo,xl) and np.allclose(hi,xh)
edges=np.ascontiguousarray(np.r_[lo,hi[-1]])
E=(lo+hi)/2
mask=(E>=1)&(E<=100)
lib=ct.CDLL(os.environ.get('ORBIT_LIB','./build/liborbit_rel.so'))
vec=np.ctypeslib.ndpointer(dtype=np.float64, ndim=1,flags='C_CONTIGUOUS')
def calc(model,pars):
    f=getattr(lib,'lmod'+model)
    f.argtypes=[vec,ct.c_int,vec,ct.c_int,vec,vec,ct.c_char_p]
    f.restype=None
    flux=np.zeros(len(lo));f(edges,len(lo),np.array(pars,dtype='float64'),1,flux,np.zeros_like(lo),b'')
    assert np.isfinite(flux).all() and (flux[mask]>0).all()
    return flux
def save(tag,F):
    Y=(E**2*F/(hi-lo))[mask]
    print(tag,'min max',Y.min(),Y.max(), flush=True)
    np.savetxt('data/'+tag+'.csv',np.c_[E[mask],Y],delimiter=',',fmt='%.12g',header='E_keV,E2_dN_dE',comments='')
for i in (30,20,35,55,72,87):
    pars=[2,1,300,3.1,0,i,-1]
    raw=calc('xillver',pars)
    if i==30:
        print('XILLVER default vs model repo',np.max(abs(raw[mask]/x[mask]-1.)))
    Y=calc('xillver',pars[:-1]+[3])
    if i!=30:save('x_i'+str(i),Y)
for i in (30,20,35,55,72,87):
    for a in (0.,.25,.5,.75,.998):
        pars=[3,3,15,a,i,-1,400,0,2,3.1,1,300,3]
        flux=calc('relxill',pars)
        tag='a%d_i%d'%(round(a*1000),i)
        if i!=30:save(tag,flux)
        if a==.998 and i==30:
            print('RELXILL default vs model repo',np.max(abs(flux[mask]/r[mask]-1.)))
