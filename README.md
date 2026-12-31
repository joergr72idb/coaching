<img src="web/static/logo-256.png" alt="Coaching - from the bits up" width="160" align="right">

# Coaching - understanding what was built

> **Made with AI:** most of this course was written together with Claude, Anthropic's AI assistant:
> much of the text, the exercises and the web app. The idea, the testing and the decisions about
> what goes in are mine. If you'd rather not spend your time on AI-assisted work, that's completely
> fine - thanks for stopping by!

A course for trainees, built on real retro projects - and a refresher for
the trainer. Goal: understand the projects well enough to change, debug and explain them, also
without an AI assistant.

Why this course uses retro computers, and how all the projects fit together: [WHY.md](WHY.md).

**Start with [INTRO.md](INTRO.md)** (what the projects are, the rules), then the basics, then the
units. Each lesson: explanation -> something to do yourself -> questions to check understanding.
Answers and own notes go into `notes/` (`notes/B1.md` ... for the basics).

## Overview

| Part | Lessons | What |
|---|---|---|
| [Basics](#basics-first) | B1-B11 | numbers, logic, bytes, arithmetic, how a computer works, networks; voltage levels, datasheets, safe hands-on work; 6502 assembly; the logic analyser |
| [Programming](#programming-one-program-three-times-p1-after-b5-p3-after-b10) | P1-P3 | one program in BASIC, C and assembly |
| [Hands-on](#hands-on-an-arduino-uno-on-the-bench-h1-after-b1-h4-after-h3) | H1-H4 | an Arduino Uno with LEDs, a button, a shift register, a hex display |
| [Digital lab](#digital-lab-the-digitrainer-in-the-browser-d1-after-b2-then-in-order) | D1-D9 | from wires and gates to an adder, an ALU, a state machine, a comparator and a multiplexer |
| [The machines](#the-machines-after-b5) | S1-S9 | one lesson per machine: Atari 800XL, C64, CPC 6128, Apple IIe, QL, Atari ST, IBM PC/AT, ZX Spectrum, Amiga |
| [Units](#plan) | 1-35 | the real projects (1-16), then working like a project team (17-35): sudo, tags, three systems, tests, going public, docs, the workbench, one program on nine machines, looking inside a running program, a network through a serial cable, the OSI layers, tests that press the keys, a program without its source, a second processor that paints over yours, a chip whose registers can't be read, a fault found by measuring, a network adapter built from two boards, a server and its cheats, what "tested" really means |

68 lessons, all in English and German (`de/`), each with a notes template and a trainer sheet.

## In the browser

```sh
python3 web/serve.py                        # opens http://127.0.0.1:8080 - lessons, your notes beside them
python3 web/serve.py --add-user NAME        # create an account from the terminal (--role trainer for a trainer)
python3 web/serve.py --list-users
```

Everyone logs in. On the first start there are no accounts yet, and the page asks for the
trainer's account; the trainer then creates the trainees' accounts on the trainer page, which also
shows everyone's progress and notes, resets passwords, and adds the trainer sheets to each lesson.
Each person's notes and "done" marks are kept in `data/coaching.sqlite3` (not in git), so they can
log out and continue where they stopped; `notes/*.md` stay the empty templates. A lesson's answers
open once your notes for it have something in them. Lessons S1-S9 and the exercises of B10 have start buttons: the emulator opens with the right settings in its own window, with a terminal next to it (`web/launch.py` - a fixed list, one run per button). The flags switch between English and German
(`de/`). Only Python 3 is needed, nothing to install.

**A new notebook:** clone this repository, then `tools/prepare.sh --setup --desktop` puts every
project the course uses next to it (`--list` shows which), builds the kits and adds a "Coaching"
menu entry. The kits come with `get-kits.sh` from retro-getting-started, each at its newest tag,
the same way as for everyone else; `--workbench` adds VS Code with the Retro Workbench
(`get-workbench.sh`). Run it again any time to update; it never touches your notes.

**A course on another topic:** the web app knows nothing about retro computers - the groups,
menu pages and title come from `course.json`. [framework/](framework/README.md) has an empty
course to start from, a setup guide, a guide to writing lessons by hand
([framework/LESSONS.md](framework/LESSONS.md)) and `framework/coursetool.py` (`new`, `lesson`,
`check`, `update`, `logo`).

## Basics (first)

| # | Lesson |
|---|---|
| B1 | [Number systems](basics/B1-number-systems.md) - decimal, binary, hexadecimal |
| B2 | [Boolean algebra](basics/B2-boolean-logic.md) - gates, truth tables, De Morgan, active low, a real circuit from the FujiNet CPC |
| B3 | [Bits and bytes](basics/B3-bits-and-bytes.md) - masks, shifts, byte order, ASCII and its cousins |
| B4 | [Arithmetic](basics/B4-arithmetic.md) - binary adding, overflow, two's complement, BCD |
| B5 | [How a computer works](basics/B5-how-a-computer-works.md) - CPU, bus, memory map, a 6502 program by hand |
| B6 | [Networks](basics/B6-networks.md) - IP, ports, TCP/UDP, protocols, HTTP by hand |
| B7 | [Voltage and logic levels](basics/B7-voltage-and-logic-levels.md) - Ohm's law, when a 1 is a 1, 5 V vs 3.3 V, level shifters, pull-ups |
| B8 | [Schematics and datasheets](basics/B8-schematics-and-datasheets.md) - symbols, pin counting, reading a datasheet (74LVC245A), the CPC port |
| B9 | [Hands on](basics/B9-safe-hands-on.md) - rules at the table, the multimeter, power order, bring-up in stages (with the trainer) |
| B10 | [Assembly](basics/B10-assembly.md) - first 6502 programs in the emulator's debugger: step, flags, loops, the screen, subroutines (`tools/a8.sh`, `asm/`) |
| B11 | [The logic analyser](basics/B11-logic-analyser.md) - sampling, memory, triggers, a serial byte captured and decoded, reading the CPC's ROM read (with the trainer) |

Solutions: [basics/answers.md](basics/answers.md) - only after trying. B10 needs the Atari development kit next to this folder.

## Programming: one program three times (P1 after B5, P3 after B10)

| # | Lesson |
|---|---|
| P1 | [BASIC](programming/P1-basic.md) - lines, the ten words, `PEEK`/`POKE`; the sample program (fill the screen 4 times, timed), Atari against C64 |
| P2 | [C](programming/P2-c.md) - cc65, types, pointers; the sample program compiled: 60 times faster |
| P3 | [Assembly and C](programming/P3-assembly-and-c.md) - the sample by hand, counting cycles, reading the compiler's output, a C program with an assembly function |

The sample program in all its forms is in `prog/`; `tools/a8.sh` builds and runs it (`bas` for the
BASIC listing). Solutions: [programming/answers.md](programming/answers.md).

## Hands-on: an Arduino Uno on the bench (H1 after B1, H4 after H3)

| # | Lesson |
|---|---|
| H1 | [Counting in binary](hands/H1-binary-leds.md) - 8 LEDs count 0-255, the serial monitor in DEC/HEX/BIN; resistors; the port registers on the logic analyser |
| H2 | [Bits and a button](hands/H2-bits-and-button.md) - pull-up, active low, edges; contact bounce on the analyser and debouncing; bit masks |
| H3 | [Fewer wires](hands/H3-shift-register.md) - the 74HC595 from its datasheet: shift and storage register, 3 wires instead of 8, decoded as SPI |
| H4 | [Hex on two 7-segment displays](hands/H4-hex-display.md) - common anode or cathode found by test, two 595s in a chain, the segment table; outlook to the MFA |

The sketches are in `arduino/` (Arduino IDE, board Arduino Uno). Solutions: [hands/answers.md](hands/answers.md).

## Digital lab: the DigiTrainer in the browser (D1 after B2, then in order)

| # | Lesson |
|---|---|
| D1 | [First wires](digital/D1-first-wires.md) - switches, LEDs, a byte; a powered 74LS04, jack vs pin number; no GND, open TTL and CMOS inputs, short circuits - tried safely |
| D2 | [Four gates at once](digital/D2-gates.md) - AND, XOR, NAND, NOR in one setup; the 74LS02's odd pinout; the schematic view; no OR on the board, so OR three ways; XOR from four NANDs |
| D3 | [Adding with gates](digital/D3-adder.md) - half adder, full adder with a NAND-only carry, a 2-bit adder on the 7-segment display; parity, majority, the latch; how slow a ripple carry is |
| D4 | [The clock and a counter](digital/D4-counter.md) - clock by hand and running, edges, the 74LS293 as a 4-bit counter on the display; freeze with the latch; count to 9 with the asynchronous reset, glitches; a running light |
| D5 | [The ALU](digital/D5-alu.md) - the 74LS382: add, subtract, XOR/OR/AND on 4 bits; carry in and out, borrow and the 6502's `SEC`; carry vs overflow |
| D7 | [A traffic light](digital/D7-traffic-light.md) - (after D4) a state machine: counter = state, gates = lamps; formulas from the state table; pedestrians, longer phases, night mode with every gate on the board |
| D8 | [Comparing numbers](digital/D8-comparing.md) - (after D5) equal from XOR + NOR, why greater starts at the high bit, a comparator from the ALU's A − B; the hardware behind `CMP`, `JZ`, `JC`; a combination lock = an address decoder |
| D9 | [The multiplexer](digital/D9-multiplexer.md) - (after D4) two sources, one output; one bit from three NANDs; four bits built four ways (NAND-NAND, NOR-NOR, AND-OR); scanning displays, the mux as a lookup table, buses and tri-state |

The DigiTrainer runs at <https://manibecker.github.io/DigiTrainer/> (by Mani Becker, MIT licence); example circuits in `digital/projects/`. Solutions: [digital/answers.md](digital/answers.md).

## The machines (after B5)

| # | Lesson |
|---|---|
| S1 | [Atari 800XL](systems/S1-atari-800xl.md) - four chips, the display list, shadow registers |
| S2 | [Commodore 64](systems/S2-commodore-64.md) - VIC-II, SID, colour RAM, a negative `FRE(0)` |
| S3 | [CPC 6128](systems/S3-cpc-6128.md) - the Z80's two address spaces, the screen layout, `EVERY` |
| S4 | [Apple IIe](systems/S4-apple-iie.md) - slots, soft switches, the interleaved screen, the monitor |
| S5 | [Sinclair QL](systems/S5-sinclair-ql.md) - 32 bits inside, 1 MB, multitasking, the FujiNet ROM board |
| S6 | [Atari ST](systems/S6-atari-st.md) - the 68000 with a 16-bit bus, big-endian, bombs, bitplanes, a look inside with the debugger |
| S7 | [IBM PC/AT](systems/S7-ibm-pc-at.md) - the open design, segment:offset, the 640 KB, BIOS and DOS, a FujiNet with a driver |
| S8 | [ZX Spectrum](systems/S8-zx-spectrum.md) - the ULA, keywords on the keys, attributes and colour clash, the Spectranet |
| S9 | [Amiga](systems/S9-amiga.md) - three custom chips and chip RAM, the copper, Exec's multitasking, address 4, AROS; a look inside with the debugger port |

Each machine starts straight into its BASIC with `tools/machine.sh atari|c64|cpc|apple2|ql|zx` (the
kits next to this folder); `tools/machine.sh amiga` boots the Amiga into a shell, with its debugger port open; `tools/machine.sh st` starts the Atari ST's desktop, `tools/machine.sh pc`
boots the PC/AT into DOS. Solutions: [systems/answers.md](systems/answers.md).

**For the trainer:** [trainer/](trainer/README.md) - one sheet per lesson: time, what to bring,
the opening, typical mistakes, and how to tell it landed.

## Plan

Units 1-16 each take one project apart: how it works, in bytes and in code. Units 17-27 are about the work around
the projects - what a setup may do, how versions are tested and published, how docs and tests are written for
others, how one program runs on all nine machines, how to find a bug while it runs, and how to test a connection from the cable upwards. Most of 17-27 use `../retro-workbench` and
`../retro-getting-started`.

| # | Unit | Status |
|---|---|---|
| 1 | [The `make shot` loop](units/01-make-shot-loop.md) - how the AI "sees" a program without a screen | started 2026-11-16 |
| 2 | [The Atari demo](units/02-atari-demo.md) - display list, DLI, VBI, POKEY; change a line and watch it | new 2026-12-05 |
| 3 | [Git: subtrees and rewriting history](units/03-git-subtrees.md) - the kits inside RGB, a sandbox to try it | new 2026-12-05 |
| 4 | [Ports and instances](units/04-ports-and-instances.md) - why the BBS was never hurt | new 2026-12-05 |
| 6 | [The Blues BBS and CPC TELNET](units/06-bbs-and-telnet.md) - a call in bytes: telnet commands, line ends, the clock that wraps | new 2026-12-05 |
| 7 | [Quest of the Four](units/07-quest-protocol.md) - one protocol, four machines: handshake, binary frames, the platform contract | new 2026-12-05 |
| 8 | [NEON GRID](units/08-neon-grid-server.md) - a game server: fair moves, a steady tick, safe passwords | new 2026-12-05 |
| 9 | [Retro Tron Battle](units/09-retro-tron-battle.md) - two front doors (TCP, HTTP polling), the latency equalizer, lessons from the show | new 2026-12-05 |
| 10 | [Retro Game Battle](units/10-retro-game-battle.md) - games as plugins: write the coin race yourself | new 2026-12-05 |
| 11 | [Atari XL MQTT](units/11-atari-mqtt.md) - MQTT by hand from BASIC, with a pretend broker (`tools/fake_broker.py`) | new 2026-12-05 |
| 13 | [The C64 kit](units/13-c64-kit.md) - IEC over TCP, ASCII vs PETSCII, raster IRQs | new 2026-12-05 |
| 14 | [The CPC kit](units/14-cpc-kit.md) - the M4's commands, little-endian bytes, the memory map | new 2026-12-05 |
| 15 | [The Apple II kit](units/15-apple2-kit.md) - FujiNet inside the emulator, ProDOS disks, raster without colour registers | new 2026-12-05 |
| 16 | [Three ways to code with an AI](units/16-coding-with-ai.md) - chat and copy-paste, the agent with the `make shot` loop, MCP: the agent at the emulator's controls (`tools/mcp_talk.py`) | new 2026-12-09 |
| 17 | [Root, sudo and "Permission denied"](units/17-root-and-sudo.md) - users and owners, what `sudo` does, why the setups refuse to run as root, the `#` prompt in WSL | new 2026-12-26 |
| 18 | [Tags and releases](units/18-tags-and-releases.md) - branch vs tag, the kits' tested sets, how the newest tag is found (`sort -V`), checking a release with `sha256sum -c` | new 2026-12-26 |
| 19 | [One script, three systems](units/19-one-script-three-systems.md) - Linux, macOS and WSL: the kits' real bugs (`/private/var`, a folder named like a target, `sed -i`, spaces in paths, CR LF) recreated on Linux | new 2026-12-26 |
| 20 | [Testing in layers](units/20-testing-in-layers.md) - unit, integration, end to end, by hand: what each catches; breaking code on purpose (mutations), closing a gap with a new test, exit code vs a real check | new 2026-12-26 |
| 21 | [Going public](units/21-going-public.md) - what a public repository shows (all history), the checklist from the real switch, leaks found in old versions, `.gitignore` too late, a clean history before publishing, licences | new 2026-12-26 |
| 22 | [Writing docs for strangers](units/22-docs-for-strangers.md) - what readers really do, five rules from the guide's changes after the WSL test, error messages as documentation, finding a real gap, the silent stranger test | new 2026-12-26 |
| 23 | [The workbench as course environment](units/23-workbench-course-environment.md) - every button is a kit command (`retrokit.json`), a two-machine project by hand, a committed reference as answer key, comparing machines, ignore patterns and what they hide | new 2026-12-26 |
| 24 | [One program on nine machines](units/24-one-program-nine-machines.md) - the portable core and the machine layer, one project built and shot on all nine, which rules a compiler really enforces, three ways a screen breaks, a fix that keeps to the rule | new 2026-12-26 |
| 25 | [Inside a running program](units/25-inside-a-running-program.md) - a variable changes and no line changes it: label files, a breakpoint on a write, the same bug visible on the C64 and hidden on the ST, a fix or only a move, the workbench's inspector going from C line to C line, a problem report that gives nothing private away | new 2026-12-28, updated 2026-12-29 |
| 26 | [A network through a serial cable](units/26-network-through-a-serial-cable.md) - SLIP by hand, who notices a damaged packet, a real TCP/IP stack on the emulated ST, the maths of a slow line, a terminal server from the 1990s and its settings, three real cases with their wrong turns | new 2026-12-28 |
| 27 | [Seven layers, nine machines](units/27-seven-layers-nine-machines.md) - the OSI model with our own projects: one real game packet taken apart envelope by envelope, which computer does which layer, four real faults tested from the bottom up, and where the model doesn't fit | new 2026-12-28 |
| 28 | [Write a test, see it fail, fix it](units/28-write-a-test-see-it-fail.md) - the test before the program: one rule, three machines, red on two of them; a test that is green too early, half a fix that only the ST believes, breaking the program to test the tests, red without a bug, the workbench's test scripts | new 2026-12-29 |
| 29 | [The red button](units/29-the-red-button.md) - inside a finished program without its source, as with the Turbo-Freezer of 1987: finding the lives by comparing, numbers that aren't stored as shown, switching off one instruction, side effects of a cheat, three changed bytes in the file, what one may do and whom a score server can believe | new 2026-12-29 |
| 30 | [The second painter](units/30-the-second-painter.md) - the program writes red and the Amiga stays black: who writes into a chip last, the copper and its list, two bytes that change the picture for good, a flag without any CPU time, the repair at the owner of the value, a tone an octave too low | new 2026-12-30 |
| 31 | [The ninth bit](units/31-the-ninth-bit.md) - a firefly that never reaches the moon and a chime that sounds only once: a value in two registers, a repair that moves somebody else's sprite, pictures as bytes, the key that nobody lets go, two voices played from the terminal, a sound chip that can't be asked, shadow registers | new 2026-12-30 |
| 32 | [Junk on the line](units/32-junk-on-the-line.md) - half of all answers fail on a real laptop: bets before the measurement, too many bytes instead of too few, the fault rebuilt in a program, a half repair that passes the test and delivers wrong data without an error, the test that would have found it | new 2026-12-31 |
| 33 | [Four wires](units/33-four-wires.md) - a serial FujiNet from an ESP32-S3 board and an RS232 module: levels and wires on paper, what the flash tool overwrites and what it doesn't, reading a boot log, onto the Wi-Fi, bring-up at an old PC, the board that started for ever | new 2026-12-31 |
| 34 | [Never trust the client](units/34-never-trust-the-client.md) - cheating on your own copy of a high score server, then guarding it: valid or true, a robot that throws everybody out, a rule that hits the honest, a secret that isn't one, two walls against foreign HTML, the server as referee | new 2026-12-31 |
| 35 | [Says who?](units/35-says-who.md) - five kinds of claims in a README, a number that was copied instead of counted, a test for it, "no errors found" in an empty log, two boards mixed up, limits written so that they help | new 2026-12-31 |

Suggested order: 4 first (it keeps instances apart in all the others), then 17 (before running any setup yourself), 1, 16, 2, 13, 14, 15 (the
kits), 11, 6, 9, 10, 7, 8, 3, 18 (after 3), 19 (after 17 and 18), 20 (after 1 and 18), 21 (after 3 and 18), 22 (after 17), 23 (after 1 and 18), 24 (after 23), 25 (after 16 and 23), 26 (after B6 and S6), 27 (after 7 and 26), 28 (after 20 and 23), 29 (after B10 and 25), 30 (after S9 and 25), 31 (after S2 and 25), 32 (after 26), 33 (after B9 and 26, with 32), 34 (after B6 and 7), 35 (after 20 and 22).

More units can be added as questions come up.

## Where things are

- Ports: [PORTS.md](PORTS.md) - every web interface, game server, emulator link and test server, and where two share a port

- Atari kit: `../development-kit-atari-xl-and-fujinet` (demo: `samples/demo.c`, `demo.s`, `demo.cfg`)
- C64 / CPC / Apple II kits: `../development-kit-*`
- Retro Game Battle: `../retro-game-battle` (hands-free test: `tools/handsfree_test.sh`)
- Blues BBS: `../atari-fujinet-berlin-blues-bbs` (no longer runs all the time since December 2026; exercises use the test instance on port 6503)
- CPC TELNET: `../cpc-telnet`; Quest of the Four: `../quest-of-the-four`; NEON GRID: `../neon-grid`
- QL kit: `../development-kit-ql-and-fujinet` (public)
- Amiga kit: `../development-kit-amiga-and-fujinet` (public)
- PC kit: `../development-kit-pc-and-fujinet`; ZX Spectrum kit: `../development-kit-zx-spectrum-and-spectranet` (both public)
- Retro Workbench: `../retro-workbench` (the VS Code extension, its tests and release; units 18-24); the getting-started guide with `get-kits.sh` and `get-workbench.sh`: `../retro-getting-started` (units 17-19, 21, 22); `tools/prepare.sh` uses both
- Atari XL MQTT: `../atari-xl-mqtt`; Retro Tron Battle / Retro Game Battle: `../retro-tron-battle`, `../retro-game-battle`
- `tools/machine.sh`: the nine machines in a window, in BASIC, on the desktop (the ST), in DOS (the PC/AT) or in a shell (the Amiga) (S1-S9)
- `arduino/`: the Uno sketches of H1-H4 - `h1_count`, `h1_fast`, `h2_button`, `h2_debounce`, `h3_shift`, `h3_myshift`, `h4_segtest`, `h4_hex`
- `prog/`: the sample program of P1-P3 - `fill.bas` (Atari), `fill64.bas` (C64), `fill.c`, `fillasm.s`, `fillmix.c` + `fillfn.s`; `tools/a8.sh` builds and runs assembly, C and (with `bas`) a BASIC listing
- Atari ST kit: `../development-kit-atari-st-and-sting`; the Quest of the Four ST client: `../quest-of-the-four/clients/atarist`
- `tools/fake_broker.py`: a pretend MQTT broker on 127.0.0.1:18830 for unit 11 (prints, forwards nothing)
- `tools/make_logo.py`: makes the logo in `web/static/` from a photo (pixel art in the C64's 16 colours; the frame spells COACHING in bits)
- `tools/webtest.py`: tests the web app end to end in a temporary copy (accounts, every page in both languages, notes, answers, trainer views, start buttons, then an empty course made with the framework) - your own data is never touched; run it after changing anything in `web/`
- `tools/mcp_talk.py`: talk to a kit's MCP server by hand and see every JSON line (unit 16)
- `tools/project_tests.js`: runs the tests of a workbench project in the terminal, without VS Code (unit 28)
- `sandbox/` (not in git): unit 3's practice repositories, practice copies of the Quest, RTB and RGB servers (their results never reach the real files)

## Thanks

This course teaches with other people's work. Thank you to all of them - many gave it away for free,
some over decades:

**Used directly in the lessons**
- [DigiTrainer](https://github.com/ManiBecker/DigiTrainer) by Mani Becker: the digital lab D1-D9, in the browser.
- [LogicAnalyzer](https://github.com/gusmanb/logicanalyzer) by Agustín Gimenez Bernad (gusmanb): the
  analyser board, its firmware and its program (B11, the bench lessons).
- [Arduino](https://www.arduino.cc/) (the IDE, `arduino-cli`, the Uno) and the
  [Raspberry Pi Pico](https://www.raspberrypi.com/products/raspberry-pi-pico-2/) (the bench lessons).

**The connections**
- [FujiNet](https://fujinet.online/) - Thomas Cherryhomes and the whole FujiNet community.
- [Meatloaf](https://github.com/idolpx/meatloaf), Duke's [M4 board](https://github.com/M4Duke/M4examples),
  Dylan Smith's [Spectranet](https://github.com/spectrumero/spectranet), and
  [STinG](https://github.com/th-otto/STinG) by Peter Rottengatter and Ronald Andersson.

**Through the kits**
- Every compiler, emulator and tool in the nine development kits (cc65, SDCC, z88dk, GCC, vbcc, C68,
  Open Watcom, atari800, VICE, AppleWin, CPCSyntaxError, Fuse, Hatari, sQLux, 86Box, FS-UAE and more):
  each kit's README names them and their authors in "Built on the work of others".

**The books**
- The authors of the manuals and books the lessons cite by title and page - among them *De Re Atari*,
  the *Commodore 64 Programmer's Reference Guide*, *64 Intern*, the CPC firmware guides, the QL
  *Technical Guide* and the Apple IIe references. They are not in this repository: find them in
  libraries and on archive.org.

## Licence

The course - texts, exercises, the web app, the framework and the tools: MIT (see [LICENSE](LICENSE)).
The kits, games and other projects it uses have their own licences, each in its repository.
