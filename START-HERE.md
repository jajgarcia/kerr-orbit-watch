# Kerr Orbit · Google Play release candidate

This kit contains a Wear OS watch face for testing, its source, model data, draft store listing and an unsigned Android App Bundle. It has not been submitted to Google Play. The zip and bundle are publishing files. Once a release is available through Play, use its listing to install the face on the watch.

## Start on your phone

Open [Play Console](https://play.google.com/console/) using your personal Google account. If you have access to a publisher account, check that it belongs to you and that you have permission to use it. Check any other likely accounts before registering. A new personal registration has a one-time US$25 fee and requires identity, contact and Android device verification. Review the public information in the account form carefully. Google publishes the legal name, country and developer email for personal accounts. Monetization also makes the full address public. Regional requirements may add information.

## Choose a route to public release

- For a new personal account, set up a **closed test** for Wear OS. Personal accounts created after November 13, 2023 need at least 12 testers continuously opted in for the preceding 14 days before applying for production access. Invite a few extra people with compatible watches to allow for dropouts. Keep the test active, collect real feedback and answer the production access questions accurately. Time alone does not guarantee approval. An internal test does not count toward this rule.
- If the console allows production for this app, complete a short device check on a test track before submitting for public review. Public availability starts after any required approvals and rollout, in the countries selected.

## Sign on a Mac

The first signed upload establishes the upload certificate. Keep that key for subsequent releases. No private key or password is in this kit.

1. Extract the entire zip. Use a Mac with a full JDK 17 or newer, or Android Studio with the bundled JDK. The signed bundle is created locally. No Android SDK is needed to sign the included bundle.
2. Open Terminal, type `cd ` with a trailing space, drag the extracted KerrOrbit-3.0-Play folder into Terminal and press Return.
3. Run `bash Sign-on-Mac.command`. On the first release only, type `CREATE` to make a private upload key. Choose a new strong password when the Java tools ask. Keep the password in a password manager. The helper checks the unsigned bundle against its included checksum and only writes a signed bundle after signature verification.
4. Securely back up `~/.kerr-orbit/play-upload.p12` separately from its password. Neither should be sent in chat, uploaded to Play or shared with testers. If an upload key already exists for this app, use it instead of making another.
5. For the Wear OS release, upload **KerrOrbit-3.0.0-play.aab** from the top folder. Leave Play App Signing enabled with a Google-generated app signing key for this new package.

If you prefer Android Studio, use its signing tools and your own upload keystore. The compiled input is `Bundle/KerrOrbit-unsigned.aab`. A signing certificate warning about a self-signed upload key can be expected. Do not proceed if verification fails.

## Prepare Play Console

1. Create an app named **Kerr Orbit** under your personal developer account. Decide whether to charge before offering it for free. Google does not let a free listing change to a paid download later. The kit has no billing, advertising or analytics.
2. Set up the store listing with the copy and assets in `Store`. Use the appropriate watch face category and tags. Wear OS images are square, unframed renders from the same resources as the app. Verify them against actual hardware before going public.
3. Review the privacy statement in `Store/privacy.html`. Publish it at an accessible public HTTPS URL without sign-in, verify the listed support contact and enter that page URL in Play Console. The watch face includes privacy text in Customize. Do not paste a local path as a policy URL.
4. Complete the Play Console declarations accurately, including Data safety, content rating, app access, ads, target audience and applicable regional declarations. The package has no code, requested permissions, account requirement, network access or third-party SDK. Watch data is used locally. Confirm permissions to distribute the assets, scientific outputs and model names. No affiliation or endorsement is claimed.
5. In **Test and release → Advanced settings → Form factors**, add **Wear OS**. Create a Wear OS release on your chosen test track, upload the signed bundle and supply the requested watch screenshots. Opt into Wear OS distribution and review any terms and errors in the console.
6. Put your own watch Google account and consenting testers on the closed test list. Roll out the test and share the opt-in link once available. The invitation email alone does not enroll a tester. Each person must opt in with the invited account.
7. Open the test's Play listing on your phone, select the compatible watch in the device selector and tap Install. After installation, find Kerr Orbit in the watch face picker or Galaxy Wearable. Repeat for another compatible watch. No ADB pairing is involved. Future eligible releases are delivered by Google Play. Enable Play auto-updates on the watch if desired.
8. Review the tests below, record feedback and fix any issues. Once eligible, apply for production access if required, then select the Wear OS production track, choose the countries and submit the verified release for review. A Play listing does not guarantee a featured position in Samsung's gallery.

## First wrist test

| Action | Expected result |
| --- | --- |
| Select Kerr Orbit on a Watch8 Classic and a compatible Watch5 Pro | The older sideloaded watch face can remain installed. The new disk view shows time and date. |
| Tap the center, then the model switch at the bottom | The chart replaces the disk. RELXILL and XILLVER alternate without switching back to the disk. A second center tap restores the date and disk. |
| If the taps interfere | Enable **Cycle all views with one tap** under Customize. The single control goes from disk to RELXILL to XILLVER and back. Record the watch and software version before public release. |
| Set inclination to follow time | Midnight to 08:59 uses 30°. At 09:00, noon, 15:00 and 18:00 it moves to 40°, 50°, 60° and 75°. |
| Set spin to follow watch battery | The bands starting at 0%, 20%, 40%, 60% and 80% select 0, 0.25, 0.5, 0.75 and 0.998. Confirm the switch at boundaries and while charging. |
| Fix inclination or spin and change the other | The disk and RELXILL spectrum follow the selected pair. XILLVER depends on inclination alone. The image selection may reset to its first view when parameters change or the face reloads. |
| Hide parameters, check both time formats and allow the display to dim | The readout disappears and time follows device settings. The always-on view is dim. Check legibility, clipping and behavior on wake. |
| Turn on Read privacy policy in Customize | The policy replaces the active diagram. Turn the setting off to return to the normal display. |

## Build and verification

- Package `org.kerrorbit.wear`, version 3.0.0, version code 30001, minimum API 33 and target API 36. Watch Face Format 1. This is a new application ID for the Play release. Play Console must confirm availability. Keep it and increment the version code for updates.
- The XML passed Google's WFF validator. Bundletool validated the bundle and generated a universal APK for testing. APK signature and alignment checks passed with a disposable test key. Sign the delivered unsigned bundle with your own key for Play. Signing was tested in Linux with a JDK, outside macOS.
- Google's memory estimator reported 32,793,416 bytes active and 896,516 bytes ambient. The local preview estimated about 3.23% maximum lit intensity in 144 samples over a day for one sample date. A device check is still needed. See `Review` for measurements.
- Run `python3 Source/check.py` to verify resource dimensions and the 29,088 hour, battery and manual selection combinations. This checks the XML logic and resource references. It cannot verify Wear OS tap dispatch, the editor, Play approval, battery consumption or on-device rendering.
- To rebuild the current resources, set BUILD_TOOLS to an Android SDK build-tools directory, ANDROID_JAR to the API 36 platform jar and BUNDLETOOL to a bundletool-all jar, all as absolute paths. Optionally set WFF_VALIDATOR to Google's validator jar. Run `bash Source/build.sh` with JDK, Python 3, zip and unzip installed. After deliberate source changes update the manifest version, regenerate the unsigned bundle, validate it and refresh its checksum with `shasum -a 256 Bundle/KerrOrbit-unsigned.aab > Bundle/SHA256SUMS`.
- To regenerate the graphical assets first, use Node.js 24 with Playwright and sharp installed, set CHROMIUM to the Chromium executable and run `node Source/render.cjs`. Source images, scientific parameters and model provenance are under `Science`. The Space Grotesk font license is included under `Source/res/raw`.

## Official references

- [Registration](https://support.google.com/googleplay/android-developer/answer/6112435?hl=en) and [public profile information](https://support.google.com/googleplay/android-developer/answer/13628312?hl=en)
- [Testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en) and [tester enrollment](https://support.google.com/googleplay/android-developer/answer/9845334?hl=en)
- [Publish a watch face](https://support.google.com/googleplay/android-developer/answer/13560201?hl=en) and [Wear OS quality](https://developer.android.com/develop/adaptive-apps/quality-guidelines/wear-app-quality)
- [Signing](https://support.google.com/googleplay/android-developer/answer/9842756?hl=en), [pricing](https://support.google.com/googleplay/android-developer/answer/6334373?hl=en) and [privacy](https://support.google.com/googleplay/android-developer/answer/10144311?hl=en)
