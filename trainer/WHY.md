# Trainer sheet: Why retro computers for teaching

**Goal:** trainees can give the four reasons in their own words, show with one example that
"nothing is hidden" on an old machine, and place any project of the course in one of the four
layers. **Time:** 60 min. **Page:** [WHY.md](../WHY.md)

**When:** the first session, before or together with [INTRO.md](../INTRO.md). It answers the
question every new group asks ("why old computers?"), and the layer map is the picture they come
back to all through the course. Come back to it at the end: can they fill in the map themselves?

## Bring

- **One real machine**, ideally the Atari with FujiNet: switched on, in BASIC.
- **A phone** (your own) for the comparison in the opening.
- **One book from the library**, open at the memory map: *De Re Atari* or the Atari Profibuch.
- **PCs** with `tools/machine.sh atari` working (the Atari in a window, in BASIC).
- **The project cards:** print [story-cards.pdf](story-cards.pdf), pages 1-3, and cut them (keep
  them for the story session later). Two cards are not projects: *Classic Computing 2026* (an
  event) and *the logic analyser* (a tool). Good for discussion: which layer, if any?

## Refresh

- **The four reasons:** small enough to understand completely; documented down to the last pin;
  real projects, not toy examples; a good place to check what an AI wrote.
- **"Nothing is hidden" in one line of Atari BASIC:**
  `POKE PEEK(88)+256*PEEK(89),33` puts an "A" in the top left corner of the screen.
  - 88/89 is SAVMSC, the address of screen memory (low byte, high byte: little-endian, B3).
  - 33 is the **screen code** of "A", not its ATASCII 65: screen code = ATASCII - 32 for
    letters (B10 has the full rule).
  - The "A" lands in column 0, left of the editor's margin (LMARGN = 2: the cursor never goes
    there). So it stays, even with READY right below it, until the screen scrolls. Tried in the
    emulator 2026-12-10. A good follow-up question: why don't you ever see text in that column?
- **`$D40A`** on the page is WSYNC, an ANTIC register: write to it and the CPU waits for the end of
  the current scan line. A good example because it's in every book and easy to check.
- **The four layers:**
  - **workbench:** the 8 kits, the reference library;
  - **connection:** FujiNet, Meatloaf, M4, Spectranet, and the interfaces built here;
  - **things on the net:** games, BBS, telnet, MQTT, demos, the TNFS share;
  - **people:** this course.
  Rule of thumb for placing something: what does it need below it, and what would be pointless
  without it above it?
- **Border cases** trainees bring up (both fine as answers if they can explain them):
  FujiNet-PC is the *connection*, running *on the workbench* (emulated); the TNFS share is a
  *thing on the net*, but it serves the clients that the *workbench* built.
- **The goal** at the end of the page (one Quest match on real hardware with a home-made
  FujiNet) is the trainer's goal. For trainees it's an offer: a small client of their own as a
  final project.

## The session

| min | |
|---|---|
| 0-10 | **Opening:** phone in one hand, the Atari's memory map in the book in the other. "Which of the two could you understand completely? How long would it take?" |
| 10-25 | **Reason 1 live:** on the real Atari, type the `POKE` line. Before Return, ask: "what will happen?" Then everyone does it in `tools/machine.sh atari`, and changes 33 to another number. |
| 25-35 | **Reasons 2-4:** read the page's sections together. For reason 2, find SAVMSC (88/89) in the book: the claim from a minute ago, checked in print. |
| 35-50 | **The map:** draw the four layers on the board. Trainees put the project cards in the layers and say for each one what it needs below it. |
| 50-60 | Check questions, one sentence each: "Why old computers?" and "Which layer will you start in?" |

## Typical mistakes

- **"Old means outdated, so it's useless."** Ask what a phone does differently from the Atari at
  the level of bits, bytes, a bus, a screen buffer. Nothing in principle: it's bigger and hidden.
- **Typing 65 for "A".** That's ATASCII. Screen memory holds screen codes. A good mistake: the
  wrong character appears, and the book explains why.
- **The "A" scrolls away.** Once the screen is full, every new line moves everything up, the "A"
  too. Clear the screen (Shift+Clear) and try again.
- **Placing by how hard it looks:** the FujiNet hardware is not "above" the games because it is
  harder. The question is what depends on what.
- **Reason 4 as "the AI is not trustworthy".** The point is the opposite: on these machines you
  *can* check it, so you don't have to trust it blindly.

## How to tell it landed

- Each trainee gives at least two of the four reasons without the page.
- They can explain the `POKE` line: where 88/89 points, and why 33.
- Every card is in a layer, and for at least one card they can say what it needs below it.
