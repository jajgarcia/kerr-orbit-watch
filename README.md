# Kerr Motion Edge for Wear OS

[Try the watch](https://jajgarcia.github.io/kerr-orbit/watch/) · [Interactive prototype](https://jajgarcia.github.io/kerr-orbit/watch/classic/) · [First preview](https://jajgarcia.github.io/kerr-orbit/watch/original/) · [Astrophysics lab](https://jajgarcia.github.io/kerr-orbit/)

Kerr Orbit pairs a black hole image with its X-ray reflection spectrum. Tap the center to change views. In automatic mode the time of day selects inclination and the battery level selects spin.

This release branch prepares **Kerr Motion Edge 4.0.0** for the existing Kerr Orbit Play listing. The approved Test 5 snapshot remains on main. The new grid covers 20°, 35°, 55°, 72° and 87°. Choose Off, three seconds on wake or continuous active motion. In two-view mode, tap below the model label to change spectra. In three-view mode, tap the center to cycle through all views.

[Install and build](MOTION.md) · [Browser simulator](Preview/README.md) · [Science](Science/README.md) · [Verification](Tests/TEST5.md) · [Google Play release plan](PLAY.md)

The archived Edge Test 5 APK uses a separate application ID from Kerr Orbit 3.0.1. The release candidate restores `org.kerrorbit.wear`; confirm code 40006 in Play Console before uploading a signed bundle. Build with `bash Source/build.sh`. APKs, AABs and signing credentials stay outside Git. The browser repeats the animation independently of Wear OS.

## Version history

These commits import saved snapshots in development order. Their Git dates record the import. Choose any row to browse that version of the project.

| Snapshot | What changed |
| --- | --- |
| [First mock-up](https://github.com/jajgarcia/kerr-orbit-watch/tree/8440ed56007b5fd19f9f460fdf98b3fa56562370) | Self-contained browser preview of the disk, spectrum and always-on face. |
| [1.0](https://github.com/jajgarcia/kerr-orbit-watch/tree/3100946aec4bf2ff0b90d5fba8f8ea8fac0ce1de) | Original watch app with a tap to switch between the disk and spectrum. |
| [1.1](https://github.com/jajgarcia/kerr-orbit-watch/tree/d0bbc87a5d28c40dcde044cdd127221a0b6d8a01) | Global date toggle, initially off. |
| [1.2](https://github.com/jajgarcia/kerr-orbit-watch/tree/8cbba5daac96b9e88a8b7cb6ce93f5e0c1d7e225) | Keep the date on the disk. Simplify the spectrum and retain its energy axis. |
| [Lab 2.0](https://github.com/jajgarcia/kerr-orbit-watch/tree/84a58e74d698c077d228d82382dc537b185c2aae) | Explore three inclinations and two spins with paired spectra. |
| [5 × 5 grid](https://github.com/jajgarcia/kerr-orbit-watch/tree/5cfb830d6bfc143bab01a2d01ca975ad06ce6755) | Model data for the automatic settings. This intermediate snapshot retains the 2.0 watch source. |
| [3.0.0](https://github.com/jajgarcia/kerr-orbit-watch/tree/8cdb787c2d7f6e536b62b2adb42a66a4de2f8d4e) | Google Play build with time, battery, model selection and tap modes. |
| [3.0.1](https://github.com/jajgarcia/kerr-orbit-watch/tree/528c75c8c9b326d9795325492e4010071351cb9a) | Restore option icons and parameter visibility controls. |
| [4.0 Test 1](https://github.com/jajgarcia/kerr-orbit-watch/tree/2ed4904f77977c1d0701eda4ff2e5121fc8d3b9d) | Add an animated accretion disk. Continuous playback could stop after a round trip to the spectrum. |
| [4.0 Test 2](https://github.com/jajgarcia/kerr-orbit-watch/tree/6b599833edd17bacd3010815d4f4f9b03c9dbd37) | Try a tap-triggered restart. A blackout and a time-only screen were reported during testing. |
| [4.0 Test 3](https://github.com/jajgarcia/kerr-orbit-watch/tree/9cc080a57535e14066653392e576303e8c183579) | Move spectrum selection to an independent static overlay. Initial watch feedback was positive. |
| [4.0 Test 5](MOTION.md) | Includes the Test 4 Edge grid, preserves the approved disk and chart offsets and repairs continuous playback in the web simulator. |

## Build and test

The watch definition lives in [Source](Source). Android package names and version codes are in each snapshot’s manifest. The Watch Face Format resources include ready-to-use disk and spectrum assets. [Tests](Tests) holds the archived checks. The preview is a browser simulation. Its timing and power use do not establish watch performance.

The archived readmes describe the original distribution kits. Compiled APKs, app bundles, signing credentials and standalone 2.0 preview images are excluded from this source history. [Archive checksums](ARCHIVES.sha256) identify the original inputs. Keep signing keys outside Git.

[4.0.0 candidate verification](Tests/RELEASE-4.0.0.md) · No release has been uploaded to Google Play.
