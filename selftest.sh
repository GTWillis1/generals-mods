#!/bin/bash
# Plays a windowless skirmish with a mod loaded. Usage: selftest.sh MOD.big FACTION:PREFIX SEED LOGFILE
# Uses a throwaway HOME, so saved games, replays and settings are never touched.
MOD="$1"; export GX_SELFTEST="$2" GX_SELFTEST_SEED="$3"; LOG="$4"
export CNC_GENERALS_PATH="$HOME/GeneralsX/Generals" CNC_GENERALS_ZH_PATH="$HOME/GeneralsX/GeneralsZH"
export HOME="$(mktemp -d "${TMPDIR:-/tmp}/gxtest.XXXXXX")"
"/Applications/C&C GeneralsXZH - Cheats.app/Contents/MacOS/run.sh" -headless -noaudio -noFPSLimit -mod "$MOD" > "$LOG" 2>&1 &
PID=$!
for _ in $(seq 1 ${LIMIT:-50}); do sleep 1; kill -0 $PID 2>/dev/null || break; done
if kill -0 $PID 2>/dev/null; then echo "timed out"; pkill -P $PID; kill $PID; fi
wait $PID; echo "seed $GX_SELFTEST_SEED exit $?"; ls -A "$HOME/Library/Application Support" 2>/dev/null
grep -a SELFTEST "$LOG" || tail -15 "$LOG"
