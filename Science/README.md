# Kerr Motion Edge · five-by-five model grid

These data support the automatic settings for Test 4. This folder contains 25 disk renders, 25 RELXILL spectra, five XILLVER comparison spectra and the code to regenerate them. The disk and both spectral modes share the same inclinations. The pinned model definitions have an upper inclination bound of 87°. The XILLVER table samples span approximately 18.2° to 87.1°. This grid stays within both. The 30° evaluations in the log are reference checks only.

## Selection on the watch

Each setting can be automatic or fixed independently. The fixed choices are 20°, 55° and 87° for inclination and 0 or 0.998 for spin. In automatic mode the following values take effect at the start of each interval. The clock follows the local calendar day.

| Local time | Inclination | Charge | Spin |
| --- | ---: | --- | ---: |
| Midnight to 08:59 | 20° | 0–19% | 0 |
| 09:00 to 11:59 | 35° | 20–39% | 0.25 |
| 12:00 to 14:59 | 55° | 40–59% | 0.50 |
| 15:00 to 17:59 | 72° | 60–79% | 0.75 |
| 18:00 to 23:59 | 87° | 80–100% | 0.998 |

Read the two pairs of columns independently. All 25 combinations are available. For example, 13:00 at 76% selects disk_a750_i55.png and a750_i55.csv. Switching off relativistic transfer selects x_i55.csv without changing the disk or the chosen spin. A zero-spin disk in RELXILL still includes relativistic transfer.

## Reading the spectra

The CSV files contain 1,000 bins between 1 and 100 keV. The first column is the bin midpoint in keV. The second is the model photon flux per bin multiplied by the squared energy and divided by the bin width. The stored values retain the original model normalization. To reproduce the comparison, divide each curve by its own value linearly interpolated at 3 keV and use common logarithmic axes. This is a shape comparison. There is no detector response or observed spectrum.

Both calculations use the reference RELXILL 2.10.1 grids, photon index 2, log ξ = 3.1, solar iron abundance, cutoff energy 300 keV, zero redshift, and a positive reflection fraction of 3 with the primary continuum included. The RELXILL emissivity indices are both 3, the break radius is 15 gravitational radii and the disk extends from the prograde ISCO to 400 gravitational radii. XILLVER uses the selected inclination as the emission angle for a single slab. It has no spin parameter. RELXILL weights emission angles over the disk when applying relativistic transfer. The two curves can therefore differ in angular weighting as well as in broadening.

The 438 × 438 PNGs use the Kerr Orbit Lab 2.0 backward null-geodesic tracer with four samples in each dimension per pixel. The bolometric brightness proxy scales as g⁴ r⁻³. The gold color and filament texture are illustrative. All 25 geometries were traced again for Test 4. The watch uses a separate flow renderer on the same ray data for stills and animation. The ray logs record convergence checks, including 9,460 sample directions per image.

## Reproduction

Use a fresh Linux working directory. The commands below write to data and build. They require a C++17 compiler with OpenMP, libpng, CFITSIO, FFTW3, Python 3, Astropy and NumPy. The build script targets the Linux shared libraries libcfitsio.so.10 and libfftw3.so.3. Set RELXILL_SRC to the absolute path of a fresh copy of the [pinned RELXILL source](https://github.com/thdauser/relxill/tree/b7376f3fa13430d91bf903f1766b534c5294afc8). The wrapper generator writes into that copy. Set RELXILL_TABLE_PATH to the absolute directory containing the two uncompressed [model tables](https://www.sternwarte.uni-erlangen.de/~dauser/research/relxill/).

    mkdir -p build/cache data
    (cd build && bash ../source/build_model.sh)
    python3 source/spectra.py
    g++ -std=c++17 -O3 -fopenmp source/trace.cpp -o build/trace
    g++ -std=c++17 -O3 -fopenmp source/render.cpp -lpng -o build/render
    build/trace build/cache 4
    build/render build/cache 4 data
    python3 source/verify.py

The large tables are external. Their SHA-256 digests identify the compressed files used for this grid.

    a41bc29ee8cd96ca94aae40e79c19d71f5c6270b43bb074e61bfc1ada2f12316  rel_table_v0.5a.fits.gz
    9961a259cf821b612edb4253d4951281169883bd8e8441b659057e9b94a5fc96  xillver-a-Ec5.fits.gz
