# Kerr Motion Edge 4.0.0 candidate (not published)

Build from approved Test 5; package org.kerrorbit.wear, version 4.0.0, code 40006 subject to Play Console confirmation. The watch picker name remains Kerr Motion Edge. The only resource difference from Test 5 is removing the test suffix of the Gas motion label; all XML and asset bytes were compared. The release build uses WFF 1, minimum API 33 and target API 36, with no executable code and no permissions.

AAPT2 and bundletool 1.18.3 built and validated an unsigned AAB. Google WFF validator passed format 1. A universal APK generated from the AAB with a disposable local key passed the official memory evaluator (90,886,576 active bytes and 896,516 ambient bytes), integrity and all 450 animation-frame checks, 349,056 logical configuration checks, and offline simulations of both navigation modes. These are not hardware or battery measurements.

Verify the upload key and unused version code in Play Console. Sign locally, then test the actual Play upgrade and clean install. Fixed inclination slots map 30°→20°, 60°→55°, 75°→87°; other existing editor IDs remain unchanged. No actual upgrade or production rollout is claimed. Source/store_preview.py generates resource-based previews, not device captures.
