# Test 5 verification | 27 December 2026

## Approved package

The signed APK digest matched [apk.sha256](apk.sha256). Android Build Tools 36 verified its v3 signature and four-byte alignment. Rebuilding with API 36 reproduced all 157 non-signature entries byte for byte when uncompressed. The signed archive also contains MANIFEST.MF, EDGE.SF and EDGE.RSA. No re-signing was performed.

- Google's WFF validator passed format 1. The Google memory-footprint tool passed the signed APK. [The supplied estimate](memory.txt) reports 90,886,576 active bytes and 896,516 ambient bytes. These are resource estimates, not observed runtime heap use.
- Source/check.py verified the APK resources, 450 animation frames, timestamps, seams, transparency and selection logic. Its 349,056 combinations count exhaustive input enumeration plus structural checks of the motion and tap branches.
- Source/return_check.py composited two disk frames for each of 25 geometries and both parameter settings with the actual tap overlays. Both navigation modes restored the disk and preserved the footer.
- Science/source/verify.py confirmed 25 distinct images and 30 spectra on a shared energy grid.

## Browser regression

In the previous simulator, five consecutive sampled disk crops were identical after the first pass while the continuous-play flag remained true. The same check with Test 5 returned five different crops. The preview now uses a browser-only loop count. Watch assets and controller settings are unchanged.

Playwright with Chromium 151 passed all 25 geometries, both navigation modes, model switching, parameter visibility, continuous playback beyond three seconds, wake playback into the second loop, return to still, Off, ambient and wake, seven viewport widths and both earlier previews. Run the [preview checks](../Preview/README.md) after changing any assets.

## Remaining checks

This run did not use a physical watch, a Wear OS renderer or a Play Console account. Follow the [release plan](../PLAY.md) for lifecycle, hit targets, battery and Play upgrade checks. Files elsewhere in Tests are the original Test 5 records.
