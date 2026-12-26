# D9: Two sources, one wire - the multiplexer

A CPU has many registers, but its ALU has only two inputs. In the Z80 (S3), three bits of the
instruction (`rrr`) choose **which** register goes into the ALU. The circuit that does this choosing is the **multiplexer**
(mux, data selector): several inputs, one output, and a select input that says which input gets
through. Today you build one, first for one bit, then for four - and on this board the four bits only
fit if each one is built differently. A good revision of De Morgan.

Answers in `notes/D9.md`, solutions in `digital/answers.md`, section D9. After D4 (counter) and D2/D3
(gates, De Morgan, NAND-NAND).

## 1. The idea

```
A ──┐
    ├── Y      S = 0: Y = A
B ──┘          S = 1: Y = B
    S
```

A railway switch for bits. In words: "Y is A when S is 0, **or** Y is B when S is 1":

```
Y = (A AND NOT S)  OR  (B AND S)
```

## 2. One bit from three NANDs

AND-OR becomes NAND-NAND (D2, D3), and the board gives you NOT S for free at the `S 7 NOT` jack:

```
Y = NAND( NAND(A, NOT S), NAND(B, S) )
```

| From | To | What |
|---|---|---|
| +5 V, GND | IC 4 jacks 16 and 7 | power |
| S 0, S 7 NOT | IC 4 jacks 1, 2 | NAND(A, NOT S) |
| S 1, S 7 | IC 4 jacks 4, 5 | NAND(B, S) |
| IC 4 jacks 3, 6 | IC 4 jacks 11, 12 | the last NAND ... |
| IC 4 jack 10 | **D 0** | ... = **Y** |
| S 7 | D 7 | which input is selected |

**A = S0, B = S1, select = S7.** With S7 down, D0 follows S0 and ignores S1. Flip S7: now it follows
S1.

## 3. Four bits - every bit a different way

Now a 4-bit mux: **A = S0-S3** (switches), **B = the counter QA-QD** (D4), select = S7. The display
shows whatever got through. Count the gates: three NANDs per bit makes 12 NANDs - the board has four.
But it also has four NORs, four ANDs and six NOTs. So:

| Bit | A | B | Built as | Gates |
|---|---|---|---|---|
| 0 | S 0 | QA | NAND-NAND (section 2) | 3 NAND |
| 1 | S 1 | QB | NOR-NOR: Y = NOR( NOR(A, S), NOR(B, NOT S) ) | 3 NOR |
| 2 | S 2 | QC | AND, AND, then OR = NAND of the inverted inputs | 2 AND, 2 NOT, 1 NAND |
| 3 | S 3 | QD | AND, AND, then OR = NOT NOR | 2 AND, 1 NOR, 1 NOT |

Four bits, four circuits, the same function - and every NAND, NOR and AND on the board in use.

| From | To | What |
|---|---|---|
| CLK Ausgang → Zähler CK A, Zähler QA → CK B, GND → RO 1 and RO 2 | | the counter (D4) |
| +5 V, GND | IC 0, IC 1, IC 2, IC 4: jacks 16 and 7 | power |
| **Bit 0:** S 0, S 7 NOT → IC 4 jacks 1, 2; QA, S 7 → IC 4 jacks 4, 5; IC 4 jacks 3, 6 → IC 4 jacks 11, 12 | | Y0 at IC 4 jack 10 |
| **Bit 1:** S 1, S 7 → IC 0 jacks 2, 3; QB, S 7 NOT → IC 0 jacks 5, 6; IC 0 jacks 1, 4 → IC 0 jacks 11, 10 | | Y1 at IC 0 jack 12 |
| **Bit 2:** S 2, S 7 NOT → IC 2 jacks 1, 2; QC, S 7 → IC 2 jacks 4, 5; IC 2 jack 3 → IC 1 jack 1; IC 2 jack 6 → IC 1 jack 3; IC 1 jacks 2, 4 → IC 4 jacks 14, 15 | | Y2 at IC 4 jack 13 |
| **Bit 3:** S 3, S 7 NOT → IC 2 jacks 11, 12; QD, S 7 → IC 2 jacks 14, 15; IC 2 jacks 10, 13 → IC 0 jacks 14, 13; IC 0 jack 15 → IC 1 jack 5 | | Y3 at IC 1 jack 6 |
| Y0, Y1, Y2, Y3 | B/7S 1, 2, 4, 8 and D 0 - D 3; GND → B/7S E | the output |
| S 7 | D 7 | the select |

Set a number on S0-S3 and clock the counter to another. S7 down: the display shows your switches.
S7 up: the counter. Two sources, one display.

## 4. Many sources, one bus

In a computer every register, the memory and every I/O card want to put data on the **same** eight
data lines. A mux in front of each user would be huge. Real buses use a different trick: each source
has outputs that can be switched **off** completely (tri-state, for example 74LS244/245), and a
decoder (D4, D8) makes sure only one is switched on at a time. Two outputs driving one wire at once is
the conflict that the DigiTrainer refuses to wire (D1) - on a real bus it costs a chip.

## Exercises

1. **The table.** Write the truth table of the one-bit mux (A, B, S → Y, eight rows) and check it on
   the board.
2. **NOR-NOR.** Prove bit 1's formula: what is NOR(A, S) when S = 0, and when S = 1? What does the
   last NOR make of it?
3. **What's left?** After section 3, which gates on the board are still free? Could you add a fifth bit?
4. **Scanning.** Instead of S7, let the counter's **QD** do the selecting (with a NOT, so the switches
   come first). STOP up, 10 Hz: what do you see? Where is this trick used in real devices?
5. **The mux as any gate.** Fix the one-bit mux's inputs and see what it becomes: A = 0, B = X? A = X,
   B = 1? A = X, B = NOT X? (S is the second input.) Why is the mux called a universal building block,
   and what has it to do with an FPGA?
6. **The other direction.** A **demultiplexer** sends one input D to output Y0 (S = 0) or Y1 (S = 1).
   Write the two formulas and build it with two ANDs. Which circuit from D4 is a demultiplexer?
7. **In the CPU.** On the Z80, `ADD A,B` (`80h`) and `ADD A,C` (`81h`) differ only in `rrr`. Where in the
   Z80 is a multiplexer working, and how many inputs does it have?

## Questions

- Why does a CPU need a multiplexer in front of its ALU?
- Why could you build the same function four different ways?
- Why isn't a bus built from multiplexers?
- What happens on a bus when the decoder switches on two sources at once?

Example circuits (Projekt → Datei importieren): `digital/projects/d9-mux1.json` (section 2),
`d9-mux4.json` (section 3), `d9-scan.json` (exercise 4).
