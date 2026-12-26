# B4: Arithmetic - adding, overflow, negative numbers

A computer adds with gates (B2) on numbers of a fixed width (B1: 8 bits = 0 to 255). This lesson
shows what that fixed width means: numbers that "wrap around", negative numbers without a minus
sign, and a different way of storing numbers that calculators use.

Answers in `notes/B4.md`, solutions in `answers.md`, section B4.

## 1. Adding in binary

Like decimal addition with carrying, just with 1 + 1 = 10 (two):

```
  0110 0101      101
+ 0011 1001    +  57
  ---------    -----
  1001 1110      158
```

Column by column from the right: 1+1 = 0 carry 1, 0+0+1 = 1, 1+0 = 1, ...

One column of this is a little circuit from B2: the **sum bit** is A XOR B, the **carry** is
A AND B (a "half adder"; with the carry from the right it becomes a "full adder"). Eight full
adders in a row add two bytes. That's the heart of every CPU's arithmetic unit.

## 2. Overflow: when the result doesn't fit

An 8-bit register has no ninth bit:

```
  1111 1111      255
+ 0000 0001    +   1
  ---------
1 0000 0000      256 - but only 8 bits are kept: 0000 0000 = 0
^ the carry
```

The number **wraps around**, like a car's odometer going from 999999 to 000000. The CPU keeps the
lost bit in its **carry flag**, so a program can notice it and add the next byte with it - that's
how an 8-bit CPU adds 16- or 32-bit numbers.

Mathematically, 8-bit arithmetic is arithmetic **modulo 256**: every result is the remainder after
dividing by 256.

**Real example:** the Atari counts the frames in a 3-byte counter (24 bits) - after 3.9 days it
wraps to 0. The Blues BBS computes "time since" as `(now - start) & 0xFFFFFF` so that the wrap
does no harm (unit 6).

## 3. Negative numbers: two's complement

There is no minus sign in a byte. The trick used by practically every computer:

> **-x is the number that gives 0 when you add x** (with the wrap of section 2).

What gives 0 when added to 1? `1111 1111`: 255 + 1 = 256 = 0 in 8 bits. So `$FF` stands for **-1**.

To make -x: **flip all bits and add 1.**

```
 5  = 0000 0101
flip  1111 1010
 +1   1111 1011  = -5   check: 0000 0101 + 1111 1011 = 1 0000 0000 = 0  (8 bits)
```

With this "two's complement", a signed byte holds **-128 to +127**; **bit 7 is the sign** (1 =
negative). The same 8 bits mean different things depending on how the program reads them:

| Bits | as unsigned | as signed |
|---|---|---|
| `0000 0001` | 1 | 1 |
| `0111 1111` | 127 | 127 |
| `1000 0000` | 128 | -128 |
| `1111 1111` | 255 | -1 |

The nice part: the adder doesn't care. Adding works the same for both - subtracting `a - b` is just
`a + (-b)`.

## 4. BCD: decimal digits in a byte

Some machines store decimal digits directly, two per byte, one per nibble - **binary-coded
decimal**: `1987` becomes the bytes `19 87`. Each nibble is only 0-9 (`A`-`F` never appear).
Calculators and Atari BASIC store numbers this way (`1987` is `41 19 87 00 00 00` in
Atari BASIC). The 6502 even has a decimal mode that adds BCD directly.

## Exercises

**1. Add in binary** (8 bits; check in decimal)

a) `0000 1111 + 0000 0001`   b) `0101 0101 + 0010 1010`   c) `1000 0000 + 1000 0000` - what's
kept, and what's in the carry?

**2. Wrap-around**

a) 8 bits: 250 + 10 = ?   b) 16 bits: `$FFFF` + 2 = ?   c) 8 bits: 3 - 5 = ? (as unsigned)
d) The Atari's frame counter is 24 bits and counts 50 times a second. Show that it wraps after
   about 3.9 days.
e) The BBS stored `start = 16,777,000`; now the counter shows `200`. Compute `(200 - 16777000) &
   0xFFFFFF`. How many seconds is that?

**3. Two's complement**

a) Write -1, -2, -16, -128 as 8-bit binary and hex.
b) What signed value is `$F6`? `$80`? `$7F`?
c) Compute `7 - 3` as `7 + (-3)` in 8-bit binary.
d) Why is there one negative number more than positive ones (-128 but only +127)?

**4. Half adder** (B2 again)

Write the truth table of a half adder: inputs A, B; outputs SUM and CARRY. Which gates compute
SUM and CARRY?

**5. BCD**

a) Write 42 and 1988 in BCD. b) Is `$3A` a valid BCD byte? Why not? c) What's the decimal value of
the BCD bytes `20 26`?

**6. Thinking question**

A game stores a score in one byte. A player gets the 256th point. What do the others see on the
screen, and how would you have avoided it?
