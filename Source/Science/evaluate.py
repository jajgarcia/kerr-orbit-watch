"""Evaluate RELXILL 2.10.1 directly via its public local-model entry point.
Usage: RELXILL_TABLE_PATH=/dir python evaluate.py /path/to/liborbit_rel.so /path/to/relxill_defparam_refdat_0001.fits
"""
import ctypes as ct
import os, sys
from pathlib import Path
import numpy as np
from astropy.io import fits

assert os.getenv('RELXILL_TABLE_PATH')
out = Path(__file__).resolve().parent/'data'
out.mkdir(exist_ok=True)
with fits.open(sys.argv[2]) as hdus:
    parameters=hdus['MODEL'].data
    assert hdus['MODEL'].header['FITFUN'].lower()=='relxill'
    print(dict(zip(parameters['name'],parameters['value'].tolist())))
    data=hdus['DATA'].data
    lo,hi,ref = (np.asarray(data[k],dtype=np.float64) for k in ('bin_lo','bin_hi','value'))
assert np.all(hi>lo) and np.allclose(hi[:-1],lo[1:]) and len(lo)==2000
edges=np.ascontiguousarray(np.r_[lo, hi[-1]])
E=(lo+hi)/2
inside=(E>=1) & (E<=100)
assert inside.sum()==1000
lib=ct.CDLL(str(Path(sys.argv[1]).resolve()))
calc=lib.lmodrelxill
vector=np.ctypeslib.ndpointer(dtype=np.float64, ndim=1,flags='C_CONTIGUOUS')
calc.argtypes=[vector,ct.c_int,vector,ct.c_int,vector,vector,ct.c_char_p]
calc.restype=None
for a,label in ((.998,'a998'),(0.,'a0')):
    for i in (30,60,75):
        name=label+'_i'+str(i)
        # In the order of lmodel_relxill_public.dat. Additive norm is external and set to one.
        pars=np.array([3.,3.,15.,a,i,-1.,400.,0.,2.,3.1,1.,300.,3.])
        flux=np.zeros(len(lo))
        calc(edges, len(lo), pars, 1, flux, np.zeros_like(flux), b'')
        F=(E**2*flux/(hi-lo))[inside]
        assert np.all(np.isfinite(F)) and np.all(F>0)
        norm=F/F.max()
        if name=='a998_i30':
            diff=flux[inside]/ref[inside]-1
            print('vs upstream FITS (1-100 keV), max abs fractional diff',abs(diff).max(),'RMS',np.sqrt(np.mean(diff**2)))
        np.savetxt(out/(name+'.csv'),np.c_[E[inside], F, norm],delimiter=',',fmt='%.12g',header='E_keV,E2_dN_dE,E2_dN_dE_peak_normalized',comments='')
        print(name,'min,max',F.min(),F.max(),'Fe K, Compton candidates (keV, rel. flux)')
        for l,r in ((4.8,9),(13,50)):
            candidates=np.flatnonzero((E[inside]>l)&(E[inside]<r)&(F>np.roll(F,1))&(F>np.roll(F,-1)))
            print([(round(float(E[inside][j]),3),round(float(norm[j]),4)) for j in sorted(candidates,key=lambda v:-F[v])[:3]])
