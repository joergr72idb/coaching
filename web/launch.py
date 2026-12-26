"""Start buttons for the emulators: a fixed list, a terminal window per run, one run per button.

The browser only ever sends a key from LAUNCHES ("S1", "B10-2", ...). What that key starts is decided
here, never by the browser - so a button can't be used to run anything else. Each run gets its own
terminal window (the ST's debugger and the Atari monitor need one to type into), started through
web/launch.sh, which keeps data/run/<key>.pid while it runs.
"""
import os
import shutil
import signal
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KITS = ROOT.parent
RUN_DIR = ROOT / "data" / "run"
WRAPPER = ROOT / "web" / "launch.sh"

ATARI = KITS / "development-kit-atari-xl-and-fujinet"

# key: (what is started, files that must exist first, the name shown on the button)
LAUNCHES = {
    "S1": (["tools/machine.sh", "atari"], [ATARI / "opt/atari800/bin/atari800"], "Atari 800XL"),
    "P1": (["tools/machine.sh", "atari"], [ATARI / "opt/atari800/bin/atari800"], "Atari 800XL"),
    "S2": (["tools/machine.sh", "c64"], [KITS / "development-kit-c64-and-fujinet/opt/vice/bin/x64sc"],
           "Commodore 64"),
    "S3": (["tools/machine.sh", "cpc"], [KITS / "development-kit-cpc-and-m4/opt"], "CPC 6128"),
    "S4": (["tools/machine.sh", "apple2"], [KITS / "development-kit-apple2-and-fujinet/opt"], "Apple IIe"),
    "S5": (["tools/machine.sh", "ql"], [KITS / "development-kit-ql-and-fujinet/opt"], "Sinclair QL"),
    "S6": (["tools/machine.sh", "st"],
           [KITS / "development-kit-atari-st-and-sting/opt/emutos/etos192uk.img", "hatari"], "Atari ST"),
    "S7": (["tools/machine.sh", "pc"], [KITS / "development-kit-pc-and-fujinet/opt/86box/bin/86Box"], "IBM PC/AT"),
    "S8": (["tools/machine.sh", "zx"], [KITS / "development-kit-zx-spectrum-and-spectranet/opt/fuse/bin/fuse"],
           "ZX Spectrum"),
    "S9": (["tools/machine.sh", "amiga"], [KITS / "development-kit-amiga-and-fujinet/opt/fs-uae/bin/fs-uae"],
           "Amiga 500"),
    # B10: one per exercise, the program and the stop that exercise starts with
    "B10-1": (["tools/a8.sh", "mon", "asm/first.s"], [ATARI / "opt/atari800/bin/atari800", ATARI / "opt/cc65"],
              "tools/a8.sh mon asm/first.s"),
    "B10-2": (["tools/a8.sh", "mon", "asm/flags.s"], [ATARI / "opt/atari800/bin/atari800", ATARI / "opt/cc65"],
              "tools/a8.sh mon asm/flags.s"),
    "B10-3": (["tools/a8.sh", "mon", "asm/loop.s"], [ATARI / "opt/atari800/bin/atari800", ATARI / "opt/cc65"],
              "tools/a8.sh mon asm/loop.s"),
    "B10-4": (["tools/a8.sh", "win", "asm/screen.s", "done"],
              [ATARI / "opt/atari800/bin/atari800", ATARI / "opt/cc65"], "tools/a8.sh win asm/screen.s done"),
    "B10-5": (["tools/a8.sh", "mon", "asm/hex.s", "puthex"],
              [ATARI / "opt/atari800/bin/atari800", ATARI / "opt/cc65"], "tools/a8.sh mon asm/hex.s puthex"),
}


def _terminal(argv):
    """The command that opens a terminal window running argv, or None if there is no terminal."""
    own = os.environ.get("COACHING_TERMINAL")          # e.g. "xterm -e" (argv is appended)
    if own:
        return own.split() + argv
    if shutil.which("x-terminal-emulator"):            # Debian's choice; takes xterm's -e
        return ["x-terminal-emulator", "-e"] + argv
    if shutil.which("gnome-terminal"):
        return ["gnome-terminal", "--"] + argv
    if shutil.which("konsole"):
        return ["konsole", "-e"] + argv
    if shutil.which("xfce4-terminal"):
        return ["xfce4-terminal", "-x"] + argv
    if shutil.which("xterm"):
        return ["xterm", "-e"] + argv
    return None


def missing(key):
    """What has to be set up first for this button, or None if it can start."""
    for need in LAUNCHES[key][1]:
        if isinstance(need, str):
            if not shutil.which(need):
                return need
        elif not need.exists():
            return str(need.relative_to(KITS)) if need.is_relative_to(KITS) else str(need)
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return "DISPLAY"
    return None


def _pid(key):
    f = RUN_DIR / ("%s.pid" % key)
    try:
        pid = int(f.read_text().strip())
        cmd = Path("/proc/%d/cmdline" % pid).read_bytes()
    except (OSError, ValueError):
        f.unlink(missing_ok=True)
        return None
    if b"launch.sh" not in cmd:                        # an old file, and the number is someone else's now
        f.unlink(missing_ok=True)
        return None
    return pid


def running():
    return {key: True for key in LAUNCHES if _pid(key)}


def start(key):
    """('started' | 'running' | 'missing' | 'noterminal', detail)"""
    if _pid(key):
        return "running", None
    m = missing(key)
    if m:
        return "missing", m
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    argv = ["sh", str(WRAPPER), key, str(RUN_DIR)] + LAUNCHES[key][0]
    cmd = _terminal(argv)
    if not cmd:
        return "noterminal", None
    subprocess.Popen(cmd, cwd=str(ROOT), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)
    return "started", None


def stop(key):
    pid = _pid(key)
    if not pid:
        return False
    try:
        if os.getpgid(pid) == pid:
            os.killpg(pid, signal.SIGTERM)              # its own group: the script and the emulator
        else:
            os.kill(pid, signal.SIGTERM)                # never the terminal program's group
    except ProcessLookupError:
        pass
    (RUN_DIR / ("%s.pid" % key)).unlink(missing_ok=True)
    return True
