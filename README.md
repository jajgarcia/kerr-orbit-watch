# Kerr Motion · 4.0-test2

This Wear OS prototype uses its own application ID, org.kerrorbit.motionlab. It can coexist with Kerr Orbit 3.0.1. It does not replace the Play build, send telemetry, request permissions or include an executable. Keep the installed production face as a fallback.

## Returning from the spectrum

This APK updates the original Kerr Motion test1 package in place using the same test certificate and a higher version code (40002). The Continuous controller requests playback on both visibility and tap events. The other motion modes, image resources and view order are unchanged.

On the watch, select Continuous and tap from the disk to the spectrum. Wait three seconds, return to the disk and watch for at least five seconds without lowering your wrist. Repeat a few times. Try both RELXILL and XILLVER, then enable three-view cycling and repeat. The animation can restart from its first frame. The goal is sustained movement after each return. The event-model regression test checks the requested playback triggers. Only a device test can confirm how the renderer handles them.

## Watch test

1. Open the downloaded APK through Wear Installer 2 on your phone and target the Watch5 Pro. In the gallery select **Kerr Motion**. You can return to **Kerr Orbit** at any time.
2. Open Customize → Gas motion. Start with **On wake · 3 seconds**. Check raising the wrist from a dark screen and separately from the always-on display. Wear OS starts the animation when the element becomes visible. Whether a particular Samsung transition retriggers it needs hardware confirmation.
3. Wait for a sharp still. Tap the center to show the spectrum and again to return. Test the lower RELXILL/XILLVER switch. With three-view cycling enabled the center steps through the disk and both spectra. The model label appears below the graph and the parameter line describes the selected disk.
4. Try **Off** and **Continuous while active**. Confirm that the always-on view stays static and that changing the angle, spin and parameter visibility works. The continuous option is designed to repeat for as long as the active disk is visible.
5. For battery testing, compare Off and On wake on the same watch for matched intervals on similar days. Keep brightness, always-on setting, radio use and activity similar. Log elapsed hours, start and end charge, wake frequency, delayed first frames and any missed taps. Repeat in reverse order. Compare percentage points lost per hour. Run Continuous separately. Switch back to the original face if necessary.

## Implementation

The source includes the display assets, renderer, existing spectra and tests. Gas patterns are advected in the original Kerr disk coordinates with a display angular rate of 8/(r^1.5 + a*) per second. Two time offsets blend smoothly to close a 1.5-second loop. A fixed thin-disk transfer map and stationary glow preserve the shadow and beaming pattern. This illustrates differential motion. There is no physical clock calibration, time-dependent illumination or changing spectral model. The 18 frames at 12 fps have a 216 × 120 pixel canvas with a transparent date strip. Two passes target three seconds, then the face requests the 438 × 243 still. The active and ambient memory numbers are validator estimates. Tests do not measure watch battery use or substitute for a physical watch. See Tests for the actual output.

## Rebuild

Run from this directory on a machine with Android Build Tools 36, an API 36 platform, Java 21, Python 3 and Pillow with WebP support. Set BUILD_TOOLS, ANDROID_JAR and optionally WFF_VALIDATOR to absolute paths. Run `bash Source/apk.sh`. Use Android apksigner with your own test key. Signing keys are excluded. A rebuild signed with a different key requires removing only the earlier Kerr Motion prototype before installing it. To check the result use `python3 Source/check.py path-to.apk` and `java -jar memory-footprint.jar --watch-face path-to.apk`.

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
