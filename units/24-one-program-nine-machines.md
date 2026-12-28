# Unit 24: One program on nine machines - what portable really means

`core/main.c` from the kits' `make new` says hello, and it does that on an Atari XL, a C64, an Apple II, a CPC,
a ZX Spectrum, an Atari ST, a QL, an IBM PC/AT and an Amiga. Quest of the Four and Retro Game Battle work the
same way: one C core, and a thin machine layer per machine. This unit builds one program for all nine and
then breaks the rules of `core/` on purpose, to see which compiler refuses, which screen breaks, and which
rule is stricter than it needs to be. Answers go into `notes/24.md`.

**When:** after unit 23 (it uses the same project pattern). All nine kits set up is best
(`tools/prepare.sh --setup`). A kit that isn't set up shows `FAIL` when it builds: carry on with the others.
Everything runs in a terminal, in `sandbox/u24`. One round of shots takes about six minutes: the PC alone
takes about three (it boots FreeDOS at 8 MHz), the ZX Spectrum one second.

## Two layers

```
core/main.c                  the program: the same file for every machine
core/retro_platform.h        the calls it may use: rp_init, rp_clear, rp_print, rp_key, ...
platforms/<machine>/
    platform.h               the machine's facts: RP_TITLE, RP_COLS, RP_KEY_NAME, ...
    platform.c               the calls, written for this machine (ROM routines, screen memory, BIOS)
    Makefile                 builds core/ + platform.c with this machine's kit
```

The rules for `core/` are at the top of `retro_platform.h`. They have to hold for seven compilers: cc65 (Atari,
C64, Apple), SDCC (CPC), z88dk (ZX), Open Watcom (PC), GCC (ST, Amiga), vbcc (Amiga, optional)
and C68 (QL).

## Exercise 1 - read the rules (read only)

```sh
sed -n '/Rules for core/,/platform.h defines/p' ../retro-workbench/template/core/retro_platform.h
```

For each rule, write one machine or compiler it protects, and guess what would happen without it. Which
rules are about the **compiler**, which about the **screen**, which about **memory**?

## Exercise 2 - one project, nine machines

```sh
mkdir -p sandbox/u24/nine/devkits && cd sandbox/u24/nine
for k in ../../../../development-kit-*; do ln -s ../$k devkits/; done
ls devkits
for k in devkits/*; do make -s -C $k new DIR=$PWD NAME=nine | grep -v "there already"; done
ls platforms
for m in $(ls platforms); do make -s -C platforms/$m && p=$(make -s -C platforms/$m program) && printf '%-12s %8s bytes  %s\n' $m $(wc -c < "$p") "${p#$PWD/}"; done
```

Why can one `for` loop make a project for nine machines? (Unit 23: what do all nine kits have in common?)
Sort the machines by program size. Why is the smallest program under 600 bytes and the ST's over 50 KB? Two
of the "programs" are much bigger than all others: what are they really?

## Exercise 3 - nine screens

```sh
cp core/main.c main.c.orig
for m in $(ls platforms); do echo "== $m"; make -s -C platforms/$m shot > /dev/null 2>&1; sed 's/ *$//; /^$/d' platforms/$m/build/shot.txt | head -4; done
```

While it runs (about six minutes): predict which lines will differ between the machines. Then compare every
screen with the C64's, the way the workbench's **Compare text screens** does:

```sh
clean() { sed 's/^ *//; s/ *$//; /^$/d' "$1" | grep -v -E "${2:-^$}"; }
for m in $(ls platforms); do echo "== $m"; diff <(clean platforms/c64/build/shot.txt '^HELLO FROM THE ') <(clean platforms/$m/build/shot.txt '^HELLO FROM THE ') && echo same; done
```

Which machines are not "same", and which line differs? Find the reason in their `platforms/<machine>/platform.h`.
Why does `clean` take away spaces at the *start* of a line too? (Look at the QL's screen from the first loop.)

## Exercise 4 - break a compiler rule

```sh
build_all() { for m in $(ls platforms); do if make -s -C platforms/$m > build-$m.log 2>&1; then printf '%s:ok ' $m; else printf '%s:FAIL ' $m; fi; done; echo; }
sed -i 's|    rp_init();|    rp_init();   // a C99 comment|' core/main.c
build_all
cp main.c.orig core/main.c
sed -i 's|    rp_print("\\nBYE.\\n");|    for (unsigned char i = 0; i < 3; i++)\n        rp_print("!");\n    rp_print("\\nBYE.\\n");|' core/main.c
grep -n "for (unsigned" core/main.c
build_all
grep -h -i -m2 error build-c64.log build-pc.log build-ql.log
cp main.c.orig core/main.c
```

Predict both `build_all` lines before you run them. The rules say "no // comments": what did the nine compilers
say? Is the rule wrong, or is there a reason to keep it anyway? The declaration inside `for` is C99: which
machines refused it, and which compilers are those? Three compilers, one mistake: which error message helps
you most (unit 22)?

## Exercise 5 - break a screen rule

```sh
sed -i 's|    rp_print("ON EVERY MACHINE.\\n\\n");|&\n    rp_print("THIS LINE HAS EXACTLY FORTY CHARACTERS!!\\n");\n    rp_print("Lower Case Here.\\n");|' core/main.c
grep -n "FORTY\|Lower" core/main.c
for m in zx-spectrum c64 atari-st; do make -s -C platforms/$m > /dev/null && make -s -C platforms/$m shot > /dev/null 2>&1; echo "== $m"; sed 's/ *$//' platforms/$m/build/shot.txt | sed -n '/FORTY/,/PRESS/p'; done
cp main.c.orig core/main.c
```

Three machines, three different results for the same 40 characters. Describe each. The C64 and the ST both have 40
columns (`RP_COLS`): why does only one of them show an empty line? Would `clean` from exercise 3 (and so the
workbench's comparison) notice that empty line? Lower case was against the rules: what did the three screens show?
The Apple II+ (1979) has no lower case at all, though the Apple IIe this course emulates has. What does that tell you
about where rules like this come from?

## Exercise 6 - a portable fix

An obvious fix for exercise 5 would be: print the long line, and add a `\n` only where `RP_COLS` isn't 40. Why would
that go wrong on the ST? Here is a fix that keeps to the rule instead (no line as wide as the screen):

```sh
sed -i 's|    rp_print("ON EVERY MACHINE.\\n\\n");|&\n    if (RP_COLS > 40)\n        rp_print("THIS LINE HAS EXACTLY FORTY CHARACTERS!!\\n");\n    else\n        rp_print("A LINE FOR 40 COLUMNS OR LESS\\n");|' core/main.c
build_all
grep -h -i -m2 warning build-c64.log
for m in zx-spectrum c64 ql; do make -s -C platforms/$m shot > /dev/null 2>&1; echo "== $m"; sed 's/ *$//' platforms/$m/build/shot.txt | sed -n '/MACHINE/,/PRESS/p'; done
cp platforms/ql/build/shot.png ../ql.png
cd ../../..
```

Which machines get the long line? cc65 warns "Result of comparison is always false" and "Unreachable code": why, and
why is that good news for a program that has to fit into a small machine? On the QL the empty line after "ON EVERY MACHINE." is missing
from the text. Open `sandbox/u24/ql.png`: is it missing on the screen? What does that tell you about `shot.txt`
(unit 20)?

## Check questions

1. What belongs in `core/`, what in `platforms/<machine>/`? Give one example of each from this unit.
2. Name the three compilers that refuse a declaration inside `for`, and the machines they build for.
3. Why are the screen rules stricter than the widest machine needs?
4. `RP_COLS` is a constant from `platform.h`. Why does an `if` on it cost nothing at run time?
5. A rule that every compiler you tested accepts breaking: drop it, or keep it? Give one reason for each side.
6. Which machine would you test first after a change to `core/main.c`, and why?

## If you get stuck

`../retro-workbench/template/core/retro_platform.h` (the rules), `../retro-workbench/platform/README.md` (where
the layer comes from: Quest of the Four and Retro Game Battle), and each machine's `platforms/<machine>/platform.c`
(how `rp_print` is done there). Write down which machine did what: that table is the result of this unit.
