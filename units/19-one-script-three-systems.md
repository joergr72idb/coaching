# Unit 19: One script, three systems - Linux, macOS and WSL

The kits were written and tested on Linux. In December 2026 they were tried on a Mac and on Windows (in
WSL). Every kit then needed changes, though the programs themselves were fine. What broke were small
things that are different on each system: where a folder *really* is, whether `Unix` and `unix` are the
same name, which options a command knows, how a line ends. "Works on my machine" turned out to mean
exactly that. This unit collects those real bugs. You recreate each of them on Linux and learn the
fix. Answers go into `notes/19.md`.

**When:** after unit 17 (root, sudo) and unit 18 (tags). Everything happens in `sandbox/u19`. Nothing
needs a Mac or Windows: each exercise imitates the other system on Linux.

## Three systems, one family

| | Linux (Ubuntu) | macOS | Windows: WSL2 |
|---|---|---|---|
| what it is | GNU tools on the Linux kernel | BSD tools on Apple's kernel | a real Ubuntu in a small virtual machine inside Windows |
| `uname -s` | `Linux` | `Darwin` | `Linux` (the kernel says `microsoft` in its version) |
| packages | `sudo apt install` | `brew install` (Homebrew, no sudo) | `sudo apt install` |
| file names | `Unix` ≠ `unix` | `Unix` = `unix` (the default disk ignores case) | in `~`: like Linux; under `/mnt/c`: like Windows |
| the kits' setup | `tools/setup-linux.sh` | `tools/setup-macos.sh` | `tools/setup-linux.sh` |

macOS and Linux both follow POSIX, the common standard for Unix-like systems. A script that keeps to
POSIX runs on both. The trouble starts with the *extras*: GNU tools have many options that BSD tools
don't have, and the other way round.

## How the kits tell the systems apart

In a Makefile (the QL kit, `Makefile` line 37):

```make
DARWIN  := $(filter Darwin,$(shell uname -s))
SETUP   := tools/setup-$(if $(DARWIN),macos,linux).sh
M68K_PKG := $(if $(DARWIN),brew install m68k-elf-binutils,sudo apt install binutils-m68k-linux-gnu)
```

`DARWIN` is `Darwin` on a Mac and empty everywhere else. Every message that tells you what to install
or which setup to run picks the right words from it.

In a shell script (`get-workbench.sh` in `../retro-getting-started`):

```sh
OS=$(uname -s)
WSL=
[ "$OS" = Linux ] && grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null && WSL=1

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
```

Linux has `sha256sum`, macOS has `shasum -a 256`. Both print the same hash. The function asks
`command -v` which one exists, so the script doesn't need to know the system at all. Asking what is
*there* is often better than asking which system it is.

## The bugs, and what fixed them

1. **The folder that is somewhere else** (the workbench, `extension/src/newproject.js`, 2026-12-26).
   On macOS, `/var` and `/tmp` are links to `/private/var` and `/private/tmp`. `make` prints the real
   path (`/private/var/...`), and the workbench compared it with the path it was given (`/var/...`).
   The result was a "relative" path of `../../private/var/...`. The unit tests found it on the
   first Mac run: 4 failures. Fix: turn *both* paths into real paths first (`fs.realpathSync`).
2. **The folder that is a target** (the QL kit's setup, qltools). `make unix` should build the Unix
   version. On the Mac's disk, the folder `Unix/` *is* `unix`, so make saw an existing file with the
   target's name and said "up to date". Nothing was built. Fix: `make -C Unix`, which runs make inside
   the folder. (In your own Makefiles: `.PHONY: unix`.)
3. **The option that isn't there** (the QL kit, `tools/sqlux-ini.sh`). GNU `realpath --relative-to=DIR`
   doesn't exist in BSD's `realpath`. Fix: Python's `os.path.relpath`. Python is on every system the kits
   support.
4. **The compiler that is stricter** (the Amiga kit). macOS's C++ compiler is clang, not GCC. It refused
   a narrowing conversion in FS-UAE that GCC lets through (`-Wno-c++11-narrowing` fixed it). amiga-gcc's
   own build wanted a real GCC (`CC=gcc-12` from Homebrew).
5. **The graphics that want a window** (QL and Amiga kits). `make shot` runs without a window. On Linux,
   SDL's *offscreen* driver does that. On macOS, SDL3 gives every window OpenGL by default, and offscreen
   has none: "Could not initialize OpenGL". The QL kit switches that off (`SDL_VIDEO_EXTERNAL_CONTEXT=1`,
   only on macOS). FS-UAE needs OpenGL anyway, so on macOS the Amiga kit opens a *hidden* window instead.
6. **The paths with spaces** (WSL). The Windows VS Code lives in
   `/mnt/c/Users/NAME/AppData/Local/Programs/Microsoft VS Code/bin/code`. Unquoted, the shell cuts
   that into three words at the spaces. Fix: quote every variable (`"$CODE"`), always.
7. **The Windows disk** (WSL). Under `/mnt/c/...` everything looks like `rwx` and `chmod` doesn't
   stick, and it is slow. The guide says: kits go into the Linux home (`~/retro`), never under `/mnt/c`.
8. **The line ends** (Windows editors, Git for Windows with `core.autocrlf`). Windows ends a line with two
   bytes, `\r\n` (CR LF), and Linux with one, `\n`. A script saved with CR LF starts with `#!/bin/sh\r`,
   and there is no program called `sh\r`.

## Exercise 1 - which system am I? (read only)

```sh
uname -s
uname -m
cat /proc/sys/kernel/osrelease
grep -qi microsoft /proc/sys/kernel/osrelease && echo "WSL" || echo "not WSL"
command -v sha256sum shasum
```

What does each line tell you? What would the first and the fourth print on a Mac, and on WSL? Why does
`get-workbench.sh` check `uname -s` *and* `/proc/...`? Which branch of the `sha256` function runs here,
and which one on a Mac?

## Exercise 2 - pretend to be a Mac

The trick from unit 17 again: an `uname` that lies, first in the `PATH`.

```sh
mkdir -p sandbox/u19/fake && cd sandbox/u19
printf '#!/bin/sh\n[ "$1" = -s ] && echo Darwin || exec /usr/bin/uname "$@"\n' > fake/uname
chmod +x fake/uname
printf 'DARWIN := $(filter Darwin,$(shell uname -s))\nSETUP  := tools/setup-$(if $(DARWIN),macos,linux).sh\nAPT    := $(if $(DARWIN),brew install,sudo apt install)\nshow:\n\t@echo "uname: $(shell uname -s)  DARWIN: [$(DARWIN)]  SETUP: $(SETUP)  packages: $(APT)"\n' > Makefile.os
make -s -f Makefile.os
PATH=$PWD/fake:$PATH make -s -f Makefile.os
```

Predict both lines. What does `$(filter Darwin,...)` return when the word isn't there? Why is an empty
value "false" for `$(if ...)`?

## Exercise 3 - the folder that is somewhere else

Build a small `/private/var` of your own: a real folder, and a link to it.

```sh
mkdir -p private/var/proj/kit
ln -s private/var var
cd var/proj
pwd
pwd -P
python3 -c 'import os; real = os.path.realpath("kit"); print(os.path.relpath(real, os.getcwd())); print(os.path.relpath(real, os.environ["PWD"]))'
cd ../..
```

Predict `pwd` and `pwd -P`. The Python line compares the kit's real path once with the real current
folder and once with the folder as the shell names it (`$PWD`). Which output is the workbench's bug? How
would you fix it?

## Exercise 4 - the folder that is a target

```sh
mkdir -p mk && cd mk
printf 'unix:\n\t@echo building the unix version\n' > Makefile
make unix
mkdir Unix && make unix
mkdir unix && make unix
printf '.PHONY: unix\nunix:\n\t@echo building the unix version\n' > Makefile
make unix
cd ..
```

Predict all four `make` runs. Which one shows what happened on the Mac? On a Mac, which `mkdir` would
already have broken it? What does `.PHONY` tell make?

## Exercise 5 - `sed -i` on two systems

```sh
printf 'colour\n' > s.txt
sed -i 's/colour/color/' s.txt; cat s.txt
sed -i '' 's/color/colour/' s.txt; echo "exit code: $?"; cat s.txt
```

The second `sed` is how macOS's BSD `sed` wants it: `-i` needs a word after it (the backup ending, `''`
= none). What does GNU `sed` make of the `''`? Write a form that works the same on both. (Hint: `sed
'...' s.txt > s.new && mv s.new s.txt`.)

## Exercise 6 - the path with spaces

```sh
mkdir -p "win/Microsoft VS Code/bin"
printf '#!/bin/sh\necho "VS Code would open: $*"\n' > "win/Microsoft VS Code/bin/code"
chmod +x "win/Microsoft VS Code/bin/code"
CODE="$PWD/win/Microsoft VS Code/bin/code"
$CODE myproject; echo "exit code: $?"
"$CODE" myproject
```

Predict both runs. Into how many words does the shell cut the unquoted `$CODE myproject`, and which
"program" does it try to start?

## Exercise 7 - the invisible `\r`

```sh
printf '#!/bin/sh\r\necho hello\r\n' > crlf.sh
chmod +x crlf.sh
./crlf.sh; echo "exit code: $?"
file crlf.sh
od -c crlf.sh | head -2
sed -i 's/\r$//' crlf.sh && ./crlf.sh
cd ../..
```

What does the error message show at the end of `/bin/sh`? Where do you see the `\r` in `od`'s output?
What does the `sed` line remove?

## Check questions

1. Name three ways to find out which system a script runs on. Why is "is this tool there?" often the
   better question?
2. The workbench's unit tests found the `/private/var` bug on the first Mac run. Why didn't they on Linux?
   What does that say about testing on one system only?
3. Why did `make unix` build nothing on the Mac, and why does `make -C Unix` work everywhere?
4. Why is it a good rule to quote every `$VARIABLE` in a shell script, even when you "know" there's no
   space in it?
5. A trainee clones a kit with Git for Windows into `C:\retro` and runs the setup in WSL. Name two
   things that will go wrong.

## If you get stuck

`man uname`, `man realpath`, `man sed` (note the GNU options marked as extensions), the QL kit's
`CLAUDE.md` (its macOS line), and the troubleshooting section of `../retro-getting-started/GETTING-STARTED.md`.
Write down the command, what you expected, and what came out.
