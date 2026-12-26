# D8: Equal, greater, smaller - comparing numbers

Every program compares: is the key a space? Is the counter at 10 yet? Is the password right? In B10 you
saw the 6502's `CMP` followed by `BEQ` or `BCC`. Today you build the hardware that answers those
questions: first "equal?", then "greater?", and finally a complete comparator from the ALU of D5.

Answers in `notes/D8.md`, solutions in `digital/answers.md`, section D8. After D5 (ALU); B10 helps for
the last section.

## 1. One bit

Two bits A and B. When are they equal, when is A greater?

| A | B | A = B | A > B | A < B |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 0 |
| 0 | 1 | 0 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 1 | 1 | 0 | 0 |

- **A = B** is the opposite of XOR: XOR says "different". NOT XOR is called **XNOR** - the equality gate.
- **A > B** is only in the row A = 1, B = 0: **A AND NOT B**.
- **A < B** is **NOT A AND B**.

Exactly one of the three is 1 in every row. That always holds, for any width.

## 2. Four bits: equal

Two 4-bit numbers are equal when **all four** bit pairs are equal - when no XOR says "different".
"None of them is 1" is a NOR. The board's NORs have two inputs, so take two and combine them with an AND:

```
A = B  =  NOR(X0, X1) AND NOR(X2, X3)        Xi = Ai XOR Bi
```

| From | To | What |
|---|---|---|
| +5 V, GND | IC 3, IC 0, IC 2: jacks 16 and 7 | power for XOR, NOR, AND |
| S 0, S 4 / S 1, S 5 | IC 3 jacks 1, 2 / 4, 5 | X0, X1 |
| S 2, S 6 / S 3, S 7 | IC 3 jacks 11, 12 / 14, 15 | X2, X3 |
| IC 3 jacks 3, 6, 10, 13 | D 4, D 5, D 6, D 7 | which bit differs |
| IC 3 jacks 3, 6 | IC 0 jacks 2, 3 | NOR(X0, X1) at IC 0 jack 1 |
| IC 3 jacks 10, 13 | IC 0 jacks 5, 6 | NOR(X2, X3) at IC 0 jack 4 |
| IC 0 jacks 1, 4 | IC 2 jacks 1, 2 | AND ... |
| IC 2 jack 3 | **D 0** | ... = **A = B** |
| S 0 - S 3 | B/7S 1, 2, 4, 8; GND → B/7S E | A on the display |

**A = S0-S3, B = S4-S7.** Set both to the same number: D0 lights. Change one switch: D0 goes out and
D4-D7 show you which bit is different.

## 3. Two bits: greater

"Greater" is harder than "equal", because the bits are not equal partners: the **higher** bit decides
first. A1 A0 > B1 B0 when

- A1 = 1 and B1 = 0 (the high bit decides), **or**
- A1 = B1 and A0 = 1 and B0 = 0 (high bits equal, the low bit decides).

```
A > B  =  (A1 AND NOT B1)  OR  ( XNOR(A1, B1) AND A0 AND NOT B0 )
```

The board helps: **S 4 NOT** and **S 5 NOT** give NOT B0 and NOT B1 without an inverter.

| From | To | What |
|---|---|---|
| +5 V, GND | IC 2, IC 3, IC 1, IC 0: jacks 16 and 7 | power |
| S 1, S 5 NOT | IC 2 jacks 1, 2 | A1 AND NOT B1 → IC 2 jack 3, also → **D 6** |
| S 1, S 5 | IC 3 jacks 1, 2; IC 3 jack 3 → IC 1 jack 1 | XNOR(A1, B1) at IC 1 jack 2 |
| IC 1 jack 2, S 0 | IC 2 jacks 4, 5 | ... AND A0 |
| IC 2 jack 6, S 4 NOT | IC 2 jacks 11, 12 | ... AND NOT B0 → IC 2 jack 10, also → **D 7** |
| IC 2 jacks 3, 10 | IC 0 jacks 2, 3; IC 0 jack 1 → IC 1 jack 3 | OR = NOT NOR |
| IC 1 jack 4 | **D 0** | **A > B** |

**A = S1 S0, B = S5 S4.** D6 lights when the high bit decided, D7 when the low bit did.

## 4. The ALU compares for you

For four bits this way gets long (try exercise 4). There's a shorter one: **subtract**. A − B tells
you everything:

- the difference is **0** → A = B;
- **no borrow** (Cn+4 = 1, as in D5) → A ≥ B;
- **borrow** (Cn+4 = 0) → A < B;
- A ≥ B and not A = B → A > B.

| From | To | What |
|---|---|---|
| S 0 - S 3 / S 4 - S 7 | ALU A0 - A3 / B0 - B3 | A and B |
| GND, +5 V, GND | ALU S0, S1, S2 | 010 = A minus B |
| +5 V | ALU Cn | no borrow in |
| ALU F0 - F3 | B/7S 1, 2, 4, 8; GND → B/7S E | the difference |
| ALU F0, F1 / F2, F3 | IC 0 jacks 2, 3 / 5, 6 | NOR, NOR ... |
| IC 0 jacks 1, 4 | IC 2 jacks 1, 2; IC 2 jack 3 → **D 0** | ... AND = **A = B** |
| ALU Cn+4 | **D 1** | **A ≥ B** |
| IC 2 jack 3 → IC 1 jack 1; IC 1 jack 2, ALU Cn+4 → IC 2 jacks 4, 5 | IC 2 jack 6 → **D 2** | **A > B** |
| ALU Cn+4 → IC 1 jack 3 | IC 1 jack 4 → **D 3** | **A < B** |

(Power IC 0, IC 1 and IC 2 as before.) Try 5 and 7: the display shows E, and D3 says A < B.

That's exactly what the 6502 does with `CMP`: it subtracts, throws the difference away and keeps
the flags - **Z** for "equal", **C** for "not smaller" (like the ALU's Cn+4: 1 = no borrow). `BEQ` and
`BCC` then read your D0 and D3.

## Exercises

1. **XNOR.** The board has no XNOR gate. Build it twice: from XOR and NOT, and from XOR alone (hint:
   what does XOR do with a fixed 1 on one input?).
2. **The lock.** Make a combination lock: D0 lights only for the code **1011** on S0-S3. Use the circuit
   of section 2, but replace S4-S7 by fixed levels (+5 V and GND). Can you do it with fewer gates?
3. **Which half?** In section 2, why do the XOR outputs go into **NOR** gates and not into AND gates?
   What would `X0 AND X1 AND X2 AND X3` tell you?
4. **Four bits greater, by hand.** Write the formula for A > B with four bits in the style of section 3.
   How many gates would it need? Would it fit on the board?
5. **Signed.** In the ALU comparator, compare 3 and −2 (= E). What does D3 say? Is −2 smaller than 3?
   Which ALU output would help here? (D5, overflow.)
6. **The chip.** There's a ready-made 4-bit comparator, the **74LS85**, with outputs A>B, A=B, A<B and
   cascading inputs. What are the cascading inputs for? How would you compare two bytes with two chips?
7. **In a program.** A 6502 program looks for a space with `CMP #$20`, then `BEQ`. Which of your three
   circuits is the hardware for this comparison, and which flag does `BEQ` read?

## Questions

- Why is "equal" easier to build than "greater"?
- How does subtraction answer three questions at once?
- Why does a CPU need only "compare" plus jumps, and no separate "greater" instruction?
- Where in a computer is an "equal" circuit working all the time? (Think of D4's address decoder.)

Example circuits (Projekt → Datei importieren): `digital/projects/d8-equal.json` (section 2),
`d8-greater.json` (section 3), `d8-alu-compare.json` (section 4).
