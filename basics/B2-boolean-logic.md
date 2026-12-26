# B2: Boolean algebra and logic gates

George Boole described in 1854 how to calculate with "true" and "false". A hundred years later
that became the mathematics of every computer: a chip is built from **gates**, each of which
calculates one small Boolean function of its inputs. In this lesson you learn the gates, how to
describe them with truth tables, and how to read a real circuit from the FujiNet for the CPC.

Answers in `notes/B2.md`, solutions in `answers.md`, section B2.

## 1. The basic operations

There are only two values: **0** (false, low voltage) and **1** (true, high voltage).

| Name | Written | Result is 1 when ... |
|---|---|---|
| NOT | ¬A, /A, A̅, `!A`, `~A` | A is 0 (it flips the value) |
| AND | A ∧ B, A · B, `A & B` | **both** inputs are 1 |
| OR | A ∨ B, A + B, `A \| B` | **at least one** input is 1 |
| XOR | A ⊕ B, `A ^ B` | the inputs are **different** |
| NAND | ¬(A ∧ B) | NOT of AND: not both are 1 |
| NOR | ¬(A ∨ B) | NOT of OR: neither is 1 |

## 2. Truth tables

A truth table lists every combination of inputs and the output. With two inputs there are four
combinations:

| A | B | AND | OR | XOR | NAND | NOR |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 |

With *n* inputs there are 2^n rows - with three inputs 8, with four 16. (B1: the powers of two
again.)

## 3. Rules to calculate with

| Rule | AND | OR |
|---|---|---|
| with 0 | A ∧ 0 = 0 | A ∨ 0 = A |
| with 1 | A ∧ 1 = A | A ∨ 1 = 1 |
| with itself | A ∧ A = A | A ∨ A = A |
| with its opposite | A ∧ ¬A = 0 | A ∨ ¬A = 1 |
| order doesn't matter | A ∧ B = B ∧ A | A ∨ B = B ∨ A |

Double NOT: ¬¬A = A.

**De Morgan's laws** - the most useful rules in hardware:

```
¬(A ∧ B) = ¬A ∨ ¬B        "not both"   is the same as "at least one is not"
¬(A ∨ B) = ¬A ∧ ¬B        "neither"    is the same as "both are not"
```

Check them yourself with a truth table (exercise 2).

## 4. Gates: logic you can buy

A gate is a tiny circuit that computes one function. They come four to six per chip, for example
in the 74-series that has existed since the 1960s:

```
 74LVC02:  four NOR gates      74LVC08: four AND gates      74LVC04: six NOT gates
 74LVC1G11: one AND gate with three inputs (on the FujiNet CPC board)
```

**Every** function can be built from NAND gates alone (or from NOR gates alone). A NOT is a NAND
with both inputs joined: ¬(A ∧ A) = ¬A.

## 5. Active low: when 0 means "yes"

Many signals in a computer are **active low**: the signal does its job when it is **0**. They
are written with a slash or a bar: `/RD` ("read, active low"), `/WR`, `/IORQ`, `/ROMEN`.

```
/RD = 1   the Z80 is not reading
/RD = 0   the Z80 is reading right now
```

Why? Partly history and electronics (pulling a line to ground is easy and safe). For you it
means: read `/RD = 0` as "read is active". Most mistakes in hardware logic are mistakes with
active-low signals.

## Exercises

**1. Truth tables**

a) Write the truth table for `A ∧ ¬B` (A and not B).
b) Write the truth table for a 3-input AND (`A ∧ B ∧ C`). How many rows? In how many is the output 1?

**2. De Morgan**

Prove `¬(A ∧ B) = ¬A ∨ ¬B` with a truth table: one column for each side. They must be the same in
all four rows.

**3. Build from NAND only**

a) Build NOT from one NAND. b) Build AND from two NANDs. c) (harder) Build OR from three NANDs.
Hint: De Morgan - `A ∨ B = ¬(¬A ∧ ¬B)`.

**4. A real circuit: ROMDIS on the FujiNet for the CPC**

The board must switch off the CPC's own ROM exactly when its ROM is selected (signal ROMSEL = 1)
**and** the CPU reads the upper ROM area (address lines A15 = 1 and A14 = 1). One gate does it:
a 74LVC1G11, a 3-input AND.

a) Write the truth table for `ROMDIS_EN = ROMSEL ∧ A15 ∧ A14`.
b) The upper ROM area is `$C000-$FFFF`. Write `$C000` and `$FFFF` in binary (B1). What do A15 and
   A14 (the two highest bits) have in common in the whole area? And at `$8000`?

**5. A real circuit with active-low signals: the data bus control**

On the same board, a 74LVC02 (four NOR gates) decides in which direction the data bus buffer
works. Two of its gates compute:

```
DIR  = NOR(/RD, /DRIVE)        DIR = 1: the board sends to the CPC;  DIR = 0: it listens
/OE  = NOR(/RD, DRIVE)         /OE = 0: the buffer is on;  /OE = 1: it is off
       where DRIVE = NOT /DRIVE (gate 1 of the same chip)
```

`/RD` is 0 while the CPC reads; `/DRIVE` is 0 when the board wants to answer.

a) Fill in this table:

| /RD | /DRIVE | DRIVE | DIR | /OE | buffer on? | direction |
|---|---|---|---|---|---|---|
| 1 | 1 | | | | | |
| 1 | 0 | | | | | |
| 0 | 1 | | | | | |
| 0 | 0 | | | | | |

b) In which row does the board put data on the CPC's bus? Does that make sense?
c) Why is it important that the buffer is **off** in row 3 (the CPC reads, but not from us)?
   What would happen otherwise? (Hint: who else answers a read?)
d) Gate 1 is `DRIVE = NOR(/DRIVE, /DRIVE)`. Which simple gate is a NOR with both inputs joined?

**6. Bits and logic together** (a preview of B3)

`&` in C works bit by bit: bit 0 with bit 0, bit 1 with bit 1, and so on.

a) `1100 1010 & 0000 1111` = ?   b) `1100 1010 | 0000 1111` = ?   c) `1100 1010 ^ 1111 1111` = ?
d) What does `& 0000 1111` do to any byte? And `^ 1111 1111`?
