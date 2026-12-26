# D7: A traffic light - your first state machine

A traffic light doesn't calculate anything. It only has to know **where it is** in its sequence and
switch the right lamps on. That's a **state machine**: a counter remembers the state, a few gates turn
the state into outputs. Washing machines, lifts, the bus timing of a CPU - all built the same way.
Today the DigiTrainer becomes a German traffic light: red, red and yellow, green, yellow.

Answers in `notes/D7.md`, solutions in `digital/answers.md`, section D7. After D4 (the counter); D2's
gates and De Morgan are used all the time.

## 1. The sequence

Eight steps, one per clock, then it starts again:

| State | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Lamps | red | red | red | red + yellow | green | green | green | yellow |

At 1 Hz that's 4 s red (the last of them with yellow), 3 s green, 1 s yellow. The state is the
counter of D4: **QA, QB, QC** = bits 0, 1, 2 - so 0 ... 7.

## 2. From the table to the formulas

Write the states in binary and mark the lamps:

| State | QC QB QA | Red | Yellow | Green |
|---|---|---|---|---|
| 0 | 0 0 0 | 1 | 0 | 0 |
| 1 | 0 0 1 | 1 | 0 | 0 |
| 2 | 0 1 0 | 1 | 0 | 0 |
| 3 | 0 1 1 | 1 | 1 | 0 |
| 4 | 1 0 0 | 0 | 0 | 1 |
| 5 | 1 0 1 | 0 | 0 | 1 |
| 6 | 1 1 0 | 0 | 0 | 1 |
| 7 | 1 1 1 | 0 | 1 | 0 |

Now look for what the rows with a 1 have in common:

- **Red** is on in states 0-3: exactly where **QC = 0**. Red = **NOT QC**.
- **Yellow** is on in 3 and 7: both have **QA = 1 and QB = 1**, QC doesn't matter. Yellow = **QA AND QB**.
- **Green** is on in 4, 5, 6: QC = 1, **but not** in 7, where QA and QB are both 1.
  Green = **QC AND NOT (QA AND QB)** = QC AND NAND(QA, QB).

Three lamps, four gates. Because the outputs depend only on the state, this kind of machine is called a
**Moore machine**.

## 3. The wiring

| From | To | What |
|---|---|---|
| CLK Ausgang → Zähler CK A, Zähler QA → CK B, GND → RO 1 and RO 2 | | the counter (D4) |
| Zähler QA, QB, QC → B/7S 1, 2, 4; GND → B/7S 8 and E | | the state on the display |
| +5 V, GND | IC 1, IC 2, IC 4: jacks 16 and 7 | power for NOT, AND, NAND |
| Zähler QC | IC 1 jack 1 | NOT QC ... |
| IC 1 jack 2 | **D 7** | ... = **red** |
| Zähler QA, QB | IC 2 jacks 1, 2 | QA AND QB ... |
| IC 2 jack 3 | **D 6** | ... = **yellow** |
| Zähler QA, QB | IC 4 jacks 1, 2 | NAND(QA, QB) |
| IC 4 jack 3, Zähler QC | IC 2 jacks 4, 5 | AND with QC ... |
| IC 2 jack 6 | **D 5** | ... = **green** |

D7, D6, D5 are red, yellow, green - imagine the colours; on the board all LEDs are red.

STOP down: step through all eight states by hand and compare with the table. Then STOP up at 1 Hz -
and watch it run like a real traffic light.

## Exercises

1. **Check every row.** For each state 0-7, work out NOT QC, QA AND QB and QC AND NAND(QA, QB) on paper
   and compare with the table in section 2 and with the board.
2. **Why NAND?** Green could also be built from a NOT and an AND for "NOT (QA AND QB)". Why does the
   NAND do it with one gate less? And why does red need no AND at all?
3. **Pedestrians.** Add a pedestrian light: **pedestrian green on D 0** in states 0-2 only, **pedestrian
   red on D 1** the rest of the time. Find the formula from the table and wire it with the spare gates.
   Why must pedestrians already see red in state 3?
4. **Longer phases.** Use **QD** as well: 16 states, 7 s red, 1 s red + yellow, 7 s green, 1 s yellow.
   Write the new formulas for red, yellow and green. Can you build them with the gates on the board?
5. **Night mode.** With **S0 = 1** the light goes into night mode: red and green off, yellow blinks
   (on for 2 s, off for 2 s). With S0 = 0 everything works as before. Hint: "AND NOT S0" switches a lamp
   off; for yellow you need an OR - remember D2's NAND-NAND. Does it fit into the gates of IC 2 and IC 4?
6. **Hardware or software?** On a microcomputer the same traffic light would be a small program: a table of
   eight bytes, a write to an output port, a delay, the next byte. What would you have to change in each version to
   make green last longer? Which is easier, which is faster, which needs no CPU?

## Questions

- What is the "state" of a traffic light, and where is it stored here?
- Why is a counter plus gates enough for a sequence that repeats?
- Where in a computer is there a state machine? (Think of D6: what happens between two instructions?)
- What would you need for a traffic light that waits for a pedestrian button?

Example circuits (Projekt → Datei importieren): `digital/projects/d7-traffic.json` (section 3),
`d7-pedestrian.json`, `d7-long.json`, `d7-night.json` (exercises 3-5) - try your own first.
