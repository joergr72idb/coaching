# Introduction: the retro projects

Welcome. This folder is a course built around real projects: programs, games, tools and
hardware for home computers from the 1980s - the **Atari 800XL**, the **Commodore 64**, the
**Schneider/Amstrad CPC 6128**, the **Apple IIe**, the **Sinclair QL** and the **Atari ST** - and in some projects an
**IBM PC/AT** with DOS and the **ZX Spectrum**. Your trainer brings some of these machines to work; the exercises use emulators on the PC, so you can practise without the
hardware too.

Why old computers? Because everything in them is small enough to see. An 8-bit computer has
64 KB of memory, one processor running at 1-4 MHz, and every chip is documented. What you learn
here - bits and bytes, logic, buses, protocols - is exactly what runs inside a modern PC or phone,
just a few million times bigger and hidden under many layers. More in [WHY.md](WHY.md).

## How the course is built

1. **Basics** (`basics/`, B1-B9): number systems, Boolean algebra, bits and bytes, arithmetic, how
   a computer works, networks - then hardware: voltage and logic levels, schematics and
   datasheets, and safe work at the table (B9 only with the trainer); and B10, first programs in 6502
   assembly, step by step in the emulator's debugger; and B11, the logic analyser (with the trainer). Start here. Solutions are in `basics/answers.md` - try first.
2. **Programming** (`programming/`, P1-P3): one small program written three times - in BASIC, in C
   and in assembly - and measured: what each language costs and gains. P1 after B5, P3 after B10.
3. **Hands-on** (`hands/`, H1-H4): an Arduino Uno on the bench - a byte on 8 LEDs, a button, a
   shift register, hex on two 7-segment displays, all watched with the logic analyser. The sketches
   are in `arduino/`. H1 after B1.
4. **Digital lab** (`digital/`, D1-D9): gates and chips wired in the browser, on the DigiTrainer - a
   simulator of an old school trainer for digital electronics. Power, open inputs, short circuits:
   what goes wrong on a real bench, tried safely; then every gate built from the others, an adder, a counter and an ALU; D7 builds a traffic light as a state machine, D8 a comparator and D9 a multiplexer. D1 after B2.
5. **The machines** (`systems/`, S1-S9): one lesson per computer - its story, its chips, its memory
   map, what makes it special, and its BASIC (or, on the ST, its desktop and a debugger; on the PC/AT, DOS; on the Amiga, a shell and its debugger port) in the emulator (`tools/machine.sh`). After B5.
6. **Project units** (`units/`, 1-24): one project each, taken apart with real code, real bytes and
   exercises. Each assumes the basics.
7. **Notes** (`notes/`): one file per unit for your predictions and answers. Write the prediction
   **before** you run anything - that's where the learning happens.

The order and the status of each unit are in [README.md](README.md).

## The machines and how they get online

None of these computers had networking in the 1980s. Modern add-ons give them WiFi:

| Computer | Network add-on | How it's connected |
|---|---|---|
| Atari 800XL | **FujiNet** | on the serial bus (SIO), where the disk drive sits |
| Commodore 64 | **FujiNet** / **Meatloaf** | on the serial bus (IEC), as a "disk drive" |
| Apple IIe | **FujiNet** | on the SmartPort |
| Schneider CPC 6128 | **M4 board**; a FujiNet for the CPC is being built | on the expansion port |
| Sinclair QL | a FujiNet for the QL is being built | on the ROM cartridge port |
| Atari ST | a FujiNet for the ST is being built; STinG planned | on the serial port (RS-232) |
| IBM PC/AT (DOS) | **FujiNet** with the DOS driver `FUJINET.SYS` | on the serial port (COM1) |
| ZX Spectrum | **Spectranet** (an Ethernet card, not a FujiNet); a library offers it the FujiNet calls | on the expansion connector |

FujiNet is an open-source project: an ESP32 microcontroller that pretends to be disk drives, a
printer, a modem and a network card at the same time. On the PC there is **FujiNet-PC**, the same
firmware as a normal program - that's what the emulators use.

All nine side by side (details in S1-S9):

| | Atari 800XL | Commodore 64 | CPC 6128 | Apple IIe | Sinclair QL | Atari ST | IBM PC/AT | ZX Spectrum | Amiga 500 |
|---|---|---|---|---|---|---|---|---|---|
| Year | 1983 | 1982 | 1985 | 1983 | 1984 | 1985 | 1984 | 1982 | 1987 (A1000: 1985) |
| CPU | 6502C, 1.77 MHz | 6510, 0.98 MHz | Z80A, 4 MHz | 6502/65C02, 1.02 MHz | 68008, 7.5 MHz | 68000, 8 MHz | 80286, 6/8 MHz | Z80A, 3.5 MHz | 68000, 7.09 MHz |
| Data bus / addresses | 8 bit / 64 KB | 8 bit / 64 KB | 8 bit / 64 KB (+ I/O space) | 8 bit / 64 KB | 8 bit / 1 MB (32-bit registers) | 16 bit / 16 MB (32-bit registers) | 16 bit / 1 MB under DOS (16 MB in protected mode, + I/O space) | 8 bit / 64 KB (+ I/O space) | 16 bit / 16 MB (32-bit registers) |
| RAM | 64 KB | 64 KB | 128 KB | 64 KB (128 KB) | 128 KB | 512 KB / 1 MB | 256-512 KB (DOS: up to 640 KB) | 16 / 48 KB | 512 KB chip RAM (+ 512 KB) |
| Graphics | ANTIC + GTIA | VIC-II | Gate Array + CRTC | logic chips | ZX8301 | Shifter | a card (CGA) | ULA | Agnus + Denise (copper, blitter) |
| Sound | POKEY, 4 voices | SID, 3 voices | AY, 3 voices | a speaker | beeps (8049) | YM2149, 3 voices | a speaker | a beeper (1 bit) | Paula, 4 voices (samples) |
| BASIC | Atari BASIC | BASIC V2 | Locomotive BASIC | Applesoft | SuperBASIC | none in ROM: the GEM desktop | DOS from disk (IBM's own: a BASIC in ROM) | Sinclair BASIC (keywords on the keys) | none in ROM: Kickstart, Workbench from disk |
| Storage | 1050 disk (SIO) | 1541 disk (IEC) | 3" disk built in | Disk II | 2 Microdrives built in | 3.5" disk | 5.25" disk, 1.2 MB; hard disk | cassette | 3.5" disk, 880 KB |

## The projects

### Toolkits - the workshop

**Nine development kits** (`development-kit-*`): Atari XL, C64, CPC, Apple II, Atari ST, QL, PC, ZX
Spectrum and Amiga, all public on GitHub. One per machine. Each builds a C compiler,
an assembler, an emulator and, where it is ready, the network emulation (FujiNet, M4 or
Spectranet) into one folder,
with sample programs. Two special features: `make shot` runs a program without a window and saves
a picture of the screen, so programs can be tested automatically; and `make mcp` starts an MCP
server, through which an AI agent can drive the emulator itself. → Units 1, 2, 13, 14, 15, 16

### Games - made for computer shows

- **Retro Tron Battle** (public): a light-cycle duel for Atari, C64 and CPC, built for the show
  *Classic Computing 2026* in Celle. A PC draws the game on a projector; the retro computers only
  steer. About 100 battles were played at the show. → Unit 9
- **Retro Game Battle** (public): its successor - four machines, four games, and new games plug
  in without changing the clients. → Unit 10
- **Quest of the Four** (public): a game for four players on different computers, with its own
  network protocol - clients for Atari, C64, CPC, Apple II, QL, Atari ST, DOS PC and ZX Spectrum. → Unit 7
- **NEON GRID** (public): the light-cycle duel in a web browser, also on phones. → Unit 8

### Talking to each other

- **Blues BBS** (public): a mailbox ("bulletin board system") like in 1987, running on an Atari
  XL with FujiNet. You call it with a telnet program. It ran around the clock until December 2026;
  now it is started when needed. → Unit 6
- **CPC TELNET** (public): a telnet program for the CPC with the M4 board - it can call the BBS. → Unit 6
- **Atari XL MQTT** (public): an Atari BASIC program that switches a sensor in a smart-home
  system, by writing the MQTT protocol byte by byte. → Unit 11

### New hardware

- **New FujiNet hardware** (not public yet): the trainer is building FujiNet interfaces for machines
  that have none - the CPC's expansion port, the QL's ROM cartridge port, the ST's serial port - and
  a library that puts the FujiNet calls on the Spectranet. They run in emulators; the first boards
  are being built. The trainer can show them.
- **fujinet-network-cpc** (public): the FujiNet network library for the CPC with the M4 board.

### Showing and sharing

- **Retro demos** (private): small demos made with the kits and their MCP servers, for example a
  C64 demo with a portrait built from flying blocks, a scroller and SID music. → Unit 16
- **TNFS server** (private): the file server that hands the game clients for every machine to real
  computers on the local network; a FujiNet loads them from there like from a disk.

### History

- **ACC Pokey** (private archive): the disk magazine of a local Atari club, 1987-88 - twelve disk
  images, with tools that read the articles, programs and pictures out of them.

### Tools and habits

How several projects run side by side on one PC without disturbing each other → Unit 4.
How the kits are shared between repositories with Git → Unit 3.

## How it fits together

```
  people             this course
  things on the net  games, BBS, telnet, MQTT, demos, the TNFS share
  the connection     FujiNet, Meatloaf, M4, Spectranet - and the FujiNets built here (CPC, QL, ST)
  the workbench      9 development kits + the reference library
```

Each layer gives the one above it a reason to exist. The full picture, and why this course uses
retro computers at all: [WHY.md](WHY.md).

## How these projects were made

Most of the code in these projects was written with an **AI coding assistant** (Claude Code),
directed by the trainer: the trainer decides what to build, tests it on real hardware and checks
the results; the assistant writes most of the code and the documentation. Every repository says
so in its README. Unit 16 shows how this way of working grew.

That is one more reason for this course: code you didn't type yourself still has to be
understood - to change it, to find its bugs, and to explain it to others. The units are built so
that you can check every claim yourself: run it, read the bytes, compare.

## Rules for the exercises

- **Never connect to port 6502 on the trainer's PC**: that's the BBS's own port (it ran there
  24/7 with real callers until December 2026). Exercises use the test instance on port 6503.
- **Never send to the real MQTT broker** (port 1883): it controls things in a real house. Unit 11
  has a pretend broker.
- **Archive images are read only.** Never change an original disk image; work on a copy in `sandbox/`.
- **Practice copies go into `sandbox/`** (not in Git); results of real events (`*_results.csv`)
  are never written by exercises.
- **Predict, then run, then compare.** Write it down in `notes/`.
