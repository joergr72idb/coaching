#!/bin/sh
# Start one of the nine machines (lessons S1-S9) in a window: most straight into their BASIC,
# the Atari ST into its desktop, the PC/AT into DOS.
#
#   tools/machine.sh atari    Atari 800XL, Atari BASIC (atari800, no FujiNet)
#   tools/machine.sh c64      Commodore 64, BASIC V2 (VICE, no FujiNet)
#   tools/machine.sh cpc      CPC 6128 with M4 board, Locomotive BASIC (the kit's make run)
#   tools/machine.sh apple2   Apple IIe with FujiNet (the kit's make run, but with its own FujiNet
#                             settings in sandbox/apple2: no disks mounted, whatever the kit's
#                             make run has). It starts in FujiNet's CONFIG: menu Machine -> Reset,
#                             then Ctrl-B and RETURN = Applesoft BASIC
#   tools/machine.sh ql       Sinclair QL, 128K as sold in 1984, SuperBASIC (the kit's make run)
#   tools/machine.sh st       Atari ST, 1 MB, EmuTOS desktop (Hatari; no BASIC in ROM - the debugger:
#                             AltGr+Pause in the window, commands in this terminal)
#   tools/machine.sh pc       IBM PC/AT, 286 at 8 MHz, FreeDOS with the FujiNet driver; the kit's
#                             samples in B: (the kit's make run; boots in about a minute)
#   tools/machine.sh zx       ZX Spectrum 48K with the Spectranet, Sinclair BASIC, no tape (the kit's
#                             make run)
#   tools/machine.sh amiga    Amiga 500 with AROS (the free Kickstart replacement), FujiNet on the
#                             serial port; the kit's hello runs, then a shell (1>). With the kit's MCP
#                             server switched on (the kit's make mcp): tools/mcp_talk.py reads memory
#                             and Exec's task and library lists from a second terminal
#
# The kits are next to this folder (../development-kit-*). Close the window to stop.
set -e
cd "$(dirname "$0")/.."
K=$(cd .. && pwd)
mkdir -p sandbox
case $1 in
  atari)  KIT=$K/development-kit-atari-xl-and-fujinet
          [ -f "$KIT/rom/REV02.ROM" ] && XLREV= || XLREV="-xl-rev altirra"
          cd "$KIT" && exec opt/atari800/bin/atari800 -config atari800.cfg -xl $XLREV -basic ;;
  c64)    KIT=$K/development-kit-c64-and-fujinet
          # own settings file in sandbox/: nothing goes into the home folder
          exec "$KIT/opt/vice/bin/x64sc" -config "$(pwd)/sandbox/vicerc" ;;
  cpc)    exec make -s -C "$K/development-kit-cpc-and-m4" run ;;
  apple2) A2=$(pwd)/sandbox/apple2
          exec make -s -C "$K/development-kit-apple2-and-fujinet" run \
            XDG_ENV="XDG_CONFIG_HOME=$A2/config XDG_DATA_HOME=$A2/data" \
            SD="$A2/data/fujinet-go-apple2/fujinet/SD" ;;
  ql)     RAMTOP=256 exec make -s -C "$K/development-kit-ql-and-fujinet" run ;;
  st)     KIT=$K/development-kit-atari-st-and-sting
          # Hatari with the kit's settings, its own HOME (never the user's Hatari config), no compiler needed
          mkdir -p "$KIT/build/hatari/home" "$KIT/stdisk"
          HOME="$KIT/build/hatari/home" XDG_CONFIG_HOME="$KIT/build/hatari/home/.config" \
            exec hatari $("$KIT/tools/hatari-opts.sh") ;;
  pc)     # 86Box's SDL 3 window crashes in GTK under Wayland (libdecor, seen 2026-12-10 on Debian 13):
          # an X11 window (XWayland) works
          [ -n "${DISPLAY:-}" ] && export SDL_VIDEODRIVER=x11
          exec make -s -C "$K/development-kit-pc-and-fujinet" run ;;
  zx)     exec make -s -C "$K/development-kit-zx-spectrum-and-spectranet" run TAP= ;;
  amiga)  exec make -s -C "$K/development-kit-amiga-and-fujinet" mcp ;;
  *)      sed -n '2,24p' "$0"; exit 1 ;;
esac
