# D5: The ALU - one chip, eight operations

In D3 you needed seven gates to add two 2-bit numbers. Next to the display sits a chip that adds
two **4-bit** numbers - and subtracts, and does AND, OR and XOR on all four bits at once, chosen by
three select inputs. That's an **ALU**, an *arithmetic logic unit*: the part of every CPU that
actually calculates. And yes: it has the OR that D2 couldn't find.

Answers in `notes/D5.md`, solutions in `digital/answers.md`, section D5. After D4; B4 (two's
complement) is needed in sections 4 and 6.

## 1. The 74LS382 on the board

The ALU is built into the board, like the counter: no power cables. Its jacks (hover over them):

| Jacks | What |
|---|---|
| ALU A0-A3 | operand A, 4 bits (A0 = bit 0) |
| ALU B0-B3 | operand B, 4 bits |
| ALU S0, S1, S2 | which operation (table below) |
| ALU Cn | carry **in** |
| ALU F0-F3 | the result, 4 bits |
| ALU Cn+4 | carry **out** |
| ALU OVR | overflow (section 6) |

| S2 S1 S0 | Operation |
|---|---|
| 0 0 0 | CLEAR: F = 0000 |
| 0 0 1 | B minus A |
| 0 1 0 | A minus B |
| 0 1 1 | A plus B |
| 1 0 0 | A XOR B |
| 1 0 1 | A OR B |
| 1 1 0 | A AND B |
| 1 1 1 | PRESET: F = 1111 |

**All 14 inputs must be connected** - A, B, S and Cn. In the simulator an open input makes the whole
result undefined (exercise 7).

## 2. The wiring

Eight switches, eight operand bits: **A = S0-S3, B = S4-S7**. The operation and Cn are set with
cables to +5 V (1) or GND (0) - to change the operation, switch off and move a cable.

| From | To | What |
|---|---|---|
| S 0, S 1, S 2, S 3 | ALU A0, A1, A2, A3 | A |
| S 4, S 5, S 6, S 7 | ALU B0, B1, B2, B3 | B |
| ALU F0, F1, F2, F3 | D 0, D 1, D 2, D 3 | the result in binary |
| ALU F0, F1, F2, F3 | B/7S 1, 2, 4, 8 | the result in hex |
| GND | B/7S E | the display follows |
| ALU Cn+4 | D 4 | carry out |
| ALU OVR | D 5 | overflow |
| +5 V or GND | ALU S0, S1, S2, Cn | operation, carry in |

## 3. Adding

Operation **A plus B**: S2 = 0, S1 = 1, S0 = 1. **Cn = 0.** Switch on and set **3 + 2** - the
DigiTrainer author's first test of the ALU. Then **9 + 8**: what does the display show, and what does
D4 say?

## 4. Subtracting

Operation **A minus B**: S2 = 0, S1 = 1, S0 = 0. **Cn = 1** - for subtraction the carry input means
"no borrow". Try **7 − 5**, then **5 − 7**.

The chip subtracts by adding: A − B = A + (NOT B) + Cn. With Cn = 1 that's A + (NOT B + 1) - the
**two's complement** of B (B4). So 5 − 7 gives `1110` = E, which is −2 in 4-bit two's complement, and
Cn+4 = 0 says "I had to borrow".

## 5. Logic, four bits at a time

Move the select cables to **XOR (1 0 0)**, **OR (1 0 1)** and **AND (1 1 0)**. Set A = 12 (`1100`) and
B = 10 (`1010`) and write down F for each - predict first, bit by bit. Then try CLEAR and PRESET.

Every bit of A meets the same bit of B: four gates side by side, one per bit. That's what a CPU's
`AND`, `ORA` and `EOR` instructions do (B3, B10) - just with eight.

## 6. Carry or overflow?

Four bits can mean 0 ... 15 (**unsigned**) or −8 ... 7 (**signed**, two's complement). The ALU doesn't
know which you mean, so it reports for both:

- **Cn+4** (carry out): the unsigned result didn't fit into 4 bits.
- **OVR** (overflow): the signed result didn't fit into −8 ... 7.

Back to A plus B, Cn = 0. Set 5 + 4 and 15 + 1 and look at D4 and D5.

## Exercises

1. **Four sums.** Compute first, then on the board: 3 + 2, 9 + 8, 15 + 1, 7 + 1. For each write F,
   Cn+4 and OVR, and say for each why carry or overflow is 0 or 1.
2. **Carry in.** In A plus B, move Cn to +5 V. What changes? Why would anyone want a carry **in**?
   (Think of 8 bits and two ALU chips.)
3. **The borrow.** In A minus B, move Cn to GND and try 7 − 5 and 3 − 3. What does Cn = 0 do? The 6502
   has the same rule for `SBC`: why do 6502 programs write `SEC` before a subtraction?
4. **Masks.** For A = 12, B = 10, work out AND, OR and XOR on paper in binary, then check on the
   board. Which operation **clears** bits, which **sets** bits, which **flips** bits (B3)?
5. **Two subtractions.** Why does the chip have B minus A as well as A minus B? Set A = 12, B = 10 in
   B minus A: what do F and Cn+4 show?
6. **D3 again.** Your 2-bit adder of D3 needed 7 gates. What does the ALU give you in one chip? How
   would you build an **8-bit** adder from two 74LS382?
7. **Simulator or bench?** Remove the cable from ALU Cn and set 3 + 2. What does the simulator show?
   What would a real 74LS382 do with an open Cn (D1)? (A point for the author too.)

## Questions

- What does an ALU do that a single gate chip can't?
- Why can the same four output bits be −2 and 14 at the same time?
- Where in a CPU do the select inputs S0-S2 come from? (B5: the instruction.)
- Why are the flags of a CPU (carry, overflow, zero, negative) right next to its ALU?

Example circuits (Projekt → Datei importieren): `digital/projects/d5-alu-add.json`,
`d5-alu-sub.json` - wire your own first.
