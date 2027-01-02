#!/bin/sh
# Prepare a trainee notebook: every repository the course uses, next to this folder.
#
#   tools/prepare.sh             clone what's missing, update what's there
#   tools/prepare.sh --setup     also build the kits' emulators and compilers (takes a while: the
#                                PC kit's Open Watcom alone about an hour)
#   tools/prepare.sh --workbench also VS Code with the Retro Workbench (get-workbench.sh)
#   tools/prepare.sh --desktop   also put a "Coaching" starter into the application menu
#   tools/prepare.sh --projects  also what the projects need themselves (NEON GRID's Python environment); part of --setup
#   tools/prepare.sh --list      only show the repositories and where they go
#
#   KITS="c64 atari-xl" tools/prepare.sh ...   only these kits, not all nine: atari-xl c64 cpc apple2 ql atari-st pc
#                                zx-spectrum amiga. KITS= (empty): no kit, the ones you have stay as they are.
#
# The kits and the workbench come the same way as for everyone else, with the scripts of
# retro-getting-started (cloned first): get-kits.sh puts each kit at its newest tag (a tested
# set), get-workbench.sh installs a portable VS Code and the workbench's release. A kit that is a
# clone on a branch (a development copy) is only pulled, never moved to a tag.
#
# First time on a new notebook (Debian/Ubuntu):
#   sudo apt install git python3
#   git clone https://github.com/joergr72idb/coaching.git ~/retro/coaching
#   ~/retro/coaching/tools/prepare.sh --setup --desktop      (--workbench: also VS Code)
# Then start the course with:  python3 ~/retro/coaching/web/serve.py
#
# Safe to run again at any time: it never deletes anything, and your notes stay yours (an update
# that would clash with them is skipped and reported). Every repository it gets is public.
set -u
cd "$(dirname "$0")/.."
SELF=$(pwd)
BASE=$(cd .. && pwd)
OWNER=joergr72idb

# repository            folder next to coaching          what for
REPOS="
development-kit-atari-xl-and-fujinet  development-kit-atari-xl-and-fujinet  B10, S1, units 1 2 20 23 24 29 34
development-kit-c64-and-fujinet       development-kit-c64-and-fujinet       S2, units 13 23 24 25 28 31
development-kit-cpc-and-m4            development-kit-cpc-and-m4            S3, units 14 17 18 24
development-kit-apple2-and-fujinet    development-kit-apple2-and-fujinet    S4, units 15 24
development-kit-ql-and-fujinet        development-kit-ql-and-fujinet        S5, units 19 24
development-kit-atari-st-and-sting    development-kit-atari-st-and-sting    S6, units 24 25 26 27 28
development-kit-pc-and-fujinet        development-kit-pc-and-fujinet        S7, units 21 24
development-kit-zx-spectrum-and-spectranet development-kit-zx-spectrum-and-spectranet S8, units 24 28
development-kit-amiga-and-fujinet     development-kit-amiga-and-fujinet     S9, units 24 30
retro-workbench                       retro-workbench                       units 18 19 20 21 22 23 24 25 28 29 30 31
retro-getting-started                 retro-getting-started                 units 17 18 19 21 22
atari-fujinet-berlin-blues-bbs        atari-fujinet-berlin-blues-bbs        units 4 6
cpc-telnet                            cpc-telnet                            unit 6
quest-of-the-four                     quest-of-the-four                     units 7 27 34
neon-grid                             neon-grid                             unit 8
retro-tron-battle                     retro-tron-battle                     unit 9
retro-game-battle                     retro-game-battle                     units 3 10
atari-xl-mqtt                         atari-xl-mqtt                         unit 11
solder-bugs                           solder-bugs                           units 29 30 31 34
poorman-fujinet-rs232                 poorman-fujinet-rs232                 units 32 33 35
"
KIT_REPOS="development-kit-atari-xl-and-fujinet development-kit-c64-and-fujinet development-kit-cpc-and-m4 development-kit-apple2-and-fujinet development-kit-ql-and-fujinet development-kit-atari-st-and-sting development-kit-pc-and-fujinet development-kit-zx-spectrum-and-spectranet development-kit-amiga-and-fujinet"

if [ -n "${KITS+set}" ]; then          # only the chosen ones
  ALL_KITS=$KIT_REPOS; KIT_REPOS=
  for k in $KITS; do
    hit=
    for r in $ALL_KITS; do case "$r" in "$k"|development-kit-"$k"-and-*) hit=$r ;; esac; done
    if [ -n "$hit" ]; then KIT_REPOS="$KIT_REPOS $hit"
    elif [ "$k" = ti99-4a ]; then echo "note: the course has no lesson for the TI-99/4A yet, its kit is left to get-kits.sh"
    else echo "unknown kit: $k (atari-xl c64 cpc apple2 ql atari-st pc zx-spectrum amiga)" >&2; exit 1; fi
  done
fi

GS="$BASE/retro-getting-started"   # get-kits.sh and get-workbench.sh

PROJECTS=0; SETUP=0; DESKTOP=0; LIST=0; WORKBENCH=0
for a in "$@"; do
  case $a in
    --setup) SETUP=1; PROJECTS=1 ;; --projects) PROJECTS=1 ;; --desktop) DESKTOP=1 ;; --list) LIST=1 ;; --workbench) WORKBENCH=1 ;;
    *) sed -n '2,28p' "$0"; exit 1 ;;
  esac
done

if [ $LIST = 1 ]; then
  echo "$REPOS" | while read -r repo dir what; do
    [ -n "$repo" ] && printf '  %-40s %s\n' "../$dir" "$what"
  done
  exit 0
fi

if [ "$(id -u)" = 0 ]; then
  echo "Please run this as your normal user, not as root or with sudo: files made as root block"
  echo "every later run. Only the sudo lines it prints (packages) need sudo."; exit 1
fi
command -v git >/dev/null || { echo "git is missing: sudo apt install git"; exit 1; }
export GIT_TERMINAL_PROMPT=0      # a repository that can't be reached fails at once instead of asking

ok=""; new=""; skipped=""; failed=""

update() {   # $1 folder, $2 name for the report; prints the result
  if [ -n "$(git -C "$1" status --porcelain --untracked-files=no 2>/dev/null)" ]; then
    # local changes (your notes): update only if git can do it without touching them
    if git -C "$1" pull -q --ff-only --autostash >/dev/null 2>&1; then ok="$ok $2"; echo "updated"
    else skipped="$skipped $2(local-changes)"; echo "not updated: local changes clash (your notes are kept)"; fi
  elif git -C "$1" pull -q --ff-only >/dev/null 2>&1; then ok="$ok $2"; echo "updated"
  elif [ "$(git -C "$1" rev-list --count '@{u}..HEAD' 2>/dev/null || echo 0)" -gt 0 ]; then
    skipped="$skipped $2(own-commits)"; echo "not updated: has commits that GitHub doesn't have - sort out by hand"
  else skipped="$skipped $2(could-not-update)"; echo "not updated (no access or network?)"; fi
}

echo "Course folder: $BASE"
if [ -d "$SELF/.git" ]; then
  printf '  %-40s ' "coaching (this folder)"; update "$SELF" coaching
else
  echo "  note: $SELF is not a git clone (a zip download?) - it can't be updated."
  echo "        Better: git clone https://github.com/$OWNER/coaching.git"
fi

is_kit() { case "$1" in development-kit-*) return 0 ;; esac; return 1; }

clone_or_update() {   # $1 repository, $2 folder, $3 what for
  printf '  %-40s ' "../$2"
  if [ -d "$BASE/$2/.git" ]; then
    update "$BASE/$2" "$2"
  elif [ -e "$BASE/$2" ]; then
    skipped="$skipped $2(exists,not-git)"; echo "exists but is not a git clone - left alone"
  else
    git clone -q "https://github.com/$OWNER/$1.git" "$BASE/$2" >/dev/null 2>&1
    if [ $? = 0 ]; then new="$new $2"; echo "cloned"
    else
      failed="$failed $2"; echo "FAILED (network?)"
    fi
  fi
}

echo "$REPOS" | {
  # 1. retro-getting-started first: its scripts bring the kits and the workbench
  clone_or_update retro-getting-started retro-getting-started "the kits and the workbench"

  # 2. the kits with get-kits.sh: missing ones and those already on a tag. A kit on a branch is a
  #    development clone (the trainer's own work): pull it, don't move it to a tag.
  tagged=""; fresh=""
  for k in $KIT_REPOS; do
    [ -e "$BASE/$k" ] || fresh="$fresh $k"
    if [ -d "$BASE/$k/.git" ] && b=$(git -C "$BASE/$k" symbolic-ref -q --short HEAD); then
      printf '  %-40s ' "../$k"; printf 'on branch %s (a development clone): ' "$b"; update "$BASE/$k" "$k"
    else
      tagged="$tagged $k"
    fi
  done
  if [ -n "$tagged" ]; then
    if [ -f "$GS/get-kits.sh" ]; then
      echo "  kits with get-kits.sh (each at its newest tag):"
      KITS="$tagged" sh "$GS/get-kits.sh" "$BASE" 2>&1 | grep -E '^(development-kit-|unknown|git |fatal)' | sed 's/^/    /'
      for k in $tagged; do
        if [ ! -d "$BASE/$k/.git" ]; then failed="$failed $k"
        else case " $fresh " in *" $k "*) new="$new $k" ;; *) ok="$ok $k" ;; esac; fi
      done
    else
      failed="$failed$tagged"; echo "  kits: no get-kits.sh (retro-getting-started missing) - kits not fetched"
    fi
  fi

  # 3. everything else
  while read -r repo dir what; do
    [ -n "$repo" ] || continue
    is_kit "$repo" && continue
    [ "$repo" = retro-getting-started ] && continue
    clone_or_update "$repo" "$dir" "$what"
  done


  if [ $SETUP = 1 ]; then
    echo
    echo "Building the kits' tools (each kit checks its packages first and lists missing ones)"
    case $(uname -s) in Darwin) KSETUP=tools/setup-macos.sh ;; *) KSETUP=tools/setup-linux.sh ;; esac
    for k in $KIT_REPOS; do
      [ -x "$BASE/$k/$KSETUP" ] || continue
      echo "== $k"
      if (cd "$BASE/$k" && $KSETUP); then ok="$ok setup:$k"
      else failed="$failed setup:$k"; fi
    done
  fi
  if [ $PROJECTS = 1 ]; then
    # NEON GRID (unit 8): its own Python environment with aiohttp, as in its README
    if [ -f "$BASE/neon-grid/server/requirements.txt" ]; then
      echo "== neon-grid (.venv)"
      if (cd "$BASE/neon-grid" && { [ -x .venv/bin/python ] || python3 -m venv .venv; } &&
          .venv/bin/pip install -q -r server/requirements.txt); then ok="$ok setup:neon-grid"
      else
        failed="$failed setup:neon-grid"
        echo "   (needs python3-venv: sudo apt install python3-venv)"
      fi
    fi
  fi

  echo
  [ -n "$new" ]     && echo "Cloned:  $new"
  [ -n "$skipped" ] && echo "Skipped: $skipped"
  [ -n "$failed" ]  && echo "Failed:  $failed"

  ATARI="$BASE/development-kit-atari-xl-and-fujinet"
  if [ -d "$ATARI" ] && [ ! -f "$ATARI/rom/REV02.ROM" ]; then
    echo
    echo "Atari: no original OS ROM in $ATARI/rom/ - the emulator uses the free Altirra OS instead,"
    echo "       which is fine for the course. The trainer can copy the originals there (never commit them)."
  fi
  case " $failed " in *setup:*)
    echo
    echo "A kit setup stopped: usually it printed a 'sudo apt install ...' line - run that, then"
    echo "run tools/prepare.sh --setup again (finished parts are not built twice)." ;;
  esac
  [ ! -d "$ATARI" ] || command -v ffmpeg >/dev/null || echo "Tip: sudo apt install ffmpeg  (the Atari kit's 'make shot' needs it)"
  [ -z "$failed" ]
}
RESULT=$?

if [ $WORKBENCH = 1 ]; then
  echo
  echo "VS Code with the Retro Workbench (get-workbench.sh, into $BASE)"
  if [ ! -f "$GS/get-workbench.sh" ]; then
    echo "  no get-workbench.sh (retro-getting-started missing) - skipped"
  elif NO_START=1 sh "$GS/get-workbench.sh" "$BASE"; then
    if [ -x "$BASE/start-workbench.sh" ]; then echo "Start it with:  $BASE/start-workbench.sh"
    else echo "Start it with:  code $BASE/my-first-project"; fi
  else
    echo "  get-workbench.sh stopped: it printed what to do - then run tools/prepare.sh --workbench again"; RESULT=1
  fi
fi

if [ $DESKTOP = 1 ]; then
  APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
  mkdir -p "$APPS"
  cat > "$APPS/coaching.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Coaching
Comment=The retro computer course in the browser
Exec=python3 "$SELF/web/serve.py"
Terminal=true
Icon=accessories-text-editor
Categories=Education;
EOF
  echo "Menu entry: 'Coaching' (opens a terminal window that runs the course; close it to stop)"
fi

echo
echo "Start the course:  python3 $SELF/web/serve.py"
exit $RESULT          # 1: something in "Failed" above
