# Kerr Motion · 4.0-test3

This Wear OS prototype uses its own application ID, org.kerrorbit.motionlab. It can coexist with Kerr Orbit 3.0.1. It does not replace the Play build, send telemetry, request permissions or include an executable. Keep the installed production face as a fallback.

## Switching views

Test 3 updates the earlier Kerr Motion prototypes in place with version code 40003 and the same certificate. The Customize panel now says **Gas motion · Test 3**. The disk player starts on visibility only. Tapping changes a static overlay, with a separate mask for the model selector in the two-view mode. Continuous playback can keep running behind the spectrum while the watch is awake. Power consumption and Samsung renderer behavior need device testing.

## Short watch test

1. Start with a responsive watch and a built-in Samsung face. In My Files, extract the watch ZIP. From Wear Installer 2 on the phone, select the extracted APK under Custom APK and install it on the watch.
2. Open Kerr Motion in Customize. Set **Gas motion · Test 3** to **Off** and save. With three-view cycling disabled, tap the center once and leave the spectrum on screen for a couple of seconds. Tap again to return. If you see a blackout, a time-only display while awake or severe lag, switch to a built-in face from Galaxy Wearable and stop.
3. If the first test was smooth, try **Continuous while active** for one round trip. Check that the disk moves on return. Switch back to **On wake · 3 seconds** or **Off** for normal use.
4. The lower switch selects RELXILL or XILLVER. Optional three-view cycling steps through the disk and both spectra with center taps.

The offline simulation in Source/return_check.py checks layer coverage at two animation frames for each geometry. It cannot test the Samsung renderer, touch handling or battery life. See Tests/replay.txt.

## Implementation

The source includes the display assets, renderer, existing spectra and tests. Gas patterns are advected in the original Kerr disk coordinates with a display angular rate of 8/(r^1.5 + a*) per second. Two time offsets blend smoothly to close a 1.5-second loop. A fixed thin-disk transfer map and stationary glow preserve the shadow and beaming pattern. This illustrates differential motion. There is no physical clock calibration, time-dependent illumination or changing spectral model. The 18 frames at 12 fps have a 216 × 120 pixel canvas with a transparent date strip. Two passes target three seconds, then the face requests the 438 × 243 still. The active and ambient memory numbers are validator estimates. Tests do not measure watch battery use or substitute for a physical watch. See Tests for the actual output.

## Rebuild

Run from this directory on a machine with Android Build Tools 36, an API 36 platform, Java 21, Python 3 and Pillow with WebP support. Set BUILD_TOOLS, ANDROID_JAR and optionally WFF_VALIDATOR to absolute paths. Run `bash Source/apk.sh`. Use Android apksigner with your own test key. Signing keys are excluded. A rebuild signed with a different key requires removing only the earlier Kerr Motion prototype before installing it. To check the result use `python3 Source/check.py path-to.apk` and `python3 Source/return_check.py path-to.apk` and `java -jar memory-footprint.jar --watch-face path-to.apk`.

For optional motion regeneration on Linux with libpng and OpenMP, the commands below recreate the intermediate ray cache and animation frames. About 1.5 GB of temporary space is needed. The static chart layers and controls are already included. No XSPEC session or website is required.

```sh
mkdir -p build/rays build/frames
g++ -std=c++17 -O3 -fopenmp Science/source/trace.cpp -o build/trace
g++ -std=c++17 -O3 -fopenmp Science/source/flow.cpp -lpng -o build/flow
build/trace build/rays 4
build/flow build/rays build/frames
python3 Source/encode.py build/frames
python3 Source/simulate.py
bash Source/apk.sh
```

Source/simulate.py with a positional argument writes raw 438 × 438 RGB video at 12 fps to stdout. It illustrates three configurations using the delivered animation frames and simulated time. It is not a device recording. Science/README.md covers the original Kerr Orbit base grid.
