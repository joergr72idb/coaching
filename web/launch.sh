#!/bin/sh
# Runs inside the terminal window the course server opens for an emulator.
#   web/launch.sh KEY PIDDIR command [args...]
# Writes PIDDIR/KEY.pid while it runs, so the server can show "running" and stop exactly this one
# (the whole process group: the window's shell, the script, the emulator). Removed again at the end.
key=$1; dir=$2; shift 2
mkdir -p "$dir"
echo $$ > "$dir/$key.pid"
trap 'rm -f "$dir/$key.pid"' EXIT
trap 'rm -f "$dir/$key.pid"; exit 0' INT TERM HUP
printf '\033]0;Coaching %s\007' "$key"
echo "\$ $*"
echo
"$@"
rc=$?
rm -f "$dir/$key.pid"
echo
echo "[finished (exit code $rc) - press Enter to close this window]"
read x
