#!/bin/bash
# Run in Terminal with bash install-mac.sh. Only the watch you identify is targeted.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
apk=KerrOrbit.apk
die() { printf '%s\n' "$1" >&2; exit 1; }
printf '\nKerr Orbit   /   Wear OS installation\n\n'
shasum -a 256 -c SHA256.txt || die "The APK is missing or differs from the packaged version. Extract the original ZIP again."
adb_bin="$(command -v adb || true)"
if [[ -z "$adb_bin" ]]; then
    for item in "$HOME/Library/Android/sdk/platform-tools/adb" "$HOME/Downloads/platform-tools/adb" "$here/platform-tools/adb" /opt/homebrew/bin/adb /usr/local/bin/adb; do
        if [[ -x "$item" ]]; then adb_bin="$item"; break; fi
    done
fi
if [[ -z "$adb_bin" ]]; then
    printf '%s\n' "Download Android SDK Platform-Tools for Mac from" "https://developer.android.com/tools/releases/platform-tools" "Extract the platform-tools folder into Downloads and run this script again."
    exit 1
fi
printf 'Using %s\n' "$adb_bin"
address() {
    local s="$1" p a b c d
    [[ "$s" =~ ^([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3}):([0-9]{1,5})$ ]] || return 1
    a="${BASH_REMATCH[1]}"; b="${BASH_REMATCH[2]}"; c="${BASH_REMATCH[3]}"; d="${BASH_REMATCH[4]}"; p="${BASH_REMATCH[5]}"
    (( 10#$a < 256 && 10#$b < 256 && 10#$c < 256 && 10#$d < 256 && 10#$p > 0 && 10#$p < 65536 ))
}
printf '%s\n' 'Keep the watch awake on the same private Wi-Fi network as the Mac.' 'On your watch, open Developer options > Wireless debugging > Pair new device.' 'Use the IP and port on that pairing screen. Enter the code only in this Terminal.'
read -r -p 'Pairing IP:port (press Return if already paired) > ' pair
if [[ -n "$pair" ]]; then
    address "$pair" || die 'Enter an IPv4 address and port like 192.168.1.8:42811.'
    "$adb_bin" pair "$pair" || die 'Pairing failed. Reopen Pair new device for a fresh code and pairing port.'
fi
printf '\n%s\n' 'Go back to the main Wireless debugging screen and read its IP address and port.' 'The connection port usually differs from the pairing port.'
read -r -p 'Connection IP:port > ' target
address "$target" || die 'Enter the connection IP and port in the form 192.168.1.8:37651.'
if [[ -n "$pair" && "${pair%:*}" != "${target%:*}" ]]; then die 'The IP addresses differ. Check your watch and run the installer again.'; fi
"$adb_bin" connect "$target"
watch_adb() { "$adb_bin" -s "$target" "$@"; }
[[ "$(watch_adb get-state 2>/dev/null)" == "device" ]] || die 'Connection failed. Keep the watch awake, check the main port and try again.'
trap '"$adb_bin" disconnect "$target" >/dev/null 2>&1 || true' EXIT
features="$(watch_adb shell pm list features | tr -d '\r')"
grep -q '^feature:android.hardware.type.watch$' <<< "$features" || die 'This device does not identify itself as a watch. Installation cancelled.'
model="$(watch_adb shell getprop ro.product.model | tr -d '\r')"
printf '\nWatch found at %s (%s)\n' "$target" "$model"
read -r -p 'Install Kerr Orbit on this watch? [y/N] ' confirm
case "$confirm" in y|Y|yes|YES) ;; *) die 'Installation cancelled.' ;; esac
watch_adb install "$here/$apk" || die 'Installation failed. See the troubleshooting section in Start-here.txt.'
watch_adb shell pm path org.kerrorbit.watchface | grep '^package:' || die 'The watch did not confirm installation. Check your installed watch faces.'
printf '\n%s\n' 'Installed. Long-press the current watch face, choose Add watch face, then Kerr Orbit.' 'Tap the black hole to switch views. Turn off Wireless debugging and ADB debugging when finished.'
