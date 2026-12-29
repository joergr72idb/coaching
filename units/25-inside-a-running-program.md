# Unit 25: Inside a running program - finding a bug you can't see in the code

A shot shows *that* a program is wrong. It doesn't show *when* it went wrong, or who did it. For that you stop the
program while it runs and look at its variables. The Retro Workbench has an
**inspector** that does this with your program's own names and C lines, on all nine machines. This unit hunts one real kind of bug:
a variable changes, and no line of the program changes it. You find it by hand first, then with the inspector, and at
the end you write a problem report that gives nothing private away. Answers go into `notes/25.md`.

**When:** after B10 (stop, step, registers), unit 16 (`tools/mcp_talk.py`) and unit 23 (the project). You need the C64
kit and the Atari ST kit (both v1.8 or newer) set up, and `../retro-workbench`. Exercise 6 needs VS Code with
the workbench 0.1.10 or newer (`tools/prepare.sh --workbench` fetches the newest). Stay in the course folder for all
commands; only exercise 7 changes it.

## Names, addresses, and who keeps the list

The machine knows no `lives`. It knows address `$112C`. The linker decided that number, and it can write its list into
a file: a **label file** (`build/NAME.lbl`) or a **map**. With that file a debugger translates both ways: you say
`lives`, it reads `$112C`; it reads `$0840`, you see `hit`. The projects from `make new` write that file at every
build, and beside it `build/NAME.lines`: which address belongs to which line of your C source. Exercise 6 uses that one.

## Exercise 1 - a program that is wrong

```sh
P=$PWD/sandbox/u25/lives
mkdir -p $P/devkits
ln -sfn ../../../../../development-kit-c64-and-fujinet ../../../../../development-kit-atari-st-and-sting $P/devkits/
for k in $P/devkits/*; do make -s -C $k new DIR=$P NAME=lives > /dev/null; done
cat > $P/core/main.c <<'END'
/* Every key is a hit: 9 bonus points. Room for four of them. Nobody loses a life here. */
#include "retro_platform.h"

unsigned char bonus[4];
unsigned char lives;
unsigned char turn;

void hit(unsigned char points)
{
    bonus[turn] = points;
    ++turn;
}

int main(void)
{
    static char line[] = "TURN 0  LIVES 0\n";

    rp_init();
    rp_clear();
    lives = 3;
    turn = 0;
    while (rp_wait_key() != RP_KEY_ENTER) {
        hit(9);
        line[5] = '0' + turn;
        line[14] = '0' + lives;
        rp_print(line);
    }
    rp_exit();
    return 0;
}
END
for m in c64 atari-st; do make -s -C $P/platforms/$m; done
```

Two compilers, no error, no warning. Read the program: which line changes `lives`, and how often does it run? Write down
what the screen should show after six keys. Then press six keys on both machines:

```sh
for m in c64 atari-st; do make -s -C $P/platforms/$m shot SHOT_MS=10000 KEYS='wait 6000ms; type ABCDEF' > /dev/null 2>&1; echo "== $m"; sed 's/ *$//; /^$/d' $P/platforms/$m/build/shot.txt; done
```

The C64 shows two strange things. Which lines, and what is `:` doing there? (B3: which character comes after `9`?)
The ST shows neither. Before you read on: is the program correct on the ST?

## Exercise 2 - where the variables live

```sh
for m in c64 atari-st; do echo "== $m"; grep -E '\._(bonus|lives|turn|hit)$' $P/platforms/$m/build/lives.lbl | sort -u; done
```

Draw the variables as a row of boxes, one per byte, for each machine: `bonus` has four, the others one. Now write
`bonus[4]` and `bonus[5]` into your drawing (C counts from 0). Which boxes do they hit on the C64? Which don't they hit
on the ST? Write down your suspicion in one sentence: *who* changes `lives`, and *when*?

## Exercise 3 - catch it in the act

A suspicion is not proof. Stop the C64 in the moment somebody writes to `lives`. In a **second terminal**, in the course
folder, start the program without a window, and leave it running:

```sh
make -s -C ../development-kit-c64-and-fujinet mcp MCP_HIDDEN=1 PROGRAM=$PWD/sandbox/u25/lives/platforms/c64/lives.prg
```

In the first terminal:

```sh
c64() { python3 tools/mcp_talk.py ../development-kit-c64-and-fujinet/tools/c64_mcp.py load_labels "{\"path\": \"$P/platforms/c64/build/lives.lbl\"}" "$@" | sed -n '/^   /p'; }
c64 breakpoint '{"action": "add", "addr": "hit"}' type_text '{"text": "A"}' wait_for_stop '{"timeout_ms": 5000}' read_memory '{"addr": "bonus", "length": 6}' disassemble '{"count": 8}'
```

It stopped at the first instruction of `hit`. Name each of the six bytes. Find the line `bonus[turn] = points;` in the
assembler code: which instruction writes, and what is in `Y`? Does anything there check whether `Y` is below 4?

That breakpoint asks "when do we get *here*?". The next one asks a better question, "who writes *there*?":

```sh
c64 breakpoint '{"action": "clear"}' breakpoint '{"action": "add", "watch": "write:lives"}' continue type_text '{"text": "BCDE"}' wait_for_stop '{"timeout_ms": 8000}' history '{"count": 3}' read_memory '{"addr": "bonus", "length": 6}'
```

Four keys were typed, and nobody stopped for the first three. Who wrote to `lives`? Read the last line of the history: `A`, `Y`,
and the address that comes out. (The debugger may show another name than `bonus` for that address: two names can have
one address, and it takes one of them.) Then let it run on and press one more key:

```sh
c64 breakpoint '{"action": "clear"}' continue type_text '{"text": "F"}' run_frames '{"frames": 20}' read_memory '{"addr": "bonus", "length": 6}' screen_text
c64 quit
make -s -C ../development-kit-c64-and-fujinet stop
```

Explain the last byte: `turn` was 5, then `bonus[5] = 9`, then `++turn`. What is `TURN :` now?

## Exercise 4 - the same bug, hiding

The ST printed the right lives. Did it write past the end too? One thing is different: the C64 loads every program to
the same address, so the label file is right as it is. TOS loads a program wherever there is room, and the label file
counts from 0. First you have to ask the machine where the program is. Second terminal:

```sh
make -s -C ../development-kit-atari-st-and-sting mcp MCP_HIDDEN=1 PROGRAM=$PWD/sandbox/u25/lives/platforms/atari-st/build/LIVES.TOS
```

First terminal, when the second one says "Hatari runs" (then wait ten seconds, the ST has to boot):

```sh
st() { python3 tools/mcp_talk.py ../development-kit-atari-st-and-sting/tools/st_mcp.py "$@" | sed -n '/^   /p'; }
st type_text '{"text": "ABCDEF"}' wait '{"ms": 1500}' pause
BASE=$(st debug '{"command": "info basepage"}' | sed -n 's/.*Text segment *: 0x//p')
TURN=$(sed -n 's/^al \([0-9a-f]*\) \._turn$/\1/p' $P/platforms/atari-st/build/lives.lbl | head -1)
printf 'program at $%X, turn at $%X + $%X = $%X\n' 0x$BASE 0x$BASE 0x$TURN $((0x$BASE + 0x$TURN))
st read_memory "{\"addr\": \"\$$(printf %X $((0x$BASE + 0x$TURN)))\", \"length\": 8}"
grep -A3 '\._bonus$' <(sort -u $P/platforms/atari-st/build/lives.lbl)
st quit
```

Name all eight bytes. Whose memory do the last two 9s sit in? What could a player notice on the ST, and when? Say why
"it works on my machine" is the more dangerous of the two results.

## Exercise 5 - fix it, and prove it

```sh
sed -i 's|^    bonus\[turn\] = points;|    if (turn >= sizeof bonus)\n        return;\n&|' $P/core/main.c
sed -n '/^void hit/,/^}/p' $P/core/main.c
for m in c64 atari-st; do make -s -C $P/platforms/$m && make -s -C $P/platforms/$m shot SHOT_MS=10000 KEYS='wait 6000ms; type ABCDEF' > /dev/null 2>&1; echo "== $m"; sed 's/ *$//; /^$/d' $P/platforms/$m/build/shot.txt; done
```

Both screens are the same now. Two other "fixes" come to mind: `bonus[8]` instead of `bonus[4]`, or declaring `lives` *before*
`bonus`. For each one: what would the C64 show after six keys, and what after twelve? (Draw the boxes again.) Which of the three
removes the bug, and which only move it? How would you prove the real fix with exercise 3's second breakpoint: what should
`wait_for_stop` say?

## Exercise 6 - the same with the inspector

Put the bug back (take the two new lines out of `hit`), and give the workbench a project file:

```sh
sed -i '/turn >= sizeof bonus/,/return;/d' $P/core/main.c
cat > $P/retroworkbench.json <<'END'
{
  "retroworkbench": "0.1",
  "name": "Lives",
  "machines": {
    "c64":      { "dir": "platforms/c64",      "build": "make", "program": "platforms/c64/lives.prg" },
    "atari-st": { "dir": "platforms/atari-st", "build": "make", "program": "platforms/atari-st/build/LIVES.TOS" }
  }
}
END
for m in c64 atari-st; do make -s -C $P/platforms/$m; done
```

Open `sandbox/u25/lives` in VS Code with the workbench and trust the folder.

1. In the menu of the Commodore 64: **Open the inspector**, then **Start emulator**. Add `lives`, `turn` (1 byte each) and `bonus`
   (4 bytes) to **Watch**.
2. Add a breakpoint on `hit` while the program runs. Then click into the emulator's window and press a key. What appears by
   itself, and which C line is it? Press **Open** next to `hit`: where does it take you?
3. **Continue**, next key, until the machine has stopped for the *fifth* time. `lives` is still 3. Now don't press Continue, press
   **Next line**: once, look, and once more. A value that changed gets a colour. Which C line was marked just before `lives`
   changed? Exercise 3 needed the assembler code for that answer. And if you had only pressed Continue: at which stop would you
   have seen it?
4. Go on with **Next line**: out of `hit`, through `main`, until the marked line is the `while`. Press it once more and wait a few seconds.
   What does the inspector say, and what is the program doing? Give it what it waits for, in the emulator's window. Then press Next line on
   the line `hit(9);`. It runs a called function as a whole: so why does it stop inside `hit` here?
5. The inspector's breakpoints wait for a place in the program, not for a write. **Call an MCP tool** in the machine's menu reaches
   the other kind: tool `breakpoint`, arguments `{"action": "add", "watch": "write:$112C"}` (your address of `lives`).
6. Close the C64 and open the inspector on the Atari ST. Type `lives`, `turn`, `bonus` and `bonus+4` (2 bytes) into **Watch**, tick
   **every second**, and press six keys. What does `bonus+4` show? You typed names, no addresses: which work from exercise 4 did the
   inspector do for you?
7. On the ST a breakpoint on `hit` never stops, although every key is a hit. Ask the compiler why:

```sh
../development-kit-atari-st-and-sting/opt/cross/bin/m68k-atari-mintelf-gcc -O2 -m68000 -I$P/core -I$P/platforms/atari-st -S -o - $P/core/main.c | grep -E 'jsr|bsr'
```

These are all the calls in `main.c` after compiling (`(%a2)` and `(%a3)` are `rp_wait_key` and `rp_print`, their addresses
kept in registers). Which one is missing, and where did its code go?

8. The function is gone, its *lines* are not. In the inspector: remove the breakpoints, add one on `main.c:10`, and press a key.
   At how many places did the inspector set it? In which function does the machine stop, and what does that say about step 7?

## Exercise 7 - a report that gives nothing away

When it's the *workbench* or a kit that goes wrong, somebody else has to find the bug, without your computer. **Report a
problem** (the `...` menu above the machines) packs versions, checks, logs and the last shot into one zip, takes personal things
out, opens the report for you, and sends nothing. Here is a log from Anna, who doesn't exist:

```sh
cd sandbox/u25
cat > log.txt <<'END'
Anna's report: the shot fails since this morning
make: Entering directory '/home/anna/retro/development-kit-c64-and-fujinet'
host annas-laptop, user anna, mail anna@example.org
SSID="Villa Kunterbunt" password=Sommer2026
FujiNet web UI http://127.0.0.1:8001/ - TNFS server 192.168.178.23
Anna Beispiel, Musterweg 5
END
cat > clean.js <<'END'
const fs = require('fs');
const { clean } = require('../../../retro-workbench/extension/src/report.js');
const me = { home: '/home/anna', user: 'anna', host: 'annas-laptop' };
process.stdout.write(clean(fs.readFileSync('log.txt', 'utf8'), me));
END
```

Mark everything in `log.txt` that shouldn't leave Anna's computer. Then run the workbench's own cleaner over it:

```sh
../../../retro-workbench/extension/tools/node.sh clean.js
cd ../..
```

What did it take out, and which address did it leave in, on purpose? What did it miss, and why can't a program know that?
So who has to read the report before it goes out? Then write the first part yourself, for the bug of this
unit, in three sentences: what you did, what you expected, what came instead.

## Check questions

1. What does a label file contain, and who writes it?
2. A breakpoint on an address and a breakpoint on a *write*: which question does each one answer?
3. Why does the same C program put `lives` behind `bonus` on one machine and in front of it on another? Is one of the
   compilers wrong?
4. Why does the C64's label file fit as it is, and the ST's doesn't?
5. "The screen is right on the ST, so the ST version is fine." What do you answer?
6. A breakpoint never stops. Name two possible reasons that are not "the function isn't needed".
7. A cleaner takes names and passwords out of a report. Why do you still read it?
8. **Step**, **Next line** and **Continue**: how far does each one run? Which of them did find the line that changed `lives`?

## If you get stuck

`../retro-workbench/extension/README.md` ("Open the inspector", "Report a problem"), the comments at the top of
`../retro-workbench/extension/src/symbols.js` (which label files there are) and `relocate.js` (how it finds a program
in memory), and B10 for stepping and registers.
