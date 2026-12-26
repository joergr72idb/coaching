# B1: Number systems - decimal, binary, hexadecimal

A computer only knows two states: current or no current, 1 or 0. Everything else - numbers,
letters, pictures, sound, programs - is built from those two. To read what a computer stores, you
need three ways of writing numbers: **decimal** (ours), **binary** (the computer's) and
**hexadecimal** (the short way to write binary).

Write your answers in `notes/B1.md`. Solutions: `answers.md`, section B1 - only after trying.

## 1. Decimal: what you already know, looked at closely

We count with ten digits, 0 to 9. The **position** of a digit gives its value:

```
   1     9     8     7
   |     |     |     +--  7 x    1  (10^0)
   |     |     +--------  8 x   10  (10^1)
   |     +--------------  9 x  100  (10^2)
   +--------------------  1 x 1000  (10^3)
                         = 1987
```

That's a **place-value system** with **base 10**. Each position is worth ten times the one on its
right. Nothing about it is special - we use ten because we have ten fingers.

## 2. Binary: base 2

Binary has two digits, 0 and 1. Each position is worth **twice** the one on its right:

```
position:   7    6    5    4    3    2    1    0
value:    128   64   32   16    8    4    2    1
```

Example: `1001 1011` (binary)

```
  1    0    0    1    1    0    1    1
128 +  0 +  0 + 16 +  8 +  0 +  2 +  1  = 155
```

One binary digit is a **bit**. Eight bits are a **byte**. A byte can hold 2^8 = 256 different
values: 0 to 255. Learn the row of values (1, 2, 4, 8, 16, 32, 64, 128, then 256, 512, 1024 ...)
by heart - you'll use it every day.

**Decimal to binary**, method 1 - take away the biggest power that fits:

```
155:  128 fits -> 1, rest 27
       64 no   -> 0
       32 no   -> 0
       16 fits -> 1, rest 11
        8 fits -> 1, rest 3
        4 no   -> 0
        2 fits -> 1, rest 1
        1 fits -> 1, rest 0          -> 1001 1011
```

Method 2 - divide by 2 again and again, the remainders read **from the bottom up**:

```
155 / 2 = 77 rest 1
 77 / 2 = 38 rest 1
 38 / 2 = 19 rest 0
 19 / 2 =  9 rest 1
  9 / 2 =  4 rest 1
  4 / 2 =  2 rest 0
  2 / 2 =  1 rest 0
  1 / 2 =  0 rest 1                  -> 1001 1011
```

## 3. Hexadecimal: base 16, the short form of binary

Binary is long and hard to read. Hexadecimal ("hex") has sixteen digits: 0-9 and then A-F:

| hex | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| decimal | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| binary | 0000 | 0001 | 0010 | 0011 | 0100 | 0101 | 0110 | 0111 | 1000 | 1001 | 1010 | 1011 | 1100 | 1101 | 1110 | 1111 |

The trick: **one hex digit is exactly four bits** (a "nibble"). So converting between binary and
hex needs no arithmetic - group the bits in fours from the right:

```
1001 1011          binary
   9    B          hex      -> 9B
```

And back: every hex digit becomes four bits. A byte is always exactly **two** hex digits
(`00` to `FF`), a 16-bit address always four (`0000` to `FFFF`).

Hex to decimal, by place value (each position worth 16 times the one on its right):

```
9B = 9 x 16 + 11 = 155
FBBA = 15 x 4096 + 11 x 256 + 11 x 16 + 10 = 64442
```

## 4. How the different machines write it

The same number, `155`, in the notations you'll meet in this course:

| Where | Hex | Binary |
|---|---|---|
| C, Python, most modern languages | `0x9B` | `0b10011011` |
| 6502 assembler (Atari, C64, Apple II) | `$9B` | `%10011011` |
| CPC BASIC (Locomotive BASIC) | `&9B` | `&X10011011` |
| Z80 assemblers (CPC) | `9Bh` or `#9B` or `&9B` | |
| hexdump tools (`xxd`) | `9b` | |

When a number has no prefix, it's usually decimal - but check. `10` can be ten, two or sixteen.

## Exercises

**1. Binary to decimal**

a) `0000 1111`   b) `1000 0000`   c) `1111 1111`   d) `0110 0100`   e) `0100 0001`

**2. Decimal to binary** (8 bits; use both methods at least once)

a) 64   b) 100   c) 127   d) 200   e) 255

**3. Binary to hex and back**

a) `1100 0000` → hex   b) `0111 1111` → hex   c) `A5` → binary   d) `3C` → binary

**4. Hex to decimal**

a) `$FF`   b) `$C000` (where the C64's free RAM block starts)   c) `&FBBA` (a port of the FujiNet
for the CPC)   d) `$D020` (the C64's border colour register)

**5. Decimal to hex**

a) 6502   b) 1987   c) 6128   d) 53280 - compare with 4d. Then find `POKE 53280` in
`../development-kit-c64-and-fujinet/samples/hello.bas`. What does that line do?

**6. Thinking questions**

a) How many different values fit in 16 bits? Why do 8-bit computers have at most 64 KB of memory
   ("K" = 1024 here)?
b) Why do programmers like hex more than decimal for memory addresses? (Try writing `$C000`,
   `$D000`, `$E000` in decimal.)
c) What's the biggest number in 3 hex digits? In 3 decimal digits? Why the difference?
d) A FujiNet packet starts with the byte `C0`. Write it in binary. Why might someone choose such a
   "rare-looking" value as a marker?

**7. Check yourself with the computer**

```sh
python3 -c "print(bin(155), hex(155), int('9B', 16), int('10011011', 2))"
```

Use this only **after** working by hand. Being fast at it in your head is the goal - you'll meet
hex in every unit.
