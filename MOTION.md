# Kerr Motion Edge · 4.0-test5

This standalone Wear OS test face uses org.kerrorbit.motionlab.edge and version code 40005. The application ID and signing certificate match Test 4. Install it over Test 4 with Wear Installer 2. It remains separate from Kerr Motion Test 3 and Kerr Orbit from Google Play. The package has no runtime code, network permission or telemetry.

## Layout changes

The disk moves down by 0, 0, 2, 10 and 36 pixels at 20°, 35°, 55°, 72° and 87°, respectively, on the 438-pixel design canvas. The same offsets apply to still images, wake animations and continuous playback. RELXILL plots move up 14 pixels. XILLVER plots move up 8 pixels at the three lowest angles and 14 at the other two. The model switch, tap regions, clock, parameters and date stay in their original positions. The radiative transfer data and animation frames are identical to Test 4.

## Installation and controls

1. On the phone, extract the watch ZIP with My Files. Connect Wear Installer 2 to the watch and choose Custom APK. Select Kerr-Motion-4.0-test5.apk and install. Select **Kerr Motion Edge** in the watch face picker.
2. In Customize, set Inclination to **Follow local time**, **20°**, **55°** or **87°**. Automatic selection starts at 20° at midnight and switches to 35°, 55°, 72° and 87° at 09:00, noon, 15:00 and 18:00 local time. Spin can track battery level or stay fixed. See Science/README.md for the grid.
3. With three-view cycling off, tap the center to move between the disk and spectrum. The date appears on the disk and the RELXILL/XILLVER indicator appears only on the spectrum. To change models, tap just **below** the indicator at 6 o’clock, on the parameter line or in the same space if it is hidden. The center area covers the indicator itself, so a tap on the graphic can return to the disk. The lower strip is still a touch target on the disk and can silently preselect a model. It has no effect on the disk image. The optional parameter line always describes the disk geometry. XILLVER has no spin input.
4. With **Tap to cycle 3 views** on, center taps advance from disk to RELXILL to XILLVER and back. There is no separate lower control in that mode.
5. Gas motion defaults to **On wake · 3 seconds**. Test **Off** and **Continuous while active** with the same other settings on comparable days. The continuous animation can keep running behind the spectrum while awake. Ambient mode is static. Battery consumption, touch delivery and Samsung renderer behavior need hardware testing.

## Validation

The Tests folder includes package and signature checks, the Watch Face Format validation, memory estimates, configuration checks and an offline simulation of both view sequences. Source/return_check.py checks two frames for each geometry and each parameter setting. With BUILD_TOOLS set, run `python3 Source/upgrade_check.py path-to-test4.apk path-to-test5.apk` to compare the signed packages. If you see severe lag or an unexpected black screen, switch to a built-in face from Galaxy Wearable.

## Implementation

The source includes the display assets, renderer, recalculated spectra and tests. Gas patterns are advected in the original Kerr disk coordinates with a display angular rate of 8/(r^1.5 + a*) per second. Two time offsets blend smoothly to close a 1.5-second loop. A fixed thin-disk transfer map and stationary glow preserve the shadow and beaming pattern. This illustrates differential motion. There is no physical clock calibration, time-dependent illumination or changing spectral model. The 18 frames at 12 fps have a 216 × 120 pixel canvas with a transparent date strip. Two passes target three seconds, then the face requests the 438 × 243 still. The active and ambient memory numbers are validator estimates. Tests do not measure watch battery use or substitute for a physical watch. See Tests for the actual output.

## Rebuild

Run from this directory on a machine with Android Build Tools 36, an API 36 platform, Java 21, Python 3 and Pillow with WebP support. Set BUILD_TOOLS, ANDROID_JAR and optionally WFF_VALIDATOR to absolute paths. Run `bash Source/apk.sh`. Use Android apksigner with your own test key. Signing keys are excluded. A rebuild signed with another key requires a new package ID or removal of the earlier Edge test with the same ID. To check the result use `python3 Source/check.py path-to.apk` and `python3 Source/return_check.py path-to.apk` and `java -jar memory-footprint.jar --watch-face path-to.apk`.

For optional motion regeneration on Linux with libpng and OpenMP, the commands below recreate the intermediate ray cache and animation frames. About 1.5 GB of temporary space is needed. The static chart layers and controls are already included. No XSPEC session or website is required.

```sh
mkdir -p build/rays build/frames
g++ -std=c++17 -O3 -fopenmp Science/source/trace.cpp -o build/trace
g++ -std=c++17 -O3 -fopenmp Science/source/flow.cpp -lpng -o build/flow
build/trace build/rays 4
build/flow build/rays build/frames
python3 Source/encode.py build/frames
python3 Source/windows.py
python3 Source/simulate.py
bash Source/apk.sh
```

Source/simulate.py with a positional argument writes raw 438 × 438 RGB video at 12 fps to stdout. It illustrates three configurations using the delivered animation frames and simulated time. It is not a device recording. Science/README.md covers the model inputs. To regenerate charts and numeric editor icons, install Node.js with Playwright, Chromium, Sharp and DejaVu Sans. Run `node Source/render.cjs` and `node Source/editor.cjs` before packaging. Set CHROMIUM to a browser executable if needed. The existing controls, font and dial graphics are included.
