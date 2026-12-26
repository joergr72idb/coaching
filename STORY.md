# How it started, and how the work changed

Everything in this course grew in about three months, from September to December 2026. This
page tells how, because the way of working changed as much as the projects did. The dates
come from the repositories' own history.

## The first project: a game for a show

It started with a deadline. *Classic Computing 2026* in Celle was on 10-11 October, and the
idea was a light-cycle duel between real retro computers over WiFi: an Atari XL with a
FujiNet, a C64 with a Meatloaf, a Schneider CPC with an M4 board. A PC draws the game on a
projector, the old machines steer.

The very first attempts used a free chat assistant in the browser. Code was copied out of the
chat, typed or loaded into the emulator, tested, and the result described
back in words. Versions were kept by hand, as copies of files.

On **11 September** the project became a Git repository, **Retro Tron Battle**, written with an
AI agent (Claude Code) in the terminal. The clients were **BASIC programs**, one per machine:
Atari BASIC, Commodore BASIC V2, Locomotive BASIC. Testing still meant the trainer at the real
machines: load the program onto the FujiNet, the Meatloaf's SD card or the M4, run it, look,
report back. The bugs were real-hardware bugs: a joystick port that ghosted, a BASIC variable
that collided with a system one, a CPC that received arrow keys as garbage.

At the show, visitors played about **100 battles**. → Unit 9

## Growing sideways: September to early November

The game worked, so the questions changed from "does it run?" to "what else could run?":

- **20 September:** Retro Game Battle, the same idea with games as plug-ins, later with the Apple II
  as a fourth machine. → Unit 10
- **27 September:** the Atari XL talks MQTT to a smart home, from BASIC; the club's 1987 disk
  magazine is read byte by byte. → Units 11, 12
- **15 October:** NEON GRID, the duel in a browser. → Unit 8
- **1 November:** the Blues BBS, a 1987 mailbox revived on an Atari with FujiNet. → Unit 6

Each project was still tested by a person at a screen.

## The turning point: the machine checks itself (14 November)

On **14 November** four development kits were built in one go: Atari XL, C64, CPC, Apple II.
Each puts a C compiler, an emulator and the network emulation into one folder. And each has
`make shot`: run a program **without a window** and save a picture of the screen.

That changed everything. The AI agent could now build a program, run it, look at the picture
and fix its own mistakes, many rounds a minute, without a person in between. The trainer's
job moved from "test every build" to "decide what to build, and check the result on the
real machine". → Unit 1

Two days later, on **16 November**, this course was started. The first unit was about exactly
that loop.

## C instead of BASIC, and a shared core (end of November)

**Quest of the Four** (28 November) was the first game written in **C** with one shared core for
every machine: the game logic is written once, and each machine adds only its screen,
keyboard and network part. The same game now has clients for eight machines. → Unit 7

## From software to hardware (from 29 November)

Some machines have no FujiNet. So the next step was to design one: first for the CPC, then for
the QL and the Atari ST. Built emulator first, then on a breadboard, measured with a logic
analyser that arrived on 9 December. Here the AI can't see everything any more: voltages,
timing and solder joints need a person with a multimeter. → B7-B11

## A new machine in a day (December)

With the pattern known, new kits came quickly: the Sinclair QL (5 December), the Atari ST
(7 December), the IBM PC/AT and the ZX Spectrum (8 December). Each with `make shot`, each
able to run Quest of the Four.

## The agent at the controls: MCP (9 December)

Next, every kit got an **MCP server**. The agent no longer only sees pictures
after a run, it can drive the running emulator: set a breakpoint, read memory, press keys,
take a picture in the middle. The first thing made that way was a C64 demo with a portrait,
a scroller and SID music. → Unit 16

## The course outgrows its topic: the framework (12 December)

The latest step so far points the other way: not a new machine, but the course itself. Its web
app never needed to know about retro computers - lessons, notes, answers and trainer sheets work
for any topic. Now it is a framework: an empty course to start from, a guide to writing lessons
by hand, and a workshop where others build a course of their own. The method - predict, try,
compare - is what carries over. → "Your own course" in the menu

## What changed, and what stayed

| | September | December |
|---|---|---|
| Who tests | the trainer, at every build | the agent, with `make shot` and MCP; the trainer on real hardware |
| Language | BASIC, one program per machine | C with a shared core; assembler where it counts |
| Versions | copies by hand, then Git | Git, subtrees, one repository per project |
| Machines | 3 | 8 |
| Goal | one show | a workbench, network hardware, and a course |

What stayed the same: the trainer decides what to build, owns the machines and tests on them;
the AI writes most of the code. And mistakes became lessons. One example: deleting an old
project broke another one that still used it. That is now a rule (look for who uses a folder
before you remove it), and keeping instances apart is unit 4.

## Why this page is here

Because it shows what this course is about. Nobody planned eight machines and a course in
September. It grew one question at a time, and every step was something to learn: about the
machines, about networks, and about working with an AI. For the trainer it was learning too,
and a lot of fun. That's the best reason there is to do it.

See also: [WHY.md](WHY.md), why this course uses retro computers at all.
