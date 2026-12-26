# Trainer sheet: Introduction

**Goal:** trainees know the machines and how each gets online, have seen a network add-on in the
hand, know how the course works (basics -> machines -> units, notes, answers), have an account
in the web app, and can repeat the rules for the exercises with the reason for each.
**Time:** 60 min. **Page:** [INTRO.md](../INTRO.md)

**When:** the first day, right after the [WHY](WHY.md) session (60 + 60 min with a break). WHY
says *why* old computers; the INTRO says *which ones*, *what's in the course* and *what the
rules are*.

## Before the session

- **PCs:** on every trainee PC, `tools/prepare.sh --setup` (puts every project the course uses
  next to the coaching folder and builds the kits; `--desktop` adds a menu entry). It takes a
  while the first time: do it the day before. Check `tools/machine.sh atari` opens a window.
- **Accounts, on every PC:** the web app runs on each PC for itself and listens on 127.0.0.1
  only: other PCs can't reach it, and each PC keeps its own accounts and notes
  (`data/coaching.sqlite3`). On each PC, start `python3 web/serve.py` once: the first start asks
  for your trainer account. Then create the accounts of the trainees who work on that PC on the
  trainer page (or `python3 web/serve.py --add-user NAME`). Have the passwords on paper slips.
- **Progress:** you see a trainee's notes on the PC they work on, not centrally. Keep a trainee
  on the same PC, or their notes stay behind on the other one.
- **Everything is public:** every repository `tools/prepare.sh` gets is public, the nine kits
  included. Check the summary at the end of `prepare.sh` on every PC. Projects that aren't public yet
  (for example the new FujiNet boards in S5) you show from your own machine.
- **Kits at tags:** `prepare.sh` gets the kits with `get-kits.sh` (retro-getting-started), each at its
  newest tag, on a detached HEAD. A kit that is a clone on a branch (your own development copy) is
  only pulled, never moved to a tag.

## Bring

- **Network add-ons to pass around:** the FujiNet for the Atari, the Meatloaf for the C64, the
  M4 board for the CPC. Unplugged, so they can be held and looked at.
- **One machine running** (the Atari from the WHY session is fine), to show where the FujiNet
  plugs in: the SIO port, where the disk drive sits.
- Optional: the CPC breadboard prototype, as "this one is being built".

## Refresh

- **The machines in the INTRO:** eight, each with a lesson of its own (S1-S8: Atari 800XL, C64,
  CPC 6128, Apple IIe, Sinclair QL, Atari ST, IBM PC/AT, ZX Spectrum).
- **How they get online** (the INTRO's table):
  - Atari: FujiNet on SIO.
  - C64: FujiNet or Meatloaf on IEC, as a "disk drive".
  - Apple IIe: FujiNet on the SmartPort.
  - CPC: the M4 on the expansion port.
  - PC: FujiNet on COM1 with `FUJINET.SYS`.
  - ZX Spectrum: the Spectranet, an Ethernet card, not a FujiNet.
  - QL and ST: interfaces are being built here.
- **FujiNet in one sentence:** an ESP32 that pretends to be disk drives, a printer, a modem and a
  network card at once. **FujiNet-PC** is the same firmware as a PC program; the emulators use it.
- **How the course works:** basics B1-B11 in order; the machines S1-S8 any time after B5; the
  units 1-16 need the basics (suggested order in the README: 4, 1, 16, 2, ...).
  Notes: predict *before* running.
- **The web app:**
  - Each person's notes and "done" marks are stored per account (`data/coaching.sqlite3`, not in
    Git), so trainees can log out and carry on later.
  - A lesson's answers open only once the notes for it have something in them.
  - S1-S8 and B10 have start buttons that open the emulator.
  - The flags switch between English and German.
- **The rules and their reasons:**
  - **Never port 6502** on the trainer's PC: the BBS's own port. Exercises use the test instance
    on 6503. Unit 4 is the lesson behind it.
  - **Never the real MQTT broker** (1883): it switches things in a real house. Unit 11 has
    `tools/fake_broker.py` on 18830.
  - **Archive images are read only**: an original disk image may be the only copy left; exercises
    work on copies in `sandbox/`.
  - **Practice copies go into `sandbox/`**, and exercises never write `*_results.csv`, the
    results of real events.
  - **Predict, then run, then compare**, in `notes/`.
- **"Most of the code was written with an AI"** is in the INTRO on purpose. If it comes up:
  the STORY page and unit 16 are where it's discussed properly.

## The session

| min | |
|---|---|
| 0-10 | **Pass the add-ons around.** "What do you think this is? Where would it plug in?" Then show the FujiNet in the running Atari's SIO port. |
| 10-20 | **The network table:** read it together. Question for each row: what does the old machine think it is talking to? (A disk drive, mostly. That's the trick.) |
| 20-30 | **The comparison table:** each trainee picks a machine and finds one thing that is different from the others (CPU, RAM, sound, how it stores programs). One sentence each. |
| 30-40 | **How the course works:** the three parts, the notes, "predict first". Hand out the account slips; everyone logs in, opens B1 and writes one sentence into the notes, to see where it's kept. |
| 40-52 | **The rules:** read them out, and for each one ask "why do you think this rule exists?" before you give the reason. |
| 52-60 | Check questions: "How does the C64 get online?", "Where do you write your prediction, and when?", "Which port do you never use, and why?" |

## Typical mistakes

- **"FujiNet is a WiFi card."** It's more: to the Atari it's disk drives, a printer, a modem and a
  network device at the same time. The network table shows this: most rows say "as a disk drive".
- **Meatloaf and FujiNet mixed up.** Both sit on the C64's serial bus. The Meatloaf is what's on the
  trainer's C64; FujiNet for the C64 needs its own firmware. For the course it doesn't matter much,
  but don't let them think they are the same project.
- **The M4 is "the CPC's FujiNet".** It isn't. It's a different board with its own commands; unit 14
  shows them. A real FujiNet for the CPC is what's being built.
- **Skipping the prediction** because "I'll just try it". Say it on day one: the prediction is the
  exercise. Running it is only how you check it.
- **Reading the answers first.** In the web app they stay closed until the notes have something
  in them. Say openly why: looking first wastes their own time.
- **Port 6503 as "just another port".** It's the *test* instance. The point of the rule is that two
  things never share a port. That's unit 4.

## How to tell it landed

- Each trainee can say for two machines how they get online, and where the add-on plugs in.
- Everyone is logged in and has one line in their B1 notes.
- They can give the port rule *with* its reason.
