# B9: Hands on - safe handling, the multimeter, power order

Real hardware is forgiving of many mistakes and unforgiving of a few. These machines are 40 years
old and can't be replaced from a shop. This lesson is the practical one: with the trainer, at
the table, with a real computer, a multimeter and a breadboard.

Answers in `notes/B9.md`, solutions in `answers.md`, section B9.

## 1. The rules at the table

1. **Plug and unplug only with everything off.** Expansion boards, joysticks on old machines,
   disk drives, ribbon cables: power off on **both** sides first. Hot-plugging is the most common
   way to destroy a 40-year-old chip.
2. **One change at a time**, then test. If something breaks, you know what it was.
3. **Stop rules:** a smell, anything warm to the touch, a current higher than expected - **unplug
   first, think afterwards.** (The FujiNet CPC bring-up plan: above 300 mA, USB out first, then the
   CPC off.)
4. **Static electricity (ESD):** touch something grounded (a metal case of a connected device,
   an ESD mat) before handling chips and boards. Hold boards at the edges, not on the pins.
5. **Old power supplies:** never open them. Original C64 power bricks are known to fail and send
   too much voltage; the trainer checks them before use.
6. **Check the connector orientation twice.** Edge connectors and ribbon cables can often be
   plugged in reversed or shifted by one pin.

## 2. The multimeter

| Setting | Symbol | Measures | How it's connected |
|---|---|---|---|
| DC voltage | V⎓ | voltage between two points | **in parallel**: black on GND, red on the point |
| resistance | Ω | resistance | circuit **unpowered**, part ideally out of circuit |
| continuity | ))) (beeper) | "are these two points connected?" | unpowered; it beeps below a few ohms |
| DC current | A⎓ | current through a wire | **in series**: the wire is opened, the meter in the gap |

**The classic mistake:** the meter set to current (A), then measured across a supply like a
voltage. In current mode the meter is almost a short circuit: the fuse blows - or worse.
**Always check the setting and the socket of the red lead before touching anything.**

For current, a **USB current meter** (a small plug between PC and board) is the easy and safe way
for USB-powered boards.

## 3. Power order

When two things with different supplies are connected, which one comes on first matters (B7,
section 3). The questions to ask:

- What happens to an input of an **unpowered** chip when the other side is already on?
- Is there a state where both sides drive the same line?
- Which pull resistors keep things safe while a microcontroller is still starting?

For the FujiNet CPC board the answer was designed in: the 74LVC parts tolerate 5 V while off,
and pull resistors keep the data bus and ROMDIS released. So both orders are safe - but the board
still follows a fixed order during bring-up, so that every measurement starts from the same state.

## 4. Bring-up: from "no power" to "it works"

A new circuit is switched on in stages, each with a check:

```
1. power OFF:   continuity check of every wire against the list; no short between supply and GND
2. power ON:    current through a meter - below the expected value? nothing warm after 5 minutes?
3. supply:      the right voltage at every chip's VCC pin
4. static:      the signals that should sit still (pull-ups, pull-downs) have the right level
5. dynamic:     then clocks, buses, firmware - with a logic analyser
```

This is how the trainer's bring-up plan for the FujiNet CPC board is built.

## 5. The logic analyser (a look ahead)

A multimeter shows a voltage that doesn't change. Bus signals change millions of times a second
(B5: 250 ns per Z80 tick). A **logic analyser** records many signals at once as 0/1 over time, and
shows them as a timing diagram. It "triggers" - starts recording - when a chosen signal changes.
The trainer's analyser is a Raspberry Pi Pico 2 with free firmware on gusmanb's V2 board: the Pico 2
alone takes 3.3 V only, so the board puts level shifters in front of it (B7) that take the 5 V
CPC - with its voltage switch on 3V3. All of it in [B11](B11-logic-analyser.md).

## Exercises (at the table, with the trainer)

**1. Before touching anything**

a) Set the multimeter to DC voltage. Which socket does the red lead go in? What would happen if
   it were in the "A" socket?
b) Measure a fresh 1.5 V battery. Then swap the leads. What does the display show?

**2. Resistance and continuity**

a) Measure a resistor marked with colour bands, then read its bands (look up the colour code).
   Do they agree? How much tolerance is printed (the last band)?
b) Use continuity to find which pins of a ribbon cable connector belong to wire 1 (the coloured
   edge). Why must the cable be unplugged?

**3. Measure a real machine** (the trainer powers it)

On the CPC 6128's expansion port with an adapter, nothing plugged in:
a) Measure between pin 27 and pin 2. What do you expect (B8, section 5)? What do you get?
b) Measure between pin 50 and pin 2. The pin carries a 4 MHz clock - what does a multimeter
   show for a signal that is 0 and 5 V, half of the time each? Why is that useful as a check?

**4. Ohm's law, measured**

Build on a breadboard: 5 V (or 3.3 V from a USB board), a 1 kΩ resistor, an LED to GND.
a) Predict the current (B7, exercise 1b). b) Measure the voltage across the resistor and calculate
the current with Ohm's law. c) Measure the current directly, in series. Do b and c agree?

**5. Pull-up**

Breadboard: a 10 kΩ resistor from 3.3 V to a free row, a wire from that row that you can touch
to GND.
a) Measure the row: wire free, then wire on GND. b) Calculate the current when it's on GND.
c) Why does nothing break, although you "short" the line to GND?

**6. Thinking questions**

a) Why is "unplug first, think afterwards" better than the other way round?
b) A board works with the CPC switched on first, but not the other way round. Which section of
   B7 would you read first, and what would you measure?
