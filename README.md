# Kerr Orbit Lab 2.0

This is a separate Wear OS face for testing alongside Kerr Orbit 1.2. The included KerrOrbit-Lab-2.0.apk is signed, uses Watch Face Format 1 and targets watches running Wear OS 4 or newer. Its Android package is org.kerrorbit.watchface.lab. It has no executable app code, network calls or requested permissions. I verified the resources, signature and format and tested all six pairs in the browser. The watch editor and touch behavior still need to be exercised on physical hardware.

## Install and use

1. Download the APK to your Android phone and leave it in Downloads. If you use this archive, unzip it first.
2. Connect the phone and watch to the same trusted Wi-Fi network. In Developer options on the watch, enable ADB debugging and Wireless debugging. Pair each watch separately the first time. The Wear Installer 2 guide is at https://freepoc.org/wear-installer-2-help-page/.
3. Use the current IP and port on the main Wireless debugging screen in Wear Installer 2. Choose Custom APK, pick KerrOrbit-Lab-2.0.apk, and tap Install. Turn off both debugging options afterwards.
4. Long-press the current dial, tap Add watch face and choose Kerr Orbit Lab. Long-press the new dial and tap Customize. Select inclination, spin and whether to show the parameters on the spectrum. Defaults are 75°, 0.998 and on.
5. Tap the awake dial to switch between the disk and its spectrum. The original black-hole dial with the date remains available separately through Kerr Orbit. The Lab face uses the original simple, shared ambient artwork with the date.

Interactive preview and download
https://kerr-orbit-watch8.jajgarcia.chatgpt.site/v2.html

Original 1.2
https://kerr-orbit-watch8.jajgarcia.chatgpt.site/#watch

## Scientific method

The six pairs cover inclinations of 30°, 60° and 75° from the rotation axis at a* = 0 and +0.998. Within each pair, the image and spectrum use the same spin, inclination, inner and outer radii, and radial emissivity index of 3. The emitting region extends from the prograde ISCO (6 or 1.236970655 gravitational radii) to 400. Each pair was computed offline.

### Spectra

I evaluated the standard RELXILL 2.10.1 additive model through its generated lmodrelxill C interface, using the published relativity and XILLVER tables. The Linux build uses the original model source with local C++ type aliases and a CFITSIO include alias. No XSPEC session or observational response was used. The model contains the primary continuum plus reflection, with the upstream default normalization and unit external amplitude.

All calculations use Index1 = Index2 = 3, Rbr = 15, Rin = −1 (ISCO), Rout = 400, z = 0, Γ = 2, log ξ = 3.1, A_Fe = 1, Ecut = 300 keV and refl_frac = 3. The boundaries of the 2,000 bins come from the 0.1–1,000 keV reference case. Source/Science/data contains the 1,000 bins with midpoints in 1–100 keV for each setting. The second column is E² times the integrated model photons in each bin divided by the bin width. The third column is peak-normalized for the small decorative glyph.

All charts use the same logarithmic energy and linear vertical scales. The displayed vertical range is approximately 4.5–12.5 in the model units of the second column. The peak markers identify local maxima of the total curve in the 5.5–8.9 and 15–40 keV windows. These are visual guides, particularly at high inclination where the iron complex is broad and blended. They do not measure a physical line centroid.

For a* = 0.998, i = 30°, the maximum absolute fractional difference from the upstream test FITS in the displayed band was 8.41 × 10⁻⁷ or less. See Checks/model.log for the six evaluations.

### Ray tracing and display

Source/Science/kerr.hpp, trace.cpp and render.cpp implement backward Kerr null-geodesic tracing from infinity. Screen coordinates give λ = −α sin i and η = β² + (α² − a²) cos² i. An RK4 stepper in Mino time advances inverse radius, polar motion and a separate dragging phase. Cubic interpolation finds the first optically thick equatorial intersection in the emitting annulus. A ray that crosses the plane inside the ISCO can still hit the disk on a later pass. Captured and escaping rays without an emitting intersection are dark.

The projected image uses a prograde circular emitter, g = 1/[uᵗ(1 − Ωλ)] and a bolometric brightness proxy proportional to g⁴ r⁻³. A fixed filament texture, golden color mapping, glow and edge mask give the dial its finish. The dial is a stylized bolometric illustration. It does not map the local XILLVER spectrum pixel by pixel. The camera stays at 10.4 dial pixels per gravitational radius at every inclination and spin, with a fixed six-degree roll. Sixteen samples per pixel are combined for the 438 × 438 logical dial. The texture is a display choice, not a fluid simulation.

Checks/rays.log reports a half-step convergence test at 9,460 screen positions per view. All sampled rays agreed on capture, escape or the order of the visible disk crossing. The tracer also checks the Schwarzschild critical impact parameter √27 and both ISCO radii. Repeating these internal checks does not constitute independent scientific validation.

## Rebuild

The pre-rendered assets are sufficient to build the APK. No large tables are needed on a watch.

From Source, use a JDK, Android SDK 35 and Build Tools 35.0.0. Set ANDROID_HOME if needed. Run bash build.sh and then python3 verify.py build/KerrOrbit.apk. The build script creates your personal signing key on first use. The signing key for the supplied APK is private and excluded. To install a self-signed fork alongside Lab, change the manifest package first.

For the optional science workflow, from Source on a Linux system with g++, OpenMP, libpng, CFITSIO 10, FFTW3 and their development headers, use the following commands. Use separate scratch directories for generated files.

    mkdir -p build/traces build/model
    g++ -std=c++17 -O3 -fopenmp Science/trace.cpp -o build/trace
    g++ -std=c++17 -O3 -fopenmp Science/render.cpp -lpng -o build/render
    build/trace build/traces 4
    build/render build/traces 4 res/drawable-nodpi

To recalculate spectra, use a fresh copy of the pinned RELXILL source and uncompressed tables in a separate directory. The model build generates files inside the source copy. Install Python 3, NumPy and Astropy. Set RELXILL_SRC and RELXILL_TABLE_PATH to absolute paths.

    (cd build/model && bash ../../Science/build_model.sh)
    python3 Science/evaluate.py build/model/liborbit_rel.so "$RELXILL_SRC/test/refdata/refdata_localModels/relxill/relxill_defparam_refdat_0001.fits"

To redraw the charts and picker preview from the prepared assets, install Node.js, Playwright and Chromium. The CHROMIUM environment variable can specify the browser executable.

    mkdir -p build
    npm install --no-save playwright
    npx playwright install chromium
    node Science/dials.cjs
    node Science/previews.cjs

## Inputs and references

RELXILL source snapshot and its reference data
https://github.com/thdauser/relxill/tree/b7376f3fa13430d91bf903f1766b534c5294afc8

Tables and scientific references
https://www.sternwarte.uni-erlangen.de/~dauser/research/relxill/

Compressed input SHA-256 digests

    a41bc29ee8cd96ca94aae40e79c19d71f5c6270b43bb074e61bfc1ada2f12316  rel_table_v0.5a.fits.gz
    9961a259cf821b612edb4253d4951281169883bd8e8441b659057e9b94a5fc96  xillver-a-Ec5.fits.gz

García et al. (2014), ApJ 782, 76, https://arxiv.org/abs/1312.3231
Dauser et al. (2016), A&A 590, A76, https://arxiv.org/abs/1601.03771
Gralla & Lupsasca (2020), https://arxiv.org/abs/1910.12881
Space Grotesk Bold is packaged under the SIL Open Font License in Source/res/raw/ofl.txt.
The upstream RELXILL implementation and large model tables are external inputs. This kit includes the six evaluated outputs and the custom build, rendering and validation code.
