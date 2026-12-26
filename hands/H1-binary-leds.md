# H1: Counting in binary - 8 LEDs on an Arduino Uno

B1 wrote binary numbers on paper. Here a byte gets eight lights: an Arduino Uno counts from 0 to
255, each LED shows one bit, and the serial monitor shows the same number in decimal, hex and
binary. At the end you watch the eight lines with the logic analyser - and measure how fast a
microcontroller really is.

Answers in `notes/H1.md`, solutions in `hands/answers.md`, section H1. After B1; B7 helps with the
resistors.

## 1. What you need

| Part | How many |
|---|---|
| Arduino Uno with USB cable | 1 |
| breadboard, jumper wires | 1 |
| LEDs (red is easiest) | 8 |
| resistors 330 Ω | 8 |
| the logic analyser (B11), switched to **5 V** | for section 6 |

The sketches are in `arduino/`. Open `arduino/h1_count/h1_count.ino` in the Arduino IDE, choose the
board **Arduino Uno** and its port, and upload.

## 2. The Uno in two minutes

The Uno's heart is an **ATmega328P**: an 8-bit microcontroller at **16 MHz** with 32 KB of flash
(the program), 2 KB of RAM and 1 KB of EEPROM: a whole computer in one chip. Its pins D0-D13 and A0-A5 can each be an input or an output. An output is either 0 V
(`LOW`) or 5 V (`HIGH`).

**D0 and D1 stay free:** they are the serial line to the PC (upload and serial monitor). That's why
the LEDs start at D2.

## 3. The circuit

Each LED gets its own resistor: from the pin through the resistor to the LED's long leg (anode),
from the short leg (cathode) to GND.

```
D2 ──[330 Ω]──►|── GND      bit 0 (the right-most LED)
D3 ──[330 Ω]──►|── GND      bit 1
 ...
D9 ──[330 Ω]──►|── GND      bit 7 (the left-most LED)
```

Put the LEDs in a row with **bit 7 on the left**, as you write a binary number. Why 330 Ω? The pin
gives 5 V, a red LED takes about 2 V, so 3 V are left for the resistor: I = 3 V / 330 Ω ≈ 9 mA
(B7, Ohm's law). The ATmega328P allows 40 mA per pin as an absolute maximum (20 mA is a good working
limit) and 200 mA through its supply pins in total.

## 4. The sketch

`arduino/h1_count/h1_count.ino`:

```cpp
const byte LED_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // LED_PIN[i] shows bit i

byte n = 0;                                         // 8 bits: 0 ... 255, then 0 again

void setup() {
  for (byte i = 0; i < 8; i++)
    pinMode(LED_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (byte i = 0; i < 8; i++)
    digitalWrite(LED_PIN[i], (n >> i) & 1);         // bit i of n: shift it down, mask the rest
  Serial.print(n);                                  // decimal
  Serial.print('\t');
  Serial.print(n, HEX);
  Serial.print('\t');
  Serial.println(n, BIN);
  n++;                                              // after 255 comes 0: the byte overflows
  delay(500);
}
```

An Arduino program has two parts: `setup()` runs once at the start, `loop()` runs again and again,
for ever. The language is C++ - for these programs the same as the C of P2. `(n >> i) & 1` is B3:
shift bit i down to position 0, then mask everything else away.

Open the serial monitor (magnifier icon, 9600 baud) and watch:

```
5	5	101
6	6	110
7	7	111
8	8	1000
```

## 5. Watch it count

Look at the LEDs before you read on. Which one blinks fastest? Which one hardly moves? What happens
at 127 → 128, and at 255?

## 6. With the logic analyser

Connect channels 0-7 of the analyser to D2-D9 (channel 0 = D2 = bit 0) and its GND to the Uno's
GND. **Set the analyser's switch to 5 V.** Record a few seconds at a low sample rate (1 kHz is
enough at 500 ms per step). You see eight square waves; each one twice as slow as the one above it.
Most analyser programs can show the eight channels as one **bus**: a number per moment, in hex.

Then upload `arduino/h1_fast/h1_fast.ino`: the same counter **without** `delay()` and without
`digitalWrite()` - it writes the bits straight into the chip's port registers:

```cpp
void loop() {
  PORTD = (PORTD & 0x03) | (n << 2);        // bits 0-5 of n -> D2-D7, keep D0 and D1
  PORTB = (PORTB & 0xFC) | (n >> 6);        // bits 6-7 of n -> D8, D9, keep the rest
  n++;
}
```

The LEDs now just glow. Record with a high sample rate (several MHz) and measure the period on D2.

## Exercises

1. **Fast and slow.** With `delay(500)`: how long is one full on-off period of bit 0? Of bit 1? Of
   bit 7? Find the rule.
2. **Overflow.** What does the serial monitor show after 127, and after 255? Write both steps in
   binary. Why does `n` go back to 0?
3. **The current.** One LED with 330 Ω takes about 9 mA. How much do all eight take at 255? Is that
   allowed? What would 100 Ω mean for one pin?
4. **Leading zeros.** `Serial.println(n, BIN)` prints `101`, not `00000101`. Write a loop that always
   prints all 8 bits.
5. **How fast?** a) With the analyser: what is the period on D2 with `h1_fast`, and how long does one
   count take? How many clock cycles is that at 16 MHz? b) Remove `delay()` and the five `Serial`
   lines from `h1_count` and measure again on D2. How much slower is `digitalWrite()`?

## Questions

- Why is the right-most LED bit 0 and not bit 1?
- What do `setup()` and `loop()` do?
- Why do D0 and D1 stay free?
- What does the resistor protect, the LED or the pin?
