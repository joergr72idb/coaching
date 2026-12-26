# Why retro computers for teaching

This course teaches computing on machines from the 1980s. That can look like a hobby
that got out of hand. It isn't: these machines are the best teaching tools we have, for
four reasons.

## 1. Small enough to understand completely

A modern PC can't be understood completely, not even by the people who build it. Its
processor has billions of transistors, its operating system millions of lines, and between
your program and the hardware sit a dozen layers you never see.

An Atari 800XL has 64 KB of memory, one processor at 1.77 MHz, and four custom chips. You
can read its whole memory map on one page, step through a program instruction by
instruction, and watch a byte you wrote appear on the screen. **Nothing is hidden.** When
something goes wrong, the cause is somewhere you can look.

The ideas are the same as today: bits and bytes, buses, interrupts, memory maps, protocols.
A phone does exactly the same things, a few million times bigger and much better hidden.
Learn them where they are visible, and you will recognise them everywhere.

## 2. Documented down to the last pin

These machines were sold with manuals that explained the hardware: memory maps, chip
registers, schematics, timing diagrams. The chips have datasheets. Forty years of
enthusiasts have filled in the rest. The trainer's reference library has more than 35 of
these books, from *De Re Atari* to the QL Technical Guide.

So every question in this course has an answer you can check: in a book, in a datasheet,
or with a logic analyser on the real machine. You never have to take "that's just how it
works" as an answer.

## 3. Real projects, not toy examples

Everything you learn here comes from real projects that run on real machines and were
played by real people: games for computer shows, a mailbox, network add-ons that are still
being built. The units take them apart: real code, real bytes, real mistakes. And the
trainer is still learning too: the FujiNet ports below are being built while you take the
course, and they become lessons as they happen, mistakes included.

## 4. A good place to learn how AI changes the craft

Most of the code in these projects was written with an AI coding assistant, directed and
tested by the trainer. On a retro machine every step of that can be checked by hand: the
AI claims a byte goes to address `$D40A`, and you can look. Unit 16 shows how the way of
working grew, from copy-paste in a chat to an agent that drives the emulator itself. The
lesson is the same in each step: **code you didn't type still has to be understood.**

## How everything fits together

The projects form four layers. Each layer gives the one above it a reason to exist.

```
  4  PEOPLE             this course: basics, the machines, project units, trainer sheets
                                               |
  3  THINGS ON THE NET  games: Retro Tron Battle, Retro Game Battle, Quest of the Four, NEON GRID
                        talking: Blues BBS, CPC TELNET, Atari XL MQTT
                        showing: demos (retro-demos), the TNFS share with all clients
                                               |
  2  THE CONNECTION     existing add-ons: FujiNet (Atari, Apple II, C64), Meatloaf (C64),
                                          M4 (CPC), Spectranet (ZX Spectrum)
                        built here:       FujiNet for the CPC, for the QL, for the Atari ST
                                               |
  1  THE WORKBENCH      8 development kits: Atari XL, C64, CPC, Apple II, Sinclair QL,
                        Atari ST, PC (DOS), ZX Spectrum - each with compiler, emulator,
                        FujiNet emulation, `make shot` and an MCP server
                        + the reference library (manuals, datasheets)
```

- **The workbench** lets you (or an AI) build a program, run it, and see the result.
- **The connection** puts machines on today's network that never had one.
- **The things on the net** prove that it works: the same game on very different
  machines, talking the same protocol.
- **The course** explains every layer, so that people can change, debug and explain it
  themselves.

How all of this grew, from one game for a show to this course: [STORY.md](STORY.md).

Where each project is taught: see the table in [INTRO.md](INTRO.md) and the plan in
[README.md](README.md).

## The goal everything points to

**One match of Quest of the Four on real hardware, with at least one computer that is online
through a FujiNet built here.**

That one evening needs every layer: the kits build the clients, the TNFS share serves them,
the home-made interface carries the bytes, and the course explains how. It is also a good
final project: write a small client of your own for one machine, and join the game.
