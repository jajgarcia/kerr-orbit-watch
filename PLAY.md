# Kerr Motion Edge | Google Play release plan

27 December 2026 · Approved visual baseline 4.0-test5 · **Hold production until hardware and upgrade testing pass.**

## 1. Choose the update path

I recommend updating the existing Kerr Orbit Wear OS listing if Motion is to replace the previous face. Keep Test 5 intact as a separate reference build. Confirm the actual listing, highest version code across all tracks, upload certificate and tester access in Play Console before packaging. This repository does not establish the current Console state.

| Build | Application ID | Version code | Use |
| --- | --- | ---: | --- |
| [Kerr Orbit 3.0.1](https://github.com/jajgarcia/kerr-orbit-watch/blob/528c75c8c9b326d9795325492e4010071351cb9a/Source/AndroidManifest.xml) | org.kerrorbit.wear | 30002 | Previous Play build in source history |
| [Edge Test 5](Source/AndroidManifest.xml) | org.kerrorbit.motionlab.edge | 40005 | Separately installed, test-signed APK |
| Proposed 4.0.0 | org.kerrorbit.wear | 40006 if unused and above every prior code | Signed Android App Bundle for the existing listing |

The Edge APK cannot update the earlier package. If both faces must stay independently installable from Play, choose a separate listing with its own permanent ID and release key arrangements. Decide before the first upload. Avoid promising an in-place upgrade from a sideloaded test certificate.

## 2. Run the device check

Record watch model, Wear OS and One UI versions, display timeout, always-on status, test duration, starting and ending charge and failures. Start with the approved APK on the Galaxy Watch. Repeat on the Play-installed candidate, including a smaller round display or emulator. Use a built-in face as a fallback.

| Action | Pass condition |
| --- | --- |
| Set Continuous and keep the screen active for at least 30 seconds. Repeat 10 disk → spectrum → disk trips with pauses longer than 3 seconds. | Gas still moves on every return. No flash, blank dial, frozen gas or time-only screen. |
| Tap below the model label in two-view mode. Toggle the parameter line and repeat. Enable three-view cycling. | Lower strip changes RELXILL/XILLVER. Center cycles disk → RELXILL → XILLVER → disk. The date returns. |
| Try Off, On wake and Continuous. Sleep and wake 10 times, with always-on enabled and disabled. | Off stays still. Wake moves for about 3 seconds, then settles. Ambient shows a static clock and date. Continuous resumes on wake. |
| Check fixed 20°, 55° and 87°, battery and time automation, 12/24-hour clock, editor preview, policy screen and reboot. | No overlap at the date, model label, parameters or edges. Saved choices persist. Verify 09:00, noon, 15:00 and 18:00 changes and charge bands at 20/40/60/80%. |
| Compare similar days on Off, On wake and Continuous at matched brightness, activity and always-on settings. | Record percentage points per hour and any heat or lag. Keep On wake as default. Investigate any abnormal drain before rollout. |

Watch for accidental preselection by the lower strip on the disk. Check that testers discover the strip below the label. If taps are confusing, revise the guidance or control before release. Browser motion and offline compositing cannot certify Samsung playback.

## 3. Prepare the release build

- Branch from the approved source. Change the manifest only on the release branch. Retain the standalone watch feature, no-code configuration and WFF declaration. Target API 36 currently clears the Wear OS API 35 submission floor. Recheck at upload.
- Remove the Test 5 label in Source/face.py and regenerate resources. Align the listing, watch picker name, policy graphic and accessible text. Check how existing saved configuration IDs map to the new options, especially the changed inclination grid.
- Generate a release AAB using the Android App Bundle workflow with AAPT2 proto resources or the Android Gradle plugin. Source/apk.sh produces an unsigned APK for checks only. Sign the AAB locally with the registered upload key, outside Git. Validate the bundle with bundletool. Check a generated APK with the WFF validator, memory tool and the tests in MOTION.md. Verify the delivered split or standalone build on Play.
- Refresh the Wear OS listing. Capture clean square watch-only screenshots at 438 × 438 or higher of the disk, both models and always-on view. Exclude bezels, banners and the simulator controls. Explain that motion is illustrative, with battery and time selecting precomputed settings. Verify distribution rights and attribution for the models, plots, graphics and bundled font.
- Review the privacy policy in the face and at an active public URL. Keep the developer identity, contact and data practices consistent with Data safety. Confirm no collection or sharing on the final build. Check content rating, audience, ads declaration, app access instructions, countries, pricing and Wear OS availability.

## 4. Test and promote

1. Use the Wear OS internal test track. Install 3.0.1 from Play on a tester device first, customize it, then update via Play. Confirm that selection and settings survive or document intentional resets. Test a clean install on a second device. Verify Play App Signing and review all Console warnings.
2. Promote the same bundle to the existing closed test if available. Collect real tester feedback on the table above. For personal accounts created after 13 November 2023 that still require production access, keep at least 12 testers continuously opted in for 14 days, then apply with evidence of use, feedback and changes. Confirm eligibility in Console.
3. After approval, use a staged update if available. Stop expansion on black screens, frozen playback, excessive drain or upgrade failures. Preserve the previous source and prepare any recovery build with a higher version code. First production launches may not offer staged rollout.

**Suggested release notes**  
Explore an animated black hole disk and compare two X-ray reflection spectra. Choose motion on wake, continuous motion or a still disk. Follow local time and battery level or set the viewing angle and spin yourself. Always-on mode keeps the time and date visible.

## Official references

[Watch face distribution](https://support.google.com/googleplay/android-developer/answer/13560201) · [App updates](https://developer.android.com/google/play/app-updates) · [Wear OS packaging](https://developer.android.com/training/wearables/packaging) · [Target API levels](https://support.google.com/googleplay/android-developer/answer/11926878) · [WFF memory](https://developer.android.com/training/wearables/wff/memory-usage) · [Store assets](https://support.google.com/googleplay/android-developer/answer/9866151) · [User data](https://support.google.com/googleplay/android-developer/answer/10144311) · [Testing eligibility](https://support.google.com/googleplay/android-developer/answer/14151465)
