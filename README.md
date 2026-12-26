# Kerr Orbit 3.0.1 · 30002

This is a source snapshot for the Wear OS closed test. The Mac signing kit contains the unsigned bundle. No signing key is included. Hardware verification is pending.

The seven list choices have explicit icons. A single top-level Show parameters option selects full or physically cropped resources. Watch Face Format conditions select the model assets and tap behavior based on the other settings. Existing configuration IDs, defaults, and values are preserved. The view labeled XILLVER depends only on inclination. Check the center tap and lower toggle on device.

To rebuild with JDK 21, Python 3, zip and unzip installed, set BUILD_TOOLS to the Android 36 build-tools directory, ANDROID_JAR to the API 36 android.jar, BUNDLETOOL to bundletool-all.jar and WFF_VALIDATOR to the WFF validator jar. Use absolute paths. Run `bash Source/build.sh` and `python3 Source/check.py` from this folder. This snapshot includes the resources. After changing the art, regenerate via `node Source/render.cjs` (Playwright Chromium, Sharp and the included data, Store/Wear and Review directories required), then `node Source/editor.cjs` (Sharp, DejaVu Sans). Use `node Source/checkpixels.cjs` to compare the clean layers to the originals. The preview shows the seven icons and excerpts of the three tap views. It is a guide, not a Samsung screenshot.

The validation log and memory results are under Review. The local QA signature used an ephemeral key only for generating a test APK. No production signing was performed. Future versions need a higher version code and a signer configured for the new bundle checksum.
