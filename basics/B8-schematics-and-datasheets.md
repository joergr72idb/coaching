# B8: Reading schematics, pinouts and datasheets

Hardware is documented in three ways: **schematics** (how the parts are connected),
**pinouts** (which pin is which) and **datasheets** (what a part can and cannot do). This lesson
teaches you to read all three - with a real chip and the CPC's expansion port.

Answers in `notes/B8.md`, solutions in `answers.md`, section B8.

## 1. Schematic symbols

```
 resistor     ──┤▭├──    or  ──/\/\/──
 capacitor    ──┤├──
 LED          ──▷|──     (current flows in the arrow's direction; the bar is the cathode, -)
 ground       ──┴── with ⏚ underneath, or "GND"
 supply       labelled +5V, +3V3, VCC
 a wire junction    ──●──   (a dot = connected; crossing lines without a dot are NOT connected)
 gates:  AND  ═D─    OR  ═)─    a small circle ○ at an input or output = inverted (NOT)
```

Schematics often don't draw every wire: two lines with the **same name** (a "net label") are
connected, even on different pages. `A15` here and `A15` there are one wire.

## 2. Pin numbers

A chip in a DIP or SOIC package: find the **notch** or the **dot** - that's the pin 1 end. Pins are
counted **anticlockwise** looking from the top: down the left side, then up the right side.

```
          notch
       ┌───U───┐
   1 ──┤       ├── 20
   2 ──┤       ├── 19
   .   │  top  │   .
   .   │ view  │   .
  10 ──┤       ├── 11
       └───────┘
```

Connectors like the CPC's 50-pin edge connector have two rows: odd pins on one side, even pins on
the other. Always check which side is which **with a measurement** before plugging anything in
(B9) - pinouts on the internet disagree, as the FujiNet CPC project found out.

## 3. The datasheet

Every chip has one, usually from the manufacturer (free PDF). The parts you need most:

| Section | What it tells you |
|---|---|
| **Features / description** (page 1) | what it is, the supply range, the key property ("inputs accept up to 5.5 V") |
| **Pin configuration** | the pinout, pin names, which pin is pin 1 |
| **Function table** | a truth table (B2) of the control pins |
| **Absolute maximum ratings** | the limits: **exceed them and the chip may die**. Not a working range! |
| **Recommended operating conditions** | the working range: supply voltage, input voltages, temperature |
| **Electrical characteristics** | VIH, VIL, VOH, VOL (B7), currents |
| **Switching characteristics** | how fast: propagation delay in ns (B5, exercise 5) |

## 4. A real example: the 74LVC245A

The function table (simplified):

| /OE | DIR | What happens |
|---|---|---|
| L | L | B data to A bus |
| L | H | A data to B bus |
| H | X | isolated (both sides high-impedance) |

`L` = low, `H` = high, `X` = doesn't matter. "High-impedance" (Hi-Z) means the output is
switched off - as if the pin were not connected.

Pins (20-pin package): 1 = DIR, 2-9 = A1-A8, 10 = GND, 11-18 = B8-B1, 19 = /OE, 20 = VCC.

## 5. The CPC expansion port (a part)

| Pin | Signal | | Pin | Signal |
|---|---|---|---|---|
| 2 | GND | | 27 | +5 V |
| 43 | ROMDIS | | 49 | GND |
| 50 | CLOCK (4 MHz) | | | |

(The full table: *Das Schneider CPC Systembuch* by Günther Woigk, "Der Expansion-Port", p. 224.)

## Exercises

**1. Symbols**

Draw a schematic: a 5 V supply, a 300 Ω resistor and an LED to GND. Mark the LED's cathode.

**2. Pin counting**

a) In a 14-pin DIP, which pin is opposite pin 1? Opposite pin 3?
b) In the 74LVC245A, which pins are VCC and GND? Many 74-series chips put them at the corners:
   which corners?

**3. Function table**

a) On the FujiNet CPC board's data bus, A is the RP2350 side and B the CPC side. The CPC reads
   from the board: which values must /OE and DIR have?
b) What's the safe state when nobody knows yet what the CPC is doing - and which pin decides it?
c) Compare with B2, exercise 5: which gate output drives DIR, which one /OE?

**4. Absolute maximum vs recommended**

The datasheet says: supply voltage "absolute maximum -0.5 V to 6.5 V", "recommended 1.65 V to
3.6 V". a) Is 5 V on VCC allowed? Is it a good idea? b) Why are there two different tables?

**5. Find it yourself**

Download the datasheet of the 74LVC245A (search: "74LVC245A datasheet"; Nexperia and Texas
Instruments both make it). Find:

a) the maximum input voltage, b) VIH at VCC = 3.3 V, c) the propagation delay at 3.3 V,
d) what "Ioff" means and why the FujiNet CPC project cares about it (B7, section 3).

**6. Net labels**

In a schematic, a wire on page 1 is labelled `ROMSEL` and a pin on page 3 is labelled `ROMSEL`.
There's no line between them. Are they connected? How do you check on the real board? (B9.)
