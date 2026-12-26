"""Read RELXILL's ISIS reference spectrum. Requires NumPy and Astropy.
Usage: python spectrum.py path/to/relxill_defparam_refdat_0001.fits
Produces an energy-ordered table for a logarithmic 1 to 100 keV plot.
"""
from pathlib import Path
import sys
from astropy.io import fits
import numpy as np

here = Path(__file__).resolve().parent
with fits.open(sys.argv[1], checksum=True) as f:
    assert f['MODEL'].header['FITFUN'].lower() == 'relxill'
    model = dict(zip(f['MODEL'].data['name'], f['MODEL'].data['value'].tolist()))
    data = f['DATA'].data
    lo, hi, photons = (data[k].copy() for k in ('bin_lo','bin_hi','value'))
assert np.all(hi > lo) and np.allclose(lo[1:], hi[:-1]) and np.all(photons > 0)
assert np.all(np.diff(lo)>0)
# Follow std_eval_model in test/refdata/fits_model_struct.sl.
energy = (lo + hi) / 2
power = energy**2 * photons / (hi - lo)
inside = (energy >= 1) & (energy <= 100)
E, S = energy[inside], power[inside]
assert np.all(np.isfinite(S))
np.savetxt(here/'spectrum.csv', np.c_[E,S,S/S.max()], delimiter=',', fmt='%.12g',
           header='E_keV,E2_dN_dE_reference,E2_dN_dE_peak_normalized', comments='')
print(model)
print('bins, energy range and peak', len(E), E[0], E[-1], S.max())
for low, high in ((5,7), (15,40)):
    ids = np.flatnonzero((E >= low) & (E <= high))
    idx = ids[np.argmax(S[ids])]
    print('local maximum', E[idx], S[idx]/S.max())
