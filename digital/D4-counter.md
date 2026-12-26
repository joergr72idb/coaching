# D4: Time enters - the clock and a counter

Everything you built so far answers at once: change a switch, the output follows. That's
**combinational** logic. Now the circuits get a memory and a heartbeat: a **clock** that ticks, and a
**counter** that remembers how often it ticked. With it, the DigiTrainer counts on the 7-segment
display - in hex, of course - and you'll teach it to stop at 9.

Answers in `notes/D4.md`, solutions in `digital/answers.md`, section D4. After D3; H1 (a counter on 8
LEDs) is a nice comparison.

## 1. The clock generator

Bottom left, next to the switches, sits the clock generator with three controls and its own LED:

| Control | Down | Up |
|---|---|---|
| **CLK STOP** | stopped: the button **CLK man** makes the clock by hand | running |
| **CLK 1Hz/10Hz** | 1 Hz | 10 Hz |
| button **CLK man** | (with STOP down) pressed = 1, released = 0 | |

It has two output jacks (hover over them): **CLK Ausgang** (clock out) and **CLK Ausgang negiert**
(clock out, inverted). Wire them to D 0 and D 1. STOP down: press and hold the button, release it.
Then STOP up, and try both frequencies.

## 2. Edges

A clock signal has two moments that matter: the **rising edge** (0 → 1) and the **falling edge**
(1 → 0). Chips that count or store react to **one** of them, not to the level.

The counter chip on the board is a **74LS293**. Its first stage is a single flip-flop: input **CK A**,
output **QA**. Wire: clock out → Zähler CK A, Zähler QA → D 0, and clock out also → D 1 (so you see
both). STOP down.

Press the button slowly: press ... wait ... release ... wait. **When** does D0 change: on pressing or
on releasing? Fill in the table in your notes for four presses.

## 3. The 74LS293

Inside the chip are two counters:

- **stage A**: 1 bit - CK A in, QA out;
- **stage B**: 3 bits - CK B in, QB, QC, QD out;
- both count on the **falling edge** of their clock input;
- **R0(1)** and **R0(2)** (on the board: *Zähler RO 1*, *RO 2*): if **both** are 1, the whole
  counter goes to 0 at once - without waiting for a clock. That's an **asynchronous reset**.

Connect **QA → CK B**, and the two stages become one 4-bit counter: every time QA falls from 1 to 0
(every second count), stage B counts one up. Bit 0 drives bit 1 - like the carry in D3.

**On a real board:** an open R0 input of an LS chip reads as 1 (D1). Both open means "reset, for
ever" - the counter sits at 0. So R0(1) and R0(2) go to GND when you don't use them.

## 4. Counting on the display

| From | To | What |
|---|---|---|
| CLK Ausgang | Zähler CK A | the clock |
| Zähler QA | Zähler CK B | stage A drives stage B |
| GND | Zähler RO 1 and RO 2 | no reset |
| Zähler QA, QB, QC, QD | D 0, D 1, D 2, D 3 | the four bits |
| Zähler QA, QB, QC, QD | B/7S 1, 2, 4, 8 | the display |
| GND | B/7S E | the display follows |

The counter needs no power cables: like the display and the clock it's built into the board.

STOP down: count the button presses. Then STOP up at 1 Hz, then 10 Hz. Watch the four LEDs and the
display together.

## 5. Freeze

Move the display's E from GND to **S 0** (trainer off to rewire). Let it count at 1 Hz and flip S0
up: the display stops, the LEDs go on counting. Flip it down again. That's the "lap" button of a
stopwatch - the latch of D3, now on a running counter.

## 6. Count to 9

People count in tens. Make the counter go 0 ... 9, 0 ... 9: the moment it reaches **10** = `1010`,
reset it. 10 is the first number where QB **and** QD are both 1 - so:

- remove the GND cables from RO 1 and RO 2;
- **Zähler QB → RO 1**, **Zähler QD → RO 2**.

Count by hand, slowly, from 8 to 0. Watch the display closely after 9.

What you see in the simulator (v0.70): after 9, an **A** stays on the display until the clock changes
again, then 0. On a real board, the reset follows within some nanoseconds: the 10 exists, but far too
short for any eye - though not for a fast chip that reads QA-QD. This short pulse is called a
**glitch**, and it's why designers are careful with asynchronous resets.

## Exercises

1. **Which edge?** From section 2: on which edge does QA change? How many presses take the 4-bit
   counter from 0 to F, and what comes after F?
2. **Dividing.** At 1 Hz, how long is one full period of QA, QB, QC and QD? Find the rule, and
   compare with H1 (exercise 1) if you did it. Why is a counter also called a **frequency divider**?
3. **A dice.** Change section 6 so the counter goes 0 ... 5. Which outputs go to RO 1 and RO 2? A
   real dice shows 1 ... 6: what would you need for that?
4. **A clock face.** Count 0 ... 11. Which outputs to RO 1 and RO 2, and what does the display show
   for 10 and 11?
5. **Somebody else's circuit.** Open **Projekt → Beispielprojekte → Lauflicht D0-D7** (running light),
   load it, set **S0 up** (it drives the display's E through S 0 NOT), switch on, put STOP down and
   clock it by hand. Describe what the LEDs do. Open the
   schematic: which outputs of the counter are used, and what do the gates do with them?
6. **Simulator or bench?** Remove both cables from RO 1 and RO 2 of your section 4 circuit. What does
   the simulator do? What would a real 74LS293 do, and why? (Note it for the simulator's author too.)

## Questions

- What's the difference between combinational logic (D2, D3) and a counter?
- Why does a counter react to an edge, and not to the level of the clock?
- The counter needs no power cables, the gate chips do. Why the difference - on this board?
- Where in a computer is there a clock, and where a counter? (B5.)

Example circuits (Projekt → Datei importieren): `digital/projects/d4-counter.json`,
`d4-decade.json` - build your own first.
