# H2: Bits and a button - counting by hand, and why a button lies

In H1 the Uno counted by itself. Now you count: one press, one step. It sounds trivial, and the
first try goes wrong in an interesting way - the logic analyser shows why. Then you change single
bits with the masks from B3.

Answers in `notes/H2.md`, solutions in `hands/answers.md`, section H2. After H1 and B3; B2 helps
(active low).

## 1. What you need

The H1 circuit, plus one **push button** and a jumper wire. The logic analyser for section 4.

## 2. An input with a pull-up

The button goes between **D12 and GND** - nothing else. In `setup()`:

```cpp
pinMode(BUTTON, INPUT_PULLUP);
```

`INPUT_PULLUP` switches on a resistor inside the chip (20-50 kΩ, says the ATmega328P's datasheet)
from the pin to 5 V. With the button open, that resistor pulls the pin up: `digitalRead()` gives
`HIGH`. Pressed, the button connects the pin straight to GND: `LOW`. So **pressed = LOW**: the
button is *active low* (B2). The only current is the one through the pull-up: 5 V / 20-50 kΩ, a tenth to a quarter of a milliampere.

Without the pull-up an open input "floats": it reads whatever it picks up from the air (B7).

## 3. The first try: count on the edge

`arduino/h2_button/h2_button.ino`:

```cpp
void loop() {
  byte now = digitalRead(BUTTON);
  if (last == HIGH && now == LOW) {                 // falling edge: the button was just pressed
    n++;
    show(n);
    Serial.println(n);
  }
  last = now;
}
```

Counting while the button is `LOW` would count thousands of times per press - `loop()` runs very
fast. So the sketch counts the **edge**: the moment the pin goes from `HIGH` to `LOW`. `show()` is
H1's loop of eight `digitalWrite()`s.

Press it twenty times, slowly, and watch the serial monitor. Does every press count exactly one?

## 4. What the analyser sees

Channel 0 on D12, GND to GND, 5 V. Set the **trigger** to a falling edge on channel 0, the sample
rate to 1 MHz, and press once. Zoom in on the start: the pin doesn't go cleanly from `HIGH` to `LOW`.
For a short time it jumps back and forth - the metal contacts **bounce** before they settle. The
Uno is fast enough to see every one of those jumps as a press.

## 5. Debouncing

`arduino/h2_debounce/h2_debounce.ino` only believes the button when it has stayed the same for
20 ms:

```cpp
void loop() {
  byte now = digitalRead(BUTTON);
  if (now != last) {                                // it moved: start waiting again
    changed = millis();
    last = now;
  }
  if (millis() - changed >= STEADY_MS && now != stable) {
    stable = now;                                   // it has been steady long enough
    if (stable == LOW) {                            // a real press
      n++;
      show(n);
      Serial.println(n);
    }
  }
}
```

`millis()` is the Uno's clock: the milliseconds since the start (like the Atari's jiffies in P1).
Every change restarts the wait; only a state that holds for 20 ms is taken.

## 6. Bits with masks

`show()` takes any byte. With B3's operators you can change single bits of `n` before you show it:

```cpp
n | 0x01            // sets bit 0
n & 0xFE            // clears bit 0
n ^ 0xFF            // inverts all bits
n << 1              // shifts all bits left by one: times 2
(n >> 4) & 0x0F     // the high nibble, moved down
```

## Exercises

1. **Open and pressed.** What does `digitalRead(12)` give with the button open, and pressed? What
   would it read without the pull-up, with the button open?
2. **How long does it bounce?** With the analyser: how many edges does one press make, and how long
   from the first edge to the last? Press ten times: always the same? And when you let go?
3. **The waiting time.** Why 20 ms? What happens with 2 ms? With 500 ms - press quickly a few times.
4. **A running light.** Change `h2_debounce` so that each press moves **one** lit LED one place to
   the left, and after bit 7 it starts at bit 0 again. Use a byte with exactly one bit set.
5. **Down as well.** A second button on A0 (A0 is also digital pin 14) counts down. What does the
   display show after 0 when you count down - and why?

## Questions

- Why is a button with a pull-up active low?
- What is an edge, and why does the sketch count edges and not states?
- What does bouncing mean, and why do you see it only with a fast computer?
- Name two ways to debounce: one in software, one in hardware.
