# Solutions for the hands-on lessons (H1-H4)

Try first, then compare. All sketches were compiled for the Uno (arduino-cli, arduino:avr 1.8.8) and
their logic checked in a simulation on a PC on 2026-12-10: pins, the 595 chain, a bouncing button.
Times on real hardware are yours to measure: where a solution gives a number from the bench, it says
so.

## H1 - Counting in binary

1. Each step takes 0.5 s. Bit 0 changes at every step: on 0.5 s, off 0.5 s, a period of **1 s**. Bit 1
   changes every 2 steps: **2 s**. Bit i: **2^i s**; bit 7: **128 s** (64 s on, 64 s off). Each bit is
   twice as slow as the one to its right - that's what a binary counter is.
2. 127 = `0111 1111`, then 128 = `1000 0000`: seven LEDs go out, one comes on. 255 = `1111 1111`, then
   **0**: `n` is a `byte`, 8 bits; 256 would need a ninth, so it is lost - the byte *overflows* (B4).
3. Eight LEDs: 8 x 9 mA = **72 mA** - fine: under 20 mA per pin and under the 200 mA for the whole
   chip. With 100 Ω: 3 V / 100 Ω = **30 mA** per pin - over the 20 mA working limit, close to the
   40 mA absolute maximum; the LED might take it, the pin ages.
4. For example:
   ```cpp
   for (int i = 7; i >= 0; i--)
     Serial.print((n >> i) & 1);
   Serial.println();
   ```
5. a) `h1_fast`'s loop compiles to 30 clock cycles (counted in the compiled code: `in`, `lds`, `mul`,
   `andi`, `or`, `out`, ... and the jump back): one count = 30 / 16 MHz = **1.875 µs**. Bit 0 changes
   at every count: the period on D2 is **3.75 µs**, about **267 kHz**. Every 1.024 ms the Uno's timer
   interrupt (the one behind `millis()`) takes a few µs: you'll see a slightly longer step there.
   b) With eight `digitalWrite()`s one count takes several times longer: each call looks up the
   pin's port and bit in tables and checks for a timer (PWM) on that pin. Measure it on your Uno and
   divide by 8: that's one `digitalWrite()`. (Not measured on hardware for this course yet - note
   your number here.) The lesson is P1-P3's: the convenient way costs time.

## H2 - Bits and a button

1. Open: **HIGH** (the pull-up). Pressed: **LOW** (the pin is connected to GND). Without the
   pull-up, open: undefined - the input floats and may read HIGH, LOW or change by itself, e.g. when
   a hand comes near.
2. From the bench, not from here: typically a few edges, over well under a millisecond up to a few
   milliseconds, different on every press and often also when you let go. Cheap buttons bounce
   longer. That's why 20 ms is a safe waiting time. (In the PC simulation a bounce of 4 edges made the
   first sketch count **4** for one press and `h2_debounce` **1**.)
3. 20 ms is longer than the bouncing and shorter than a human press (about 100 ms or more). With
   2 ms some bounces may still get through. With 500 ms quick presses are lost: the button has to
   stay still half a second before it counts.
4. For example, with `byte light = 1;` instead of counting:
   ```cpp
   if (stable == LOW) {
     light = light << 1;          // one place to the left
     if (light == 0) light = 1;   // bit 7 was shifted out: start at bit 0
     show(light);
   }
   ```
   (`(light << 1) | (light >> 7)` does the same in one line: rotate left.)
5. In `setup()`: `pinMode(A0, INPUT_PULLUP);`, and a second copy of the debounce code for A0 with its
   own `last`, `stable`, `changed`, which does `n--`. After 0 comes **255** (`1111 1111`): the byte
   underflows, the other way round from H1, exercise 2.

## H3 - The shift register

1. /OE on 5 V: the outputs are switched off (high impedance): all LEDs stay dark, the data still
   shifts. /MR on GND: the shift register is held cleared - nothing can be shifted in. /MR open: it
   floats (a CMOS input, B7) and may reset the chip at random: never leave an input open.
2. 330 Ω: 8 x 9 mA = **72 mA** - over the 595's 70 mA total. 1 kΩ: 3 V / 1 kΩ = 3 mA, 8 x 3 mA =
   **24 mA**: well inside. The LEDs are dimmer, but clearly visible.
3. `LSBFIRST` sends bit 0 first, so it ends up on Q7: the pattern is **mirrored**. 1 lights the
   left-most LED (Q7), 2 the second from the left (Q6), 3 both.
4. With both clocks on one wire, the storage register takes the shift register's content at every
   clock edge - the content from *before* that edge: it is always **one step behind** (TI's SN74HC595
   datasheet says so too). After 8 pulses the LEDs show the number **shifted right by one**, and on
   the left the lowest bit of the number before: for n = 2 you see `1000 0001`, for 3 `0000 0001`
   (checked in a simulation). On the analyser: the outputs change at every clock pulse, not once.
5. From the bench, not from here: `shiftOut()` uses `digitalWrite()` for every bit, so one byte takes
   a few dozen µs (16 calls of `digitalWrite` for data and clock, plus the loop); `h3_myshift` does
   the same and is about as fast. The size: `h3_myshift` has **no `Serial`** - the serial library
   alone is more than 1 KB. Compare `h3_shift` without its `Serial` lines.

## H4 - Hex on two displays

1. Yours: write down the type and the pinout you found.
2. `2` = a b d e g = bits 0, 1, 3, 4, 6 = 1 + 2 + 8 + 16 + 64 = **0x5B**. `F` = a e f g = 1 + 16 + 32 +
   64 = **0x71**. H = b c e f g = **0x76**; L = d e f = **0x38**; P = a b e f g = **0x73**; U = b c d e f
   = **0x3E**.
3. The tens are `n / 10`, the ones `n % 10` (the remainder) - B4. For example:
   ```cpp
   show(DIGIT[n / 10], DIGIT[n % 10]);
   n++;
   if (n > 99) n = 0;
   ```
4. The **left** digit's byte comes first: it is pushed through U1 into U2, and U2 drives the left
   digit. Sent the other way round, the digits swap: 1F would show as F1. (Checked in the simulation:
   all 256 numbers show with the high nibble on the left.)
5. Take `h2_debounce`'s `loop()` and pin setup, and replace its `show(n)` by
   `show(DIGIT[n >> 4], DIGIT[n & 0x0F])` with `h4_hex`'s `show()` and table.
