#!/bin/bash
# Build the code-free Wear OS app bundle with SDK tools and bundletool.
set -euo pipefail
cd "$(dirname "$0")"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-$HOME/Library/Android/sdk}}"
bt="${BUILD_TOOLS:-$sdk/build-tools/36.0.0}"
platform="${ANDROID_JAR:-$sdk/platforms/android-36/android.jar}"
: "${BUNDLETOOL:?Set BUNDLETOOL to the full path of the bundletool-all jar}"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/module/manifest" ../Bundle
python3 face.py
if [[ -n "${WFF_VALIDATOR:-}" ]];then java -jar "$WFF_VALIDATOR" 1 res/raw/watchface.xml;fi
"$bt/aapt2" compile --dir res --no-crunch -o "$work/resources.zip"
"$bt/aapt2" link -I "$platform" --manifest AndroidManifest.xml --proto-format -o "$work/proto.apk" "$work/resources.zip" -0 ttf -0 png -0 xml
unzip -qo "$work/proto.apk" -d "$work/module"
mv "$work/module/AndroidManifest.xml" "$work/module/manifest/"
(cd "$work/module" && zip -qr "$work/base.zip" manifest res resources.pb)
printf '%s\n' '{"optimizations":{"splitsConfig":{"splitDimension":[{"value":"LANGUAGE","negate":true},{"value":"SCREEN_DENSITY","negate":true},{"value":"ABI","negate":true}]}}}' > "$work/bundle.json"
java -jar "$BUNDLETOOL" build-bundle --modules="$work/base.zip" --config="$work/bundle.json" --output="$work/KerrOrbit.aab"
java -jar "$BUNDLETOOL" validate --bundle="$work/KerrOrbit.aab"
cp "$work/KerrOrbit.aab" ../Bundle/KerrOrbit-unsigned.aab
