#!/bin/bash
# Makes "/Applications/C&C GeneralsXZH - NAME.app", which starts the game with a mod loaded.
# Usage: launcher.sh MODFOLDER NAME [GAME APP]   (the game app defaults to the cheats build)
set -euo pipefail
MOD="$1"; NAME="$2"; APP="${3:-/Applications/C&C GeneralsXZH - Cheats.app}"
BIG="$(cd "$(dirname "$0")/$MOD" && pwd)/!$MOD.big"
DST="/Applications/C&C GeneralsXZH - $NAME.app"
[[ -f "$BIG" ]] || { echo "build the mod first: $BIG is missing"; exit 1; }
[[ ! -e "$DST" || -f "$DST/Contents/Resources/Scripts/main.scpt" ]] || { echo "refusing to overwrite $DST"; exit 1; }
SRC="$(mktemp -t launcher).applescript"
cat > "$SRC" <<EOF
-- Starts GeneralsX Zero Hour with the $NAME mod loaded
set modPath to "$BIG"
try
	do shell script "test -f " & quoted form of modPath
on error
	display alert "$NAME mod not found" message modPath
	return
end try
do shell script "open -a " & quoted form of "$APP" & " --args -mod " & quoted form of modPath
EOF
osacompile -o "$DST" "$SRC"; rm -f "$SRC"; echo "made: $DST"
