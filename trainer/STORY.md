# Trainer sheet: How it started, and how the work changed

**Goal:** trainees can put the projects in order, say what changed in the way of working at each
step (who tests, which language, what the AI can see), and name what still needs a person.
**Time:** 90 min. **Page:** [STORY.md](../STORY.md)

**When:** best after unit 1 (they know `make shot`), as a session that joins the projects up. It
also works as a first session with the course, shortened to the opening and the timeline (45 min).

## Bring

- **The Atari with FujiNet** and the Retro Tron Battle client (`retro-tron-battle/clients/atari/`),
  ideally against a second machine or a bot. The machine from the show is the best opening there is.
- **The project cards:** print [story-cards.pdf](story-cards.pdf) (pages 1-3, 17 cards, cut along
  the dashed lines; one set per group; the empty fields on page 3 are blank cards for anything a
  group thinks is missing). Each card has a name, one line what it is, and where to
  check it, but no date. Page 4 is the answer list for you. Made by `python3 tools/story_cards.py`,
  which also prints the German set. Keep the cards: the WHY session uses them again.
- **PCs** with the course prepared (`tools/prepare.sh --setup`), so the repositories are next to
  the coaching folder.

## Refresh

- **The dates** (first commit of each repository, `git log --reverse`):

  | Date | Step |
  |---|---|
  | early Sept 2026 | first attempts with a browser chat; 4/5 Sept first server builds on a Windows notebook (photos in RTB's README) |
  | 11 Sept | Retro Tron Battle repository: server + BASIC clients for Atari, C64, CPC |
  | 20 Sept | Retro Game Battle (games as plug-ins) |
  | 27 Sept | Atari XL MQTT, ACC Pokey |
  | 10-11 Oct | Classic Computing 2026 in Celle, about 100 battles |
  | 15 Oct | NEON GRID |
  | 1 Nov | Blues BBS |
  | 14 Nov | the four kits with `make shot` (Atari XL, C64, CPC, Apple II) |
  | 16 Nov | this course (unit 1) |
  | 28 Nov | Quest of the Four, C with a shared core |
  | 29 Nov | FujiNet for the CPC (hardware) |
  | 5-8 Dec | QL, ST, PC, ZX Spectrum kits |
  | 9 Dec | MCP in every kit; the logic analyser works; the first demo made with MCP |
  | 12 Dec | the coaching framework: the course's web app for other topics |

- **Size, then and now:** the whole Atari client of Retro Tron Battle is one BASIC program of
  91 lines. Quest of the Four's Atari client is the shared core (`clients/common/quest_core.c`,
  677 lines, the same on every machine) plus `clients/atari/platform.c` (249 lines, Atari only).
- **The real-hardware bugs** from September, good for questions: joystick ghosting on the C64 (port 1
  shares lines with the keyboard, so a phantom key spoiled the PIN prompt; the fix was port 2), the C64 BASIC variable `TI` (the system clock) used as an ordinary variable, the CPC
  getting arrow keys as garbage after `RUN`. None of these shows in an emulator picture.
- **The mistake that became a rule:** an old project folder was deleted while the BBS still used
  files from it. Rule since: look for who uses a folder before you remove it. Unit 4 is the other
  half: instances that share nothing.
- **What the AI can't see:** voltages, timing on the bus, a cold solder joint, how a joystick
  feels, whether visitors at a show understand the screen. That's why the hardware lessons
  (B7-B11) are with the trainer.

## The session

| min | |
|---|---|
| 0-10 | **Opening:** play one round of Retro Tron Battle on the real Atari. "This was the first project. How do you think it was tested?" Collect guesses. |
| 10-25 | **Timeline:** groups put the cards in order, by guessing. Then each group checks two or three with `git -C ../<repo> log --reverse --format='%ad %s' --date=short \| head -3` and moves the cards. |
| 25-40 | **Read the page together**, section by section, against the cards on the table. At each section: "who tests now?" |
| 40-60 | **Then and now in code:** open the BASIC client and the Quest Atari client side by side. Count lines (`wc -l`). Question: if you want the game on a ninth machine, what do you have to write in each case? |
| 60-75 | **What still needs a person?** List on the board, in two columns: what the agent can check itself (with `make shot`, with MCP) and what it can't. Use the September bugs as examples. |
| 75-90 | Check questions, one sentence each: "What changed most?" and "What didn't change?" |

## Typical mistakes

- **"The AI did it all."** The page says what stayed: someone decides what to build, owns the
  machines and tests on them. Ask: who noticed the CPC's arrow-key garbage, and how?
- **"It was planned this way."** It wasn't. Every step came from a question the previous one
  raised. That's the point of the page, and a good thing to say out loud.
- **Reading the table as "BASIC bad, C good".** BASIC was the right choice for September: it
  could be typed or loaded on every machine without a toolchain. C needed the kits first.
- **Timeline guesses by complexity:** groups often put the hardware or the browser game first.
  Fine - the check with `git log` is the lesson.
- **Mixing up `make shot` and MCP:** `make shot` runs a program and gives a picture at the end; MCP
  lets the agent drive the running machine (breakpoints, memory, keys). Unit 16 has the details.

## How to tell it landed

- They can name the turning point (14 November, `make shot`) and say in one sentence why it
  mattered: the agent can check its own work.
- They put most cards right without the page.
- In the "needs a person" column they have at least one hardware thing and one human thing
  (players, a show, a decision).
