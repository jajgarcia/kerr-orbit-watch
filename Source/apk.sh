#!/bin/bash
# Unsigned standalone test APK. Provide your own key when signing.
set -euo pipefail
cd "$(dirname "$0")"
: "${BUILD_TOOLS:?Absolute path to Android SDK Build Tools 36.0.0}"
: "${ANDROID_JAR:?Absolute path to API 36 android.jar}"
python3 face.py
if [ -n "${WFF_VALIDATOR:-}" ];then java -jar "$WFF_VALIDATOR" 1 res/raw/watchface.xml;fi
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
"$BUILD_TOOLS/aapt2" compile --dir res --no-crunch -o "$t/resources.zip"
"$BUILD_TOOLS/aapt2" link -I "$ANDROID_JAR" --manifest AndroidManifest.xml -o "$t/unsigned.apk" "$t/resources.zip" -0 ttf -0 webp -0 png -0 xml
"$BUILD_TOOLS/zipalign" -f 4 "$t/unsigned.apk" ../KerrMotion-unsigned.apk
python3 check.py ../KerrMotion-unsigned.apk
