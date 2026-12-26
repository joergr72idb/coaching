# Solutions for the digital lab (D1-D9)

Try first, then compare. The behaviour below was read from the DigiTrainer's source, version v0.70
(commit addd46f), and every example circuit was run in that simulator's own code (headless browser)
on 2026-12-14. If your simulator is newer and does something else, note it - and
tell your trainer.

## D1 - First wires

1. `35h` = `0011 0101`: switches **S0, S2, S4 and S5** up. On the board, D0 is on the **left**, so
   from left to right the LEDs read `1010 1100` - the number backwards. We write binary numbers with
   bit 0 on the right (B1, H1); this board puts S0 and D0 first, on the left, as you read. Neither is
   wrong - but always check where bit 0 is before you read a row of LEDs.
2. NOT NOT A = A: D0 follows S0, as in section 3. Uses: a **buffer** - the chip's output can drive
   more inputs than a switch; it **cleans up** a weak or slow signal into a clean 0 or 1; and on a
   real board each gate adds a few nanoseconds, so two inverters make a small **delay**.
3. S 0 → D 0, S 0 NOT → D 1: the two LEDs always show opposite states. `S 0 NOT` only inverts that
   switch. The 74LS04 inverts **any** signal - the output of another gate, the clock, a counter
   bit. That's what you need as soon as signals come from other chips, not from your fingers.
4. a) **No GND:** D0 stays dark whatever S0 does; with Debug, the output wire is grey (undefined).
   The chip has no power, so it drives nothing. On a real board, a chip with VCC but no GND can be
   partly powered through its inputs and do strange things - the first thing to check is always
   power, with the multimeter on the chip's own pins (B9).
   b) **Open TTL input:** D0 is **dark** and the output wire is **light blue** (0). The open input
   counts as 1, and NOT 1 = 0. Nothing drives jack 1 - the 1 is only how the LS input reads an open
   pin. On a real board, inside an LS input there's a path to +5 V that pulls an
   open input up - but only weakly, so noise can still flip it. Rule: tie unused inputs to +5 V or
   GND.
   c) **Open CMOS input:** D1 is dark and the output wire is **grey** - undefined. A CMOS input has
   nothing inside that pulls it anywhere; it floats wherever noise takes it. On a real board the
   output can flicker, sit in the middle, and the chip draws extra current and gets warm. Never leave
   a CMOS input open.
   d) The simulator **refuses** the cable: "Ausgangskonflikt: S0 / S1!" (output conflict) and
   "Kurzschluss: +5 V und GND dürfen nicht verbunden werden!" (short circuit). On a real board: with
   S0 = 1 and S1 = 0, one output pushes towards 5 V and the other pulls to GND - a large current
   flows, and one of them gets damaged. +5 V straight to GND short-circuits the power supply: a
   fuse blows, a cable gets hot, or the supply shuts down. That's why the simulator says no even when
   both switches happen to be in the same position.
5. The file holds the **wires** as pairs of jack names (for example `"from": "S0", "to": "D0"`), the
   positions of S0-S7, the main switch and the clock switches, whether Debug is on, a description,
   the app version and the date. It does **not** hold a picture, the positions of the cables on the
   screen, or what's inside the chips (a counter's value). The circuit is just a list of
   connections - a **netlist**, like the ones real circuit design programs export. Jack names in the
   file: `S0`, `S0_NOT`, `D0`, `vcc4`, `gnd3`, `ic1-pin1` ... After the import, the trainer is off.

A solution for section 4 is in `digital/projects/d1-byte.json`: Projekt → Datei importieren.

## D2 - Four gates at once

The table of section 2 and exercise 1:

| S0 (A) | S1 (B) | AND (D0) | XOR (D1) | NAND (D2) | NOR (D3) |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 1 | 1 | 0 | 0 | 0 |

1. A 1 in only one row: **AND** (only 1 1) and **NOR** (only 0 0). A 1 in three rows: **NAND**. Exact
   opposites in every row: **AND and NAND** - that's what the N means. (XOR's opposite, XNOR, isn't on
   the board.)
2. With S1 = 0, D1 **follows** S0. With S1 = 1, D1 does the **opposite** of S0. XOR is "a switch that
   inverts a signal when the other input says so" - a controllable inverter. Uses: flipping bits
   with a mask (B3: `x XOR FFh` inverts all eight bits), comparing two bits (D1 = 1 means "different"),
   the sum bit of an adder (D3), and the parity bit of a serial line (7 data bits + parity, as in 7E1).
3. a) 2 gates, 2 chips (74LS02 + 74LS04). b) 1 gate, 1 chip - but only because the inverted inputs
   already exist. c) 3 gates, 1 chip. With a 74LS00 that has three spare gates and no free chip, c)
   costs **nothing**: no new chip, no board space, no extra power. Designers count packages, not
   gates - a chip has 4 gates whether you use them or not, so spare gates get used for "glue" before
   anyone adds a chip.
4. D0 and D1 agree in all four rows: `0 1 1 0`. N = ¬(A ∧ B) is 0 only when both are 1. NAND 2 then
   gives ¬(A ∧ N): it is 0 only for A = 1, B = 0. NAND 3 gives ¬(B ∧ N): 0 only for A = 0, B = 1.
   NAND 4 is 1 if either of them is 0 - exactly when A and B differ. N is used twice because both
   halves need "not both"; in the schematic you see its wire split into two. Four NANDs are the
   classic XOR - the 74LS86 just puts it in one package.
5. It works: the open input of a TTL NAND reads as 1, and ¬(A ∧ 1) = ¬A. On a real board: **no**. The
   open input can pick up noise and flip, and in CMOS it wouldn't work at all (D1, 6c). Tie it to the
   other input (as in section 4c) or to +5 V. "Works in the simulator" is not "works on the bench".

Example circuits: `digital/projects/d2-four-gates.json` (section 2), `d2-three-ors.json` (section 4),
`d2-xor-from-nand.json` (exercise 4).

## D3 - Adding with gates

The full adder of section 3 (S2 = Cin, S1 = B, S0 = A):

| Cin | B | A | ones | sum (D0) | carry out (D1) |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 1 | 0 |
| 0 | 1 | 1 | 2 | 0 | 1 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 2 | 0 | 1 |
| 1 | 1 | 0 | 2 | 0 | 1 |
| 1 | 1 | 1 | 3 | 1 | 1 |

1. The table is the one of section 1: sum = XOR, carry = AND. "Half", because it has no input for the
   carry coming **in** from the column to the right - it can only be the first column. Two half
   adders plus an OR make a full adder, which is where the name comes from.
2. Sum = 1 exactly when an **odd** number of inputs is 1 - that's **parity**: XOR over all bits is the
   parity bit (D2, exercise 2). And carry out = 1 when **at least two** inputs are 1: the full adder's
   carry is a "majority vote". Read sum and carry as one 2-bit number and you get the count of ones:
   `11` = 3 in the last row. A full adder counts its inputs.
3. De Morgan: `¬(X ∧ Y) = ¬X ∨ ¬Y`. With X = NAND(A, B) = ¬(A ∧ B) and Y = NAND(Cin, P) = ¬(Cin ∧ P):
   `NAND(X, Y) = ¬X ∨ ¬Y = ¬¬(A ∧ B) ∨ ¬¬(Cin ∧ P) = (A ∧ B) ∨ (Cin ∧ P)`. Double negation cancels.
   The rule behind it: **AND-OR = NAND-NAND**. Any "OR of ANDs" can be built from NANDs alone.
4. a) 2 + 1 = 3 (`011`, D0 and D1 on), 3 + 1 = 4 (`100`, D2 only), 3 + 3 = 6 (`110`). The display
   shows 3, 4, 6. b) 3 + 3 = 6 = `110`: two 2-bit numbers can add up to more than 3, so the carry out
   becomes bit 2. In general: n bits + n bits need n + 1 bits. c) The display goes **dark**: the
   simulator shows nothing unless all four inputs are 0 or 1. The real MC14495 is a CMOS chip - an
   open input floats (D1, 6c). d) With S7 down (E = 0) the display follows the sum. With S7 up
   (E = 1) it **holds** the last value, whatever the switches do. Down again: it jumps to the current
   sum. That's a **latch** - a one-digit memory, and the first step to D4.
5. a) Bit 0: 2 gates, bits 1-7: 7 x 5 = 35, together **37 gates**: 15 XOR (4 chips of 74LS86), 1 AND
   (1 chip of 74LS08), 21 NAND (6 chips of 74LS00) = **11 chips**. b) Bit 0's carry comes from 1 gate
   (the AND); each further bit adds 2 NANDs (NAND(Cin, P), then the last NAND): 1 + 7 x 2 = **15 gate
   delays**, about **150 ns** before the carry out of bit 7 is valid. P is ready early in every column -
   the carry is the slow part: it **ripples** through. c) 150 ns fit into 1000 ns easily; but the adder
   is only one step of a cycle, and at 16 or 32 bits it gets too slow. Faster adders (the 74LS283, the
   adders in later CPUs) compute the carries in parallel: **carry look-ahead**.

Example circuits: `digital/projects/d3-half-adder.json` (section 2), `d3-full-adder.json` (section 3),
`d3-two-bit-adder.json` (section 4).

## D4 - The clock and a counter

The table of section 2 (clock out on D1, QA on D0), starting with QA = 0:

| step | clock (D1) | QA (D0) |
|---|---|---|
| press 1 | 1 | 0 |
| release 1 | 0 | **1** |
| press 2 | 1 | 1 |
| release 2 | 0 | **0** |

QA changes only when the button is **released**.

1. On the **falling edge** (1 → 0): the release. From 0 to F takes **15** presses; the 16th gives
   **0** again - 4 bits overflow like the byte in H1. The counter counts modulo 16.
2. QA: **2 s**, QB: **4 s**, QC: **8 s**, QD: **16 s**. Each output has half the frequency of the one
   before: 0.5 Hz, 0.25 Hz, 0.125 Hz, 0.0625 Hz. That's H1's rule again (there each step took 0.5 s, so
   bit 0 had a period of 1 s). A counter **divides** its input frequency by 2, 4, 8, 16 - real
   computers make their slower clocks this way from one crystal (the C64's 1 MHz CPU clock is derived
   from a much faster crystal, the same idea).
3. 6 = `0110`: **QB → RO 1, QC → RO 2**. It shows 0 ... 5 (and in the simulator a short 6, like the A
   of section 6). For 1 ... 6 the 74LS293 alone isn't enough - it can only reset to 0. Ways out: add 1
   before the display (an adder, D3), or use a counter chip that can be **loaded** with a start value
   (the 74LS161 and friends) - or just paint the dice's dots differently.
4. 12 = `1100`: **QC → RO 1, QD → RO 2**. The display shows 0 ... 9, then **A** and **b** for 10 and 11 -
   the MC14495 shows hex, it doesn't know about clock faces.
5. **One** LED lights, and with every count the light moves one place on: D0, D1, ... D7, then D0
   again (checked in the simulator: after 1 count D1, after 7 counts D7, after 8 counts D0). The
   counter's **QA, QB, QC** (0 ... 7) go into the gates; QD is only on the display. The gates (NOR,
   AND, NAND and inverters) form a **3-to-8 decoder**: each LED's signal is 1 for exactly one of the
   eight values. The same circuit, in one chip, is the 74LS138 - every computer
   uses it to select which memory chip answers an address (B5).
6. The simulator **keeps counting**: it ignores open reset inputs. A real 74LS293 would read both open
   R0 inputs as 1 (TTL, D1 section 6b) and stay in **reset**: the display shows 0 for ever. The
   simulator treats open gate inputs as 1, but not open R0 inputs - a good point for a test report to
   the author. On the bench: tie unused reset inputs to GND.

Example circuits: `digital/projects/d4-counter.json` (section 4), `d4-decade.json` (section 6).

## D5 - The ALU

All values below were run in the simulator (v0.70). A = S0-S3, B = S4-S7; C = Cn+4 (D4), V = OVR (D5).

1. Each sum:
   - **3 + 2 = 5**, C 0, V 0: fits both ways.
   - **9 + 8 → F = 1**, C 1, V 1: unsigned 17 = 16 + 1, so the 16 went into the carry. Signed, 9 is −7
     and 8 is −8: −15 doesn't fit into −8 ... 7.
   - **15 + 1 → F = 0**, C 1, V 0: unsigned 16 doesn't fit (carry). Signed it's −1 + 1 = 0: correct, no
     overflow.
   - **7 + 1 → F = 8**, C 0, V 1: unsigned 8 is fine. Signed 7 + 1 = 8 > 7: the result reads as −8,
     overflow.
2. Cn = 1 adds one more: 3 + 2 → **6**, 15 + 0 → 0 with carry. A carry in is what makes ALUs
   **chainable**: for 8 bits, the low chip's Cn+4 goes to the high chip's Cn, exactly like the carry
   between the columns of D3. A CPU does the same in software with `ADC` (add with carry) for numbers
   bigger than a byte.
3. Cn = 0 subtracts one more: 7 − 5 → **1**, 3 − 3 → **F** (= −1) with C 0. In subtraction Cn means "no
   borrow"; Cn = 0 is "a borrow came in from the lower part". The 6502's carry flag works the same way
   in `SBC`: carry set = no borrow. So a single-byte subtraction starts with `SEC`, or it would subtract
   one too many. (The 8085 and the Z80 do it the other way round: its carry flag **is** the borrow.)
4. 12 = `1100`, 10 = `1010`: AND = `1000` = **8**, OR = `1110` = **E**, XOR = `0110` = **6**. AND with a
   mask **clears** every bit where the mask is 0; OR **sets** every bit where the mask is 1; XOR
   **flips** every bit where the mask is 1. CLEAR gives 0, PRESET F, whatever A and B are.
5. So that either input can be the one subtracted, without rewiring: if A comes from a counter and B
   is a fixed value, you can have both "counter − 5" and "5 − counter". B − A with A = 12, B = 10:
   10 − 12 = −2 = **E**, Cn+4 = **0** (borrow).
6. Four bits instead of two, eight operations instead of one, and the carry and overflow flags - in
   one package. For 8 bits: two 74LS382, the same select lines and the same A/B wiring per nibble,
   **Cn+4 of the low chip → Cn of the high chip**. (Faster chips, like the 74LS181 with a 74LS182,
   compute the carries in parallel - D3, exercise 5.)
7. The simulator shows **nothing**: the display goes dark, F0-F3, Cn+4 and OVR are undefined (grey in
   Debug) - the simulator computes the ALU only when every input is 0 or 1. A real 74LS382 is TTL: an
   open Cn reads as **1**, so 3 + 2 would show **6**. Elsewhere the simulator reads open LS inputs as 1
   (D1, 6b), so this is worth a note to the author. On the bench: never leave Cn open.

Example circuits: `digital/projects/d5-alu-add.json` (section 3), `d5-alu-sub.json` (section 4).

## D7 - A traffic light

All example circuits were stepped through every state in the simulator (v0.70).

1. Every row agrees with the table, for example state 5 = `101`: NOT QC = 0 (red off), QA AND QB = 1 AND 0
   = 0 (yellow off), NAND(QA, QB) = 1 and QC = 1, so green = 1. State 7 = `111`: NAND(1, 1) = 0, green
   off; QA AND QB = 1, yellow on.
2. NOT (QA AND QB) **is** NAND(QA, QB): one gate instead of an AND plus a NOT - and on this board both
   come in their own chips, so it also saves wiring. Red needs no AND because one bit alone (QC) already
   separates "states 0-3" from "states 4-7": NOT QC is enough.
3. Pedestrian green = states 0-2 = QC = 0 **and** not (QA and QB) = **NOT QC AND NAND(QA, QB)**. Both
   parts already exist (IC 1 jack 2 and IC 4 jack 3), so one more AND does it: IC 1 jack 2 and IC 4 jack 3
   → IC 2 jacks 11, 12, IC 2 jack 10 → **D 0**. Pedestrian red = NOT pedestrian green: IC 2 jack 10 →
   IC 1 jack 3, IC 1 jack 4 → **D 1**. In state 3 the cars see red + yellow - they're about to go. The
   pedestrians need red **before** that, so the last ones can clear the crossing: a **safety time**.
4. With QD, states 0-7 and 8-15 take over the roles of "QC = 0" and "QC = 1":
   **red = NOT QD**; **yellow = QA AND QB AND QC** (states 7 and 15); **green = QD AND NOT yellow**. It
   fits: NOT QD (IC 1), AND(QA, QB) and AND(that, QC) = yellow (IC 2), NAND(AND(QA, QB), QC) = NOT yellow
   (IC 4), AND(QD, NOT yellow) = green (IC 2). Result: 7 s red, 1 s red + yellow, 7 s green, 1 s yellow.
   Longer phases cost one more counter bit, not more lamps.
5. Night mode:
   - red = NOT QC **AND NOT S0** (IC 2, AND 3, with S 0 NOT);
   - green = (QC AND NAND(QA, QB)) **AND NOT S0** (IC 2, AND 4);
   - yellow = (QA AND QB AND NOT S0) **OR** (QB AND S0). OR from NANDs (D2, D3): yellow =
     NAND( NAND(QA AND QB, NOT S0), NAND(QB, S0) ) - three NANDs (IC 4, NAND 2-4).

   With S0 = 1 yellow follows QB: on in states 2, 3, 6, 7, off in 0, 1, 4, 5 - 2 s on, 2 s off. It uses
   **all four ANDs and all four NANDs** - exactly what the board has. The `S 0 NOT` jack saves an
   inverter; without it IC 1 has spares.
6. Hardware: a longer green means new formulas, more counter bits, rewiring (exercise 4). Software: change
   a delay value or a few bytes in the table - no soldering. The hardware version runs **without a CPU**,
   can't crash and reacts in nanoseconds; the software version is easier to change and to extend (a
   pedestrian button is an `IN 12H` and a jump). Today's traffic lights use microcontrollers - plus a
   separate hardware **safety circuit** that makes "green for both directions" impossible.

Example circuits: `digital/projects/d7-traffic.json` (section 3), `d7-pedestrian.json` (exercise 3),
`d7-long.json` (exercise 4), `d7-night.json` (exercise 5).

## D8 - Comparing numbers

All three example circuits were checked in the simulator (v0.70) for every input: 256 pairs for
equality and the ALU comparator, 16 for the 2-bit "greater".

1. XOR plus NOT: IC 3 jack 3 → IC 1 jack 1, XNOR at IC 1 jack 2. From XOR alone: XOR with a fixed 1 on
   one input inverts (`x XOR 1 = NOT x`), so a second XOR with +5 V on one input is a NOT -
   **XNOR = XOR(XOR(A, B), 1)**, two XOR gates.
2. Code 1011 = S3 S2 S1 S0 = 1 0 1 1 (Bh). With B fixed, each XOR becomes either a wire (B = 0) or a NOT
   (B = 1), and "all bits equal" turns into "S0 = 1 and S1 = 1 and S2 = 0 and S3 = 1":
   **AND(AND(S0, S1), AND(S 2 NOT, S3))** - three ANDs, no XOR, no NOR. With fixed B the comparison is just
   an AND of the right switch or its NOT - exactly what an **address decoder** does (D4; a card on the bus
   answers when the address bits match its fixed code).
3. Each XOR says 1 for "different". A = B means **no** XOR is 1, which is NOR. `X0 AND X1 AND X2 AND X3`
   would say "**all** bits differ", so A = NOT B - a different question (A and B are complements).
4. A > B = A3·¬B3 + E3·A2·¬B2 + E3·E2·A1·¬B1 + E3·E2·E1·A0·¬B0 (Ei = XNOR(Ai, Bi)). Roughly 3 XNORs
   (3 XOR + 3 NOT), 4 ANDs for Ai·¬Bi (S4-S7 NOT give ¬B for free), 6 more ANDs for the products, 3 ORs -
   about **20 gates**. The board has 4 AND, 4 NAND, 4 NOR, 4 XOR: it doesn't fit. That's why the
   subtraction in section 4 (or a 74LS85) is the practical way.
5. 3 − E: the ALU computes 3 + 1 + ¬E = 5 with borrow, so D3 = 1, "3 < 14". Unsigned that's right, but
   as signed numbers −2 < 3, so the answer is wrong. For signed numbers, A < B is **F3 XOR OVR** (sign
   of the difference, corrected by the overflow): here F3 = 0 and OVR = 0, so 3 is not smaller - correct.
   CPUs have separate jumps for both (6502 `BCC` vs `BMI`/`BVS`, x86 `JB` vs `JL`). The 8085 has only the
   unsigned ones plus the sign flag; signed comparison takes extra instructions.
6. The cascading inputs (I A>B, I A=B, I A<B) say what the **lower** bits decided. A 74LS85 uses them
   only if its own four bits are equal. For two bytes: the low-nibble chip gets I A=B = 1, the others 0;
   its three outputs go to the cascading inputs of the high-nibble chip, whose outputs are the result.
   Like the ripple carry in D3: the decision travels from the low bits to the high ones.
7. `CMP #$20` subtracts 20h from A and keeps only the flags - that's section 4, eight bits wide; the
   difference is thrown away. `BEQ` reads **Z**, your D0 (A = B, "the character is a space"). Section 2
   would answer the same question; exercise 2 is the version with the fixed 20h.

Example circuits: `digital/projects/d8-equal.json` (section 2), `d8-greater.json` (section 3),
`d8-alu-compare.json` (section 4).

## D9 - The multiplexer

All three example circuits were checked in the simulator (v0.70): the one-bit mux for all 8 inputs,
the 4-bit mux for all 512 (16 switch values × 16 counter values × S7), the scanning version over a full
counter cycle.

Exercise 1:

| S | B | A | Y |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |

1. See the table: the upper half copies A, the lower half copies B.
2. S = 0: NOR(A, 0) = NOT A, and NOR(B, 1) = 0. The last NOR gives NOR(NOT A, 0) = A. S = 1: NOR(A, 1) =
   0, NOR(B, 0) = NOT B, the last NOR gives B. In general NOR-NOR is the mirror of NAND-NAND: it builds an
   **OR of ANDs** from inverted inputs - here the inverted inputs are A and B themselves, and the
   inversion lands where it belongs.
3. Free: three inverters of IC 1 (jacks 11/10, 13/12, 15/14), the four XORs of IC 3 and the six CMOS
   inverters of IC 5. A fifth bit is not possible: XOR and NOT can't make an AND - whatever you combine
   from them, flipping one input always flips the output or never does, and a mux has to ignore one
   input. (And there's no fifth counter bit anyway.)
4. Replace every S 7 by QD and every S 7 NOT by NOT QD (IC 1, jack 13 → 12): with QD = 0 (states 0-7)
   the switches get through, with QD = 1 (8-F) the counter. At 10 Hz you see the switch value for 0.8 s,
   then 8, 9, A ... F. Fast enough, the eye would see both at once: that's how **multiplexed displays**
   work - several digits share the segment lines, only one digit is switched on at a time, hundreds of
   times a second (clocks, calculators, the hex displays of many trainer boards).
5. - A = 0, B = X: Y = X AND S.
   - A = X, B = 1: Y = X OR S.
   - A = X, B = NOT X: Y = X XOR S.
   - A = 1, B = 0: Y = NOT S.

   With the right fixed inputs (0, 1, X or NOT X) a mux becomes **any** function. A 4-input mux with
   four stored bits on its inputs and two select lines is a complete 2-input truth table: a **lookup
   table**. An FPGA is mostly thousands of such tables plus programmable wiring.
6. Y0 = D AND NOT S, Y1 = D AND S - two ANDs, with `S 7 NOT` for NOT S. A decoder (the running light of
   D4: one output on, chosen by the counter) is a demultiplexer whose data input is fixed at 1 - or the
   other way round, a demultiplexer is a decoder with an enable input.
7. The three `rrr` bits choose one of eight sources (B, C, D, E, H, L, memory at (HL), A) for the ALU's
   second input: conceptually an **8-to-1 mux** for each of the eight data bits. Inside the real Z80 the
   registers sit on an internal bus and the selected one is switched onto it - the idea of section 4.

Example circuits: `digital/projects/d9-mux1.json` (section 2), `d9-mux4.json` (section 3),
`d9-scan.json` (exercise 4).
