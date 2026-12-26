#!/bin/sh
# Programs on an emulated Atari XL (B10, P1-P3): assembly, C, or a BASIC listing. Builds with the
# Atari kit's cc65 and runs atari800, with its monitor (debugger) on this terminal. No FujiNet, no
# network ports.
#
#   tools/a8.sh build asm/first.s            assemble: sandbox/asm/first.xex + .lst (listing) + .lbl
#   tools/a8.sh mon   asm/first.s [WHERE]     run, stop at WHERE (a label or hex address; default
#                                             start, in C _main), then the monitor in this terminal
#   tools/a8.sh mon   asm/first.s < cmds.txt  the same, with monitor commands from a file
#   tools/a8.sh win   asm/first.s [WHERE]     the same with a window: see the screen (F8 = monitor)
#   tools/a8.sh shot  asm/screen.s [FRAMES]   run without window, save the screen: sandbox/asm/<name>.png
#
#   C works the same way: tools/a8.sh shot prog/fill.c 300. It also writes what the compiler made of
#   it: sandbox/asm/<name>.c.s. More files are joined with +: prog/fillmix.c+prog/fillfn.s.
#   CFLAGS adds compiler options: CFLAGS=-Cl tools/a8.sh shot prog/fill.c 300
#
#   tools/a8.sh bas   prog/fill.bas [FRAMES]  types the listing into Atari BASIC, RUN, saves the
#                                             screen (no window). The listing may not contain ";".
#
# The kit: ../development-kit-atari-xl-and-fujinet (or KIT=/path). At the first stop the script
# types BBRK ON for you: from then on a BRK in the program stops it and opens the monitor.
# (-bbrk on the command line would stop at once: memory is all BRKs (00) while the machine boots.)
set -e
cd "$(dirname "$0")/.."
KIT=${KIT:-../development-kit-atari-xl-and-fujinet}
KIT=$(cd "$KIT" && pwd)
export CC65_HOME=$KIT/opt/cc65/share/cc65
A800=$KIT/opt/atari800/bin/atari800
[ -f "$KIT/rom/REV02.ROM" ] && XLREV= || XLREV="-xl-rev altirra"
mkdir -p sandbox/asm
OUT=$(pwd)/sandbox/asm     # absolute: atari800 runs in the kit folder (its config names rom/ relative to it)
USAGE="sed -n 2,22p $0"

cmd=$1; src=$2
first=${src%%+*}
[ -n "$src" ] && [ -f "$first" ] || { $USAGE; exit 1; }
for f in $(echo "$src" | tr '+' ' '); do [ -f "$f" ] || { echo "a8.sh: no file $f"; exit 1; }; done
name=$(basename "$first"); name=${name%.*}
xex=$OUT/$name.xex

shot() {  # $1 = frames, $2 = keys, the rest = atari800 options: no window, the last frame -> png
    frames=$1; keys=$2; shift 2
    command -v ffmpeg >/dev/null || { echo "shot needs ffmpeg"; exit 1; }
    python3 -I "$KIT/tools/keyscript.py" $frames "$keys" > $OUT/$name.playback
    rm -f $OUT/$name.avi
    (cd "$KIT" && SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy "$A800" -config "$KIT/atari800.cfg" -xl $XLREV \
        -nosound -no-kbdjoy0 -no-kbdjoy1 -playback $OUT/$name.playback -record-video -vname $OUT/$name.avi \
        "$@" > $OUT/$name.log 2>&1 < /dev/null) || true
    ffmpeg -loglevel error -sseof -0.2 -i $OUT/$name.avi -update 1 -frames:v 1 -y $OUT/$name.png
    echo "screen: sandbox/asm/$name.png"
}

if [ "$cmd" = bas ]; then
    grep -q ';' "$first" && { echo "a8.sh bas: the listing contains ';' (the key script's separator)"; exit 1; }
    name=$name.bas             # its own picture: sandbox/asm/<name>.bas.png
    keys="wait 300"
    while IFS= read -r line || [ -n "$line" ]; do
        [ -n "$line" ] && keys="$keys; type $line; key RETURN"
    done < "$first"
    shot ${3:-3000} "$keys; type RUN; key RETURN" -basic
    exit 0
fi

case $first in
  *.c) "$KIT/opt/cc65/bin/cc65" -t atari -O $CFLAGS --add-source -o $OUT/$name.c.s "$first"
       "$KIT/opt/cc65/bin/cl65" -t atari -O $CFLAGS -g -Ln $OUT/$name.lbl -o $xex $(echo "$src" | tr '+' ' ')
       rm -f "${first%.c}.o"; WHERE=_main ;;
  *)   "$KIT/opt/cc65/bin/cl65" -t atari -g -C atari-asm.cfg -l $OUT/$name.lst -Ln $OUT/$name.lbl -o $xex \
           $(echo "$src" | tr '+' ' ')
       WHERE=start ;;
esac
for f in $(echo "$src" | tr '+' ' '); do case $f in *.s) rm -f "${f%.s}.o" ;; esac; done
addr() {  # a label (start, puthex ...) or a hex address -> hex address
    a=$(awk -v l=".$1" '$3==l{print substr($2,3); exit}' $OUT/$name.lbl)
    echo ${a:-$1}
}

run() {   # $1 = extra environment, the rest = atari800 options
    e=$1; shift
    cd "$KIT" && env $e "$A800" -config "$KIT/atari800.cfg" -xl $XLREV -nosound -no-kbdjoy0 -no-kbdjoy1 \
        -label-file $OUT/$name.lbl "$@"
}
monitor() { { echo "BBRK ON"; cat; } | run "$@"; }
case $cmd in
  build) echo "built sandbox/asm/$name.xex ($(wc -c < $xex) bytes, start = \$$(addr $WHERE))"
         case $first in *.c) echo "the compiler's assembly: sandbox/asm/$name.c.s" ;;
                        *) echo "listing: sandbox/asm/$name.lst" ;; esac ;;
  mon)   monitor "SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy" -bpc $(addr ${3:-$WHERE}) -run $xex ;;
  win)   monitor "SDL_AUDIODRIVER=dummy" -bpc $(addr ${3:-$WHERE}) -run $xex ;;
  shot)  shot ${3:-150} '' -run $xex ;;
  *)     $USAGE; exit 1 ;;
esac
