#!/bin/bash
# Sign locally with your own persistent Play upload key. No network access.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
if [[ -z "${JAVA_HOME:-}" && -x "/Applications/Android Studio.app/Contents/jbr/Contents/Home/bin/jarsigner" ]]; then
    export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
fi
if [[ -n "${JAVA_HOME:-}" ]]; then export PATH="$JAVA_HOME/bin:$PATH"; fi
if ! java -version 2>&1 | grep -iq 'version "' || ! command -v jarsigner >/dev/null || ! command -v keytool >/dev/null; then
    echo "Install a JDK (17 or newer) or Android Studio on your Mac, then try again." >&2
    exit 1
fi
input=Bundle/KerrOrbit-unsigned.aab
test -s "$input" || { echo "Missing unsigned bundle. Extract the complete archive first." >&2; exit 1; }
if [[ -f Bundle/SHA256SUMS ]]; then shasum -a 256 -c Bundle/SHA256SUMS; fi
dir="$HOME/.kerr-orbit"
key="$dir/play-upload.p12"
output=KerrOrbit-3.0.0-play.aab
[[ ! -e "$output" ]] || { echo "A signed bundle already exists here. Move or rename it first."; exit 1; }
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
if [[ ! -e "$key" ]]; then
    echo "No existing upload key found at $key"
    echo "On a future update, stop now and restore the original key from your backup."
    echo "For a first upload, type CREATE to make a new key on this computer."
    read -r answer
    [[ "$answer" == CREATE ]] || exit 1
    mkdir -p "$dir"
    echo "Choose a new strong keystore password. Save it in your password manager."
    keytool -genkeypair -alias kerrorbit -keyalg RSA -keysize 3072 -validity 10000 \
        -storetype PKCS12 -keystore "$key" -dname 'CN=Kerr Orbit Upload'
    echo "Back up $key securely. Never send it or your password to anyone."
fi
echo "Enter your keystore password to sign this bundle locally."
jarsigner -keystore "$key" -storetype PKCS12 -signedjar "$scratch/signed.aab" "$input" kerrorbit
jarsigner -J-Duser.language=en -verify "$scratch/signed.aab" > "$scratch/report"
grep -q 'jar verified' "$scratch/report"
mv "$scratch/signed.aab" "$output"
echo "Signature verified. Upload $PWD/$output to the Wear OS track in Play Console."
echo "Your key remains in $key."
