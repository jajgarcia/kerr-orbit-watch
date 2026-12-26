#!/bin/bash
# Build a personal, resource-only Wear OS watch face with the Android SDK.
set -euo pipefail
cd "$(dirname "$0")"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-$HOME/Library/Android/sdk}}"
bt="${BUILD_TOOLS:-$sdk/build-tools/35.0.0}"
platform="${ANDROID_JAR:-$sdk/platforms/android-35/android.jar}"
dest="${OUT_DIR:-$PWD/build}"
keystore="${SIGNING_KEY:-$HOME/.kerrorbit/personal.p12}"
mkdir -p "$dest"
if [[ ! -x "$bt/aapt2" || ! -f "$platform" ]]; then
    echo "Set BUILD_TOOLS and ANDROID_JAR to your installed Android SDK files." >&2
    exit 1
fi
if [[ ! -e "$keystore" ]]; then
    echo "Create a signing key and keep it for future updates."
    mkdir -p "$(dirname "$keystore")"
    (umask 077; keytool -genkeypair -storetype PKCS12 -keystore "$keystore" -alias orbit -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Kerr Orbit Personal")
fi
"$bt/aapt2" compile --dir res -o "$dest/res.zip" --no-crunch
"$bt/aapt2" link -I "$platform" --manifest AndroidManifest.xml -o "$dest/unsigned.apk" "$dest/res.zip" -0 ttf -0 png -0 xml
"$bt/zipalign" -f 4 "$dest/unsigned.apk" "$dest/aligned.apk"
set --
if [[ -n "${KERR_SIGN_PASS:-}" ]]; then
    set -- --ks-pass env:KERR_SIGN_PASS
fi
"$bt/apksigner" sign --ks "$keystore" --ks-key-alias orbit "$@" --v4-signing-enabled false --out "$dest/KerrOrbit.apk" "$dest/aligned.apk"
"$bt/apksigner" verify --verbose --print-certs "$dest/KerrOrbit.apk"
"$bt/zipalign" -c 4 "$dest/KerrOrbit.apk"
