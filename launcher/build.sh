#!/bin/bash
# Builds "/Applications/Generals Mod Launcher.app". Needs Apple's command line tools (xcode-select --install).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; MODS="$(dirname "$HERE")"; DST="${1:-/Applications/Generals Mod Launcher.app}"; ID="local.generals-mod-launcher"
if [[ -e "$DST" ]]; then [[ "$(plutil -extract CFBundleIdentifier raw "$DST/Contents/Info.plist")" == "$ID" ]] || { echo "refusing to overwrite $DST"; exit 1; }; fi
T="$(mktemp -d)"; A="$T/app"; mkdir -p "$A/Contents/MacOS" "$A/Contents/Resources" "$T/icon.iconset"
swiftc -O -parse-as-library -swift-version 5 "$HERE/Launcher.swift" -o "$A/Contents/MacOS/Launcher"
for s in 16 32 128 256; do for x in 1 2; do n=$((s * x)); sips -s format png -z $n $n "$MODS/DroneGeneral/portrait.png" --out "$T/icon.iconset/icon_${s}x${s}$([[ $x = 2 ]] && echo @2x).png" >/dev/null; done; done
iconutil -c icns "$T/icon.iconset" -o "$A/Contents/Resources/icon.icns"
P="$A/Contents/Info.plist"; plutil -create xml1 "$P"
for kv in "CFBundleIdentifier=$ID" "CFBundleName=Generals Mod Launcher" "CFBundleExecutable=Launcher" "CFBundlePackageType=APPL" "CFBundleIconFile=icon" "CFBundleShortVersionString=1.0" "LSMinimumSystemVersion=14.0" "ModsFolder=$MODS"; do plutil -insert "${kv%%=*}" -string "${kv#*=}" "$P"; done
plutil -insert NSHighResolutionCapable -bool true "$P"
codesign --force -s - "$A" 2>/dev/null
rm -rf "$DST"; mv "$A" "$DST"; rm -rf "$T"; echo "made: $DST"
