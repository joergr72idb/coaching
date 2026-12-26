# H3: Fewer wires - the 74HC595 shift register

Eight LEDs took eight pins in H1. With two displays in H4 it would be sixteen - more than the Uno has
to spare. A **shift register** fixes that: the byte travels over **one** wire, bit after bit, and a
chip puts it back together on eight outputs. You read its datasheet (B8), wire it, and watch the
bits travel with the logic analyser.

Answers in `notes/H3.md`, solutions in `hands/answers.md`, section H3. After H1, B8 (datasheets);
the analyser part after B11.

## 1. What you need

| Part | How many |
|---|---|
| the H1 LEDs | 8 |
| **74HC595** | 1 |
| resistors **1 kΩ** (not 330 Ω - exercise 2) | 8 |
| capacitor 100 nF | 1 |
| the logic analyser, at 5 V | for section 5 |

Take the LEDs and resistors off D2-D9: from now on the 595 drives them.

## 2. How a shift register works

Inside the 74HC595 are two rows of 8 flip-flops (memory cells for one bit each):

```
DS (data) ──►[ shift register: 8 bits ]──► Q7' (to the next chip, H4)
                  ▲ SH_CP: each rising edge moves everything one place on and takes DS in
                  │
             [ storage register: 8 bits ]──► Q0 ... Q7 (the outputs)
                  ▲ ST_CP: a rising edge copies the shift register here (the "latch")
```

Sending a byte: for each of its 8 bits, put the bit on **DS**, then make a rising edge on **SH_CP**.
After 8 edges the byte sits in the shift register. One rising edge on **ST_CP** copies it to the
outputs - all 8 at once, so the LEDs never show the bits while they are travelling.

## 3. The circuit

The 74HC595 in its 16-pin case (the notch at the top, pin 1 to the left of it):

```
         ┌───U───┐
    Q1  1│       │16 VCC  ── 5 V
    Q2  2│       │15 Q0
    Q3  3│       │14 DS   ── D11 (data)
    Q4  4│       │13 /OE  ── GND (outputs on)
    Q5  5│       │12 ST_CP ── D10 (latch)
    Q6  6│       │11 SH_CP ── D13 (clock)
    Q7  7│       │10 /MR  ── 5 V (no reset)
   GND  8│       │ 9 Q7'  (free for now)
         └───────┘
```

- **VCC (16) to 5 V, GND (8) to GND**, and the 100 nF capacitor straight across pins 16 and 8: it
  keeps the supply steady when outputs switch.
- **/OE (13) to GND and /MR (10) to 5 V.** The bar means *active low* (B2): /OE = "output enable"
  works when it's LOW; /MR = "master reset" clears everything when it's LOW - so it has to be HIGH.
- **Q0-Q7** each through 1 kΩ to an LED, to GND: Q0 = bit 0 (right), Q7 = bit 7 (left).
- The three wires to the Uno: **D11 → DS, D13 → SH_CP, D10 → ST_CP.** These are the Uno's SPI pins
  (MOSI, SCK, SS): the analyser can decode the traffic as SPI.

## 4. The sketch

`arduino/h3_shift/h3_shift.ino`:

```cpp
void loop() {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, n);               // 8 bits, the highest first
  digitalWrite(LATCH, HIGH);                        // rising edge: the 8 bits appear on Q0-Q7
  Serial.println(n, BIN);
  n++;
  delay(500);
}
```

`shiftOut()` is part of the Arduino library. `arduino/h3_myshift/h3_myshift.ino` does the same by
hand, so you can see what's inside:

```cpp
void send(byte value) {
  digitalWrite(LATCH, LOW);
  for (int i = 7; i >= 0; i--) {                    // bit 7 first: it ends up on Q7
    digitalWrite(DATA, (value >> i) & 1);           // put the bit on the data line ...
    digitalWrite(CLOCK, HIGH);                      // ... the rising clock edge takes it in
    digitalWrite(CLOCK, LOW);
  }
  digitalWrite(LATCH, HIGH);                        // copy the 8 shifted bits to the outputs
}
```

The first bit sent is pushed on seven more times: it ends up furthest along, on Q7. That's why
`MSBFIRST` (bit 7 first) puts bit 7 on Q7.

## 5. With the logic analyser

Three channels: D11 (data), D13 (clock), D10 (latch), GND to GND, 5 V. Trigger on the rising edge of
the latch, sample at 4 MHz or more. You see eight clock pulses, the data line changing between them,
and the latch going high at the end. Add an **SPI decoder**: MOSI = D11, clock = D13, CS = D10 (active
low), mode 0, MSB first. It writes the byte above the trace in hex.

## Exercises

1. **The fixed pins.** What would happen with /OE on 5 V? With /MR on GND? With /MR not connected at
   all?
2. **The current.** The datasheet (NXP 74HC595) allows **70 mA** through VCC or GND in total, 35 mA
   per output. With 330 Ω each LED would take about 9 mA - how much at 255? And with 1 kΩ?
3. **The other way round.** Predict, then try: `LSBFIRST` instead of `MSBFIRST`. What do the LEDs show
   for 1, 2, 3?
4. **No latch.** Connect ST_CP to SH_CP (both to D13) and leave D10 free. What changes? Watch closely,
   and on the analyser.
5. **How long?** With the analyser: how long does one byte take with `shiftOut()`, and with
   `h3_myshift`? Why is `h3_myshift` (990 bytes) less than half the size of `h3_shift` (2094 bytes)?

## Questions

- What does the shift register do, and what does the storage register do?
- Why is the first bit sent the one that ends up on Q7?
- What does the bar in /OE and /MR mean?
- Two chips in a row: what is Q7' for?
