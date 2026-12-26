# D3: Adding with gates - from half adder to a 2-bit adder

In B4 you added binary numbers on paper: column by column, with a carry. Here you build that out of
gates. First one column, then a column that takes a carry, then two columns side by side - and the
result appears on the 7-segment display. At the end you'll know what's inside every CPU's adder.

Answers in `notes/D3.md`, solutions in `digital/answers.md`, section D3. After D2; B4 (binary adding)
helps.

## 1. One column on paper

Adding two single bits gives four cases:

| A | B | A + B | carry | sum |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 2 = `10` | 1 | 0 |

Look at the **sum** column and the **carry** column and compare them with the four truth tables of
D2. You know both gates already.

## 2. The half adder

Sum = A XOR B, carry = A AND B. On the board: **S0 = A, S1 = B**.

| From | To | What |
|---|---|---|
| +5 V, GND | IC 3 jacks 16, 7 and IC 2 jacks 16, 7 | power for XOR and AND |
| S 0 | IC 3 jack 1 and IC 2 jack 1 | A |
| S 1 | IC 3 jack 2 and IC 2 jack 2 | B |
| IC 3 jack 3 | D 0 | sum |
| IC 2 jack 3 | D 1 | carry |

Switch on and add: 1 + 1 should light D1 only - `10`, read with bit 0 on the left as always on this
board.

## 3. The full adder

The half adder can't do column two of a sum, because there are **three** bits to add there: A, B,
and the carry from the column before. That's the **full adder**. **S2 = carry in.**

The **sum** is 1 when an odd number of the three inputs is 1: `A XOR B XOR Cin` - two XOR gates.

The **carry out** is 1 when A and B are both 1, or when the carry comes in and exactly one of A, B is
1. With P = A XOR B (you have it already from the sum):

```
Cout = (A ∧ B) ∨ (Cin ∧ P)
```

That needs an OR - and the board has none (D2). But De Morgan helps: `X ∨ Y = ¬(¬X ∧ ¬Y)`, and
`¬(A ∧ B)` is just a NAND. So:

```
Cout = NAND( NAND(A, B), NAND(Cin, P) )
```

Three NANDs, no OR, no NOT. Chip designers love this form.

| From | To | What |
|---|---|---|
| +5 V, GND | IC 3 and IC 4, jacks 16 and 7 | power |
| S 0, S 1 | IC 3 jacks 1, 2 | A, B into XOR 1 |
| IC 3 jack 3 | IC 3 jack 4 | P into XOR 2 |
| S 2 | IC 3 jack 5 | Cin into XOR 2 |
| IC 3 jack 6 | D 0 | **sum** |
| S 0, S 1 | IC 4 jacks 1, 2 | NAND(A, B) |
| S 2 | IC 4 jack 4 | NAND(Cin, P) ... |
| IC 3 jack 3 | IC 4 jack 5 | ... P |
| IC 4 jacks 3 and 6 | IC 4 jacks 11 and 12 | the last NAND |
| IC 4 jack 10 | D 1 | **carry out** |

Go through all eight combinations of S0, S1, S2 and fill in the table in your notes. Then open the
**schematic** - it's easier to follow than the cables.

## 4. Two bits, and a display

Now add two 2-bit numbers: **A = S1 S0, B = S3 S2** (0-3 each). Column 0 has no carry coming in: a
half adder is enough. Column 1 needs a full adder, fed with the carry of column 0. The board has
exactly enough gates: 3 of the 4 XORs, 1 AND, 3 of the 4 NANDs.

| From | To | What |
|---|---|---|
| +5 V, GND | IC 2, IC 3, IC 4, jacks 16 and 7 | power |
| S 0, S 2 | IC 3 jacks 1, 2 and IC 2 jacks 1, 2 | A0, B0: half adder |
| IC 3 jack 3 | D 0 | sum bit 0 |
| S 1, S 3 | IC 3 jacks 4, 5 | A1 XOR B1 = P1 |
| IC 3 jack 6, IC 2 jack 3 | IC 3 jacks 11, 12 | P1 XOR carry 0 |
| IC 3 jack 10 | D 1 | sum bit 1 |
| S 1, S 3 | IC 4 jacks 1, 2 | NAND(A1, B1) |
| IC 2 jack 3, IC 3 jack 6 | IC 4 jacks 4, 5 | NAND(carry 0, P1) |
| IC 4 jacks 3 and 6 | IC 4 jacks 11 and 12 | the last NAND |
| IC 4 jack 10 | D 2 | carry out = bit 2 |

The **7-segment display** (top right) shows a hex digit from four inputs with the weights **1, 2, 4,
8**, plus an input **E**. With E at 0 the display follows its inputs; with E at 1 it holds the last
value (a *latch*). Wire: D 0's signal (IC 3 jack 3) → **1**, IC 3 jack 10 → **2**, IC 4 jack 10 →
**4**, GND → **8**, GND → **E**.

Switch on, set 3 + 3, and read the display.

## Exercises

1. **Why "half"?** Fill in the half adder's table on the board. What can a half adder not do that you
   need for the second column of a sum?
2. **The full adder.** Fill in all eight rows. Then count, in each row, how many of the three inputs
   are 1, and compare with the sum column. What's the rule? Where did you meet it before?
3. **Proof by De Morgan.** Show on paper that `NAND(NAND(A, B), NAND(Cin, P))` equals
   `(A ∧ B) ∨ (Cin ∧ P)`. Two steps of B2 are enough.
4. **The display.** a) Compute 2 + 1, 3 + 1 and 3 + 3 first, then on the board. b) What is the
   largest result, and why does a 2-bit adder need **three** output bits? c) Leave input 8 of the
   display open: what happens, and why? (D1.) d) Trainer off: connect E to **S 7** instead of GND.
   Switch on with S7 down, set 2 + 1, then put S7 up and change the other switches. What does the
   display do? And when S7 goes down again?
5. **Bigger adders.** Build an adder for **8 bits** with this design: a half adder for bit 0, a full
   adder (2 XOR + 3 NAND) for each other bit. a) How many gates, and how many chips of four gates
   each? b) The carry has to pass through every column. How many gates does it pass from bit 0 to the
   carry out of bit 7? If one LS gate takes about 10 ns, how long until the carry out of bit 7 is
   valid?
   c) A 6502 at 1 MHz has 1000 ns per clock cycle. Is that a problem?

## Questions

- Why is adding "just logic"? What does a gate know about numbers?
- Which two signals of the full adder have their names from paper adding?
- Why does the simulator show the sum instantly, while a real adder needs time?
- The board has an ALU (SN74LS382) next to the display. What do you expect it does?

Example circuits (Projekt → Datei importieren): `digital/projects/d3-half-adder.json`,
`d3-full-adder.json`, `d3-two-bit-adder.json` - build your own first.
