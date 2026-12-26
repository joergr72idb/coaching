# H4: Hex on two 7-segment displays

A byte is two hex digits (B1): `C8` instead of `11001000`. In this lesson the Uno shows it like that,
on two 7-segment displays, each driven by its own 74HC595 - two shift registers in a chain, 16 bits
over the same three wires. First you find out how your displays are built, then you write the table
that turns a number into segments.

Answers in `notes/H4.md`, solutions in `hands/answers.md`, section H4. After H3.

## 1. What you need

| Part | How many |
|---|---|
| 7-segment displays, one digit each, both of the same type | 2 |
| 74HC595 | 2 |
| resistors 1 kΩ | 16 |
| capacitors 100 nF | 2 |
| the logic analyser, at 5 V | for section 6 |

## 2. A 7-segment display

Seven LEDs in the shape of an 8, plus a dot. The segments have fixed names:

```
      aaa
     f   b
      ggg
     e   c
      ddd   dp
```

All eight LEDs share one connection, the **common** pin (most displays have it twice, on the middle
pin of each row). There are two kinds:

- **common cathode** (CC): the common pin goes to **GND**; a segment lights when its pin is **HIGH**.
- **common anode** (CA): the common pin goes to **5 V**; a segment lights when its pin is **LOW** -
  active low again (B2).

The pinout differs from one type to the next: look it up in the display's datasheet, or find it
with a 1 kΩ resistor and 5 V (common to GND, the resistor from 5 V to one pin after the other; if
nothing lights at all, try common to 5 V and the resistor to GND - B9: always with the resistor).

## 3. The circuit: two 595s in a chain

Both 595s are wired as in H3 (VCC, GND, 100 nF, /OE to GND, /MR to 5 V), with two changes:

- **The chain:** the first 595 (U1) gets DS from **D11** as before. Its **Q7' (pin 9)** goes to **DS
  (pin 14) of U2**. SH_CP and ST_CP of both chips are connected together: D13 and D10.
- **The outputs:** on each chip **Q0 → a, Q1 → b, ... Q6 → g, Q7 → dp**, each through 1 kΩ. U1 drives
  the **right** digit, U2 the **left** one.
- **The common pins:** to GND (common cathode) or to 5 V (common anode).

```
D11 ──► U1 DS        U1 Q7' ──► U2 DS
D13 ──► SH_CP of U1 and U2
D10 ──► ST_CP of U1 and U2
U1 Q0-Q7 ──[1 kΩ]──► right digit a b c d e f g dp
U2 Q0-Q7 ──[1 kΩ]──► left digit  a b c d e f g dp
```

16 bits now go through the chain. The first 8 sent are pushed on through U1 into U2: so the sketch
sends the **left** digit first, then the right one.

## 4. Find your type: `h4_segtest`

`arduino/h4_segtest/h4_segtest.ino` lights the segments a, b, c, d, e, f, g, dp one after the other on
both digits, a second each, and prints on the serial monitor which one it means:

- **One segment lights at a time,** the one the monitor names: wired right, and the type in the
  sketch (`#define COMMON_ANODE 0`) is right.
- **All segments but one light:** your displays are common anode. Set `#define COMMON_ANODE 1` - the
  sketch then inverts every byte (`~`) before it sends it.
- **The wrong segment lights:** two wires are swapped. Note which, and fix the wiring.

## 5. The table: `h4_hex`

Each digit 0-F gets one byte: bit 0 = a ... bit 6 = g. For `1` only b and c light: `0000 0110` = `0x06`.

```cpp
const byte DIGIT[16] = {
  0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07,   // 0 1 2 3 4 5 6 7
  0x7F, 0x6F, 0x77, 0x7C, 0x39, 0x5E, 0x79, 0x71    // 8 9 A b C d E F
};

void loop() {
  show(DIGIT[n >> 4], DIGIT[n & 0x0F]);             // high nibble left, low nibble right
  ...
  n++;
  delay(500);
}
```

`b` and `d` are lower case: a capital B would look like an 8, a capital D like a 0. The table is the
same idea as `digits` in B10's `puthex`: a number goes in as an index, the right pattern comes out.
Set `COMMON_ANODE` as you found it, upload, and watch it count `00` to `FF`; the serial monitor shows
the same number in decimal, hex and binary.

## 6. With the logic analyser

D11, D13, D10 as in H3, plus Q7' of U1 (pin 9) on a fourth channel. Trigger on the latch. The SPI
decoder now shows **two** bytes per latch. On the fourth channel you see the bits leaving U1 for U2:
the same data line, delayed by eight clock pulses.

## 7. Other ways, and what comes next

Two 595s, one per digit, are the simplest way: every segment has its own output and stays lit
(*static*). With four or eight digits that gets big. The usual trick is **multiplexing**: one 595
for the segments of all digits, and a transistor per digit that switches its common pin. The digits
take turns, a few hundred times a second - too fast for the eye. Ready-made chips like the MAX7219 do
that for you.

What you've built is a small version of what a computer's address and data bus do (B5): bits on
wires, a clock that says when they count, and a latch that holds the result. In a real
microcomputer you meet the same ideas again, one level lower: B5 and the machine lessons S1-S9.

## Exercises

1. **Your displays.** Which type are they? Which pins are a-g, dp and common? Draw the pinout.
2. **The bytes.** Work out the bytes for `2` and `F` yourself from the drawing in section 2, and
   compare with the table. Then the letters H, L, P and U.
3. **Decimal.** Change `h4_hex` to count `00` to `99` in decimal instead (after 99 comes 00). Which
   two numbers do you need from `n`, and how do you get them?
4. **16 bits on the analyser.** Which byte comes first in the SPI decoder, the left digit or the
   right? Why must it be that way round? What would you see if `show()` sent them the other way?
5. **The button again.** Build in H2's debounced button (D12): each press counts one, shown in hex.

## Questions

- What is the difference between common cathode and common anode, and how does the sketch handle
  both?
- Why do `b` and `d` appear in lower case?
- How do 16 bits get to two chips over one data wire?
- What is multiplexing, and why don't you see the digits flicker?
