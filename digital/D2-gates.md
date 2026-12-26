# D2: Four gates at once - and a board without OR

B2 filled in truth tables on paper and claimed that NAND alone can build everything. Here you check
both on the DigiTrainer: four chips side by side give four truth tables in one go. Then you'll find
that one gate is missing from the board - and build it yourself, three different ways.

Answers in `notes/D2.md`, solutions in `digital/answers.md`, section D2. After D1; B2 (section 3,
De Morgan) and B8 (pin counting) help.

## 1. Four chips, two layouts

Sockets 0, 2, 3 and 4 each hold a chip with **four gates of two inputs**. As in D1, the chips have 14
pins in a 16-jack socket: jack = pin for pins 1-7, jack = pin + 2 for pins 8-14. VCC is on jack 16,
GND on jack 7 - on every one of them.

| Gate | Socket 2 AND (74LS08), 3 XOR (74LS86), 4 NAND (74LS00) | Socket 0 NOR (74LS02) |
|---|---|---|
| 1 | inputs jacks 1, 2 → output **3** | output **1** ← inputs jacks 2, 3 |
| 2 | inputs 4, 5 → output **6** | output **4** ← inputs 5, 6 |
| 3 | inputs 11, 12 → output **10** | output **12** ← inputs 11, 10 |
| 4 | inputs 14, 15 → output **13** | output **15** ← inputs 14, 13 |

Look twice at the right column: the **74LS02 has its outputs first**. Three chips of the same family
agree, the fourth one doesn't - which is why you read the datasheet (B8) even when you "know" the
chip. Check with the mouse: the simulator names every jack.

## 2. One setup, four truth tables

**S0 is A, S1 is B.** Trainer off, then:

1. **Power** for sockets 0, 2, 3 and 4: +5 V → jack 16, GND → jack 7 on each. Eight cables. (Any
   +5 V and any GND jack will do; they're all connected.)
2. **The inputs.** One jack can take several cables. Wire S 0 → IC 2 jack 1, then IC 2 jack 1 → IC 3
   jack 1 → IC 4 jack 1 → IC 0 jack 2. The same for S 1: IC 2 jack 2 → IC 3 jack 2 → IC 4 jack 2 →
   IC 0 jack 3.
3. **The outputs:** IC 2 jack 3 → D 0 (AND), IC 3 jack 3 → D 1 (XOR), IC 4 jack 3 → D 2 (NAND),
   IC 0 jack 1 → D 3 (NOR).

Switch on, tick Debug, go through the four combinations of S0 and S1 and fill in the table in your
notes. **Predict each row first** - B2 has the answers, but your fingers should find them.

Save the circuit: it's the base for exercise 2.

## 3. The schematic

Click **Schaltplan** (schematic). The simulator draws your wiring as a circuit diagram: inputs on the
left, gates in the middle, LEDs on the right. Untick **IEC 60617** and the boxes turn into the
American shapes from B2. Tick it again: `&` = AND, `=1` = XOR, `≥1` = OR, and a small circle at the
output means NOT.

+5 V and GND are left out of the drawing - just like in most real schematics: every chip gets power,
so nobody draws it. And yet in section 6 of D1 you saw what happens if it's missing.

## 4. The missing gate

Look again at the six sockets: NOR, NOT, AND, XOR, NAND, CMOS NOT. **There is no OR.** You need one -
build it. Three ways, all on the board at the same time (you'll need sockets 0, 1 and 4, powered):

**a) NOR, then NOT.** OR is NOT NOR. S 0 and S 1 → a NOR gate of IC 0, its output → an inverter of
IC 1, its output → D 0.

**b) De Morgan.** `A ∨ B = ¬(¬A ∧ ¬B)`: a NAND fed with the **inverted** inputs is an OR. The board
gives you inverted switches for free: S 0 NOT and S 1 NOT → one NAND of IC 4 → D 1.

**c) NAND only.** No `S NOT` jacks allowed this time. A NAND with both inputs tied together is a NOT
(B2, exercise 3a). So: one NAND makes ¬A, one makes ¬B, a third combines them → D 2. That's three of
the four NANDs in IC 4.

Check all three against the OR column of B2's table. Then open the schematic: three circuits that
look different and do the same.

## Exercises

1. **Four tables.** Write the four truth tables from section 2. Which gates give a 1 in only one
   row? Which in three? Which two gates are exact opposites of each other in every row?
2. **The switch with a twist.** In your section 2 circuit, keep S1 still and flip only S0. Watch D1
   (XOR): with S1 = 0, what does D1 do? And with S1 = 1? Describe XOR in one sentence as "a switch
   that ...". Where could that be useful?
3. **Which OR would you build?** Count for a), b) and c) of section 4: how many gates, how many
   different chips? On a real board you have a 74LS00 with three gates spare and no other chip free -
   which way is it, and why do real designers care about "spare gates"?
4. **XOR from four NANDs.** IC 4 has exactly four NANDs - enough for an XOR:
   - NAND 1: A and B → call it N
   - NAND 2: A and N
   - NAND 3: B and N
   - NAND 4: the outputs of NAND 2 and NAND 3 → D 0

   Wire it (look up the jacks in the table of section 1), put the real XOR of IC 3 on D 1, and
   compare in all four rows. Then check the schematic. Why is N used twice?
5. **The lazy NOT.** Build a NOT from one NAND by connecting only **one** input to S0 and leaving the
   other open. Does it work in the simulator? Why? Would you do it on a real board? (D1, section 6.)

## Questions

- Why do the 74LS08 and the 74LS02 put their gates on different pins, and what does that mean for
  you when you swap one chip for another?
- What does the schematic leave out, and why is that safe to leave out - on paper?
- Why is NAND called a "universal" gate? Name a second one.
- In section 4 b) the inverted inputs came from the switches. In a real circuit, where would they
  come from?

Example circuits for this lesson (import via Projekt → Datei importieren): `digital/projects/` -
but build your own first.
