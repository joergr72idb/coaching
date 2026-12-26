# B7: Voltage, current and logic levels - when is a 1 a 1?

B2 said "1 = high voltage, 0 = low voltage". This lesson says how high, how low, and what happens
when a 5 V computer from 1984 meets a 3.3 V chip from 2024. It's the reason the FujiNet for the CPC
has a level shifter on every single signal.

Answers in `notes/B7.md`, solutions in `answers.md`, section B7.

## 1. Voltage, current, resistance

| Quantity | Symbol | Unit | Picture with water |
|---|---|---|---|
| voltage | U (or V) | volt, V | the pressure |
| current | I | ampere, A (mA = 1/1000 A) | how much flows |
| resistance | R | ohm, Ω (kΩ = 1000 Ω) | how narrow the pipe is |

**Ohm's law:** `U = R × I` - or `I = U / R`, `R = U / I`.

```
5 V across 10 kΩ:   I = 5 V / 10,000 Ω = 0.0005 A = 0.5 mA
```

**Power** (turns into heat): `P = U × I`, in watts. A chip that gets warm uses power - a chip that
gets hot quickly is usually wired wrong.

**Ground** (GND, 0 V) is the reference: every voltage in a circuit is measured against it. Two
devices that talk must share the same ground - always connect GND first.

## 2. Logic levels: a 1 is a range, not a value

A real signal is never exactly 0 V or 5 V. So every chip family defines **ranges**:

```
5 V TTL (the CPC, C64, Atari, Apple II era):

 5.0 V  ┬
        │  reads as 1
 2.0 V  ┤  VIH min: anything above is a 1
        │  forbidden zone: undefined, may read as 0 or 1
 0.8 V  ┤  VIL max: anything below is a 0
        │  reads as 0
 0.0 V  ┴
```

Four numbers describe a chip:

| | Meaning | 5 V TTL | 3.3 V (RP2350) |
|---|---|---|---|
| VOH min | the lowest voltage the chip sends for a 1 | 2.4 V | 2.62 V |
| VOL max | the highest voltage it sends for a 0 | 0.4 V | 0.5 V |
| VIH min | the lowest voltage it accepts as a 1 | 2.0 V | 2.0 V |
| VIL max | the highest voltage it accepts as a 0 | 0.8 V | 0.8 V |

**Rule:** a connection works when the sender's VOH min ≥ the receiver's VIH min, and the sender's
VOL max ≤ the receiver's VIL max. The difference is the **noise margin** - room for interference.

Some 5 V chips are CMOS, not TTL: they need **0.7 × 5 V = 3.5 V** for a 1. A 3.3 V output can't
reach that.

## 3. Too much voltage: why 5 V can destroy a 3.3 V chip

Every input has a maximum voltage. For most 3.3 V chips it's about **VCC + 0.3 V** - around 3.6 V.
Inside the input are protection diodes to VCC: put 5 V on the pin, and current flows through the
diode into the 3.3 V supply. A little of that for a long time, or a lot briefly, and the chip
is damaged.

The RP2350 is listed as "5 V tolerant" - but only on some pins, and **only while it is powered**.
If the CPC is switched on before the board, 5 V reaches an unpowered chip. The FujiNet CPC
project therefore decided: **every CPC signal goes through a level shifter**.

## 4. Level shifters

The project uses the **74LVC245A**: 8 buffers in one chip, powered with 3.3 V, whose **inputs
tolerate 5.5 V** even when the chip is unpowered.

```
CPC (5 V) ──> 74LVC245A at 3.3 V ──> RP2350 (3.3 V)       5 V in, 3.3 V out: safe
RP2350    ──> 74LVC245A at 3.3 V ──> CPC                   3.3 V out: 3.3 ≥ 2.0 (TTL VIH): read as 1
```

The other direction works because the CPC's chips are TTL-level inputs: VIH 2.0 V, and a 3.3 V
output is comfortably above it.

## 5. Pull-up and pull-down resistors

An input that is connected to nothing ("floating") reads random values - it picks up noise like
an antenna. A **pull-up** resistor (to VCC) makes it read 1 when nobody drives it; a **pull-down**
(to GND) makes it read 0. Whoever drives the line actively wins, because the resistor is weak
(typically 1-100 kΩ).

On the FujiNet CPC board: a pull-up keeps `/DRIVE` high (= "don't drive the data bus") and a
pull-down keeps `ROMSEL` low while the RP2350 is starting or off. So the board is harmless before
its firmware runs.

## 6. Open collector / open drain

Some outputs can only pull **down** (or let go). Several of them can share one line with one
pull-up: whoever pulls it low wins, nobody fights. The CPC's `ROMDIS` and `WAIT` lines work this
way - that's how several expansion boards can share them.

## Exercises

**1. Ohm's law**

a) 3.3 V across a 10 kΩ pull-up shorted to GND by a closed switch: what current flows?
b) An LED needs 10 mA and drops 2 V. In series with a resistor at 5 V: which resistor? (The rest
   of the voltage, 3 V, is across the resistor.)
c) The same LED at 3.3 V?
d) A board draws 150 mA from 5 V USB. How much power is that?

**2. Levels**

a) Which of these voltages does a 5 V TTL input read as 0, as 1, or undefined: 0.3 V, 1.4 V, 2.6 V,
   4.9 V?
b) A Z80 output (VOH min 2.4 V) drives a 3.3 V input with VIH min 2.0 V. Does it work? What's the
   noise margin?
c) The same Z80 output drives a 5 V CMOS input (VIH = 0.7 × VCC). Does it work?
d) An RP2350 output (VOH min 2.62 V) drives a TTL input of the CPC. Does it work?

**3. Why the shifter?**

a) Name two situations in which the RP2350's "5 V tolerant" pins could still be damaged by the CPC.
b) Why does the 74LVC245A help even when the CPC is switched on first? (Section 4.)

**4. Pull resistors**

a) A 10 kΩ pull-up to 3.3 V. The RP2350 drives the line low. What current flows through the
   resistor? Is that a problem?
b) What does an input with neither pull-up nor driver read? Why is that dangerous for `/DRIVE`?

**5. A design decision**

The FujiNet board for the CPC powers its level shifters at 3.3 V rather than 5 V, on the side that
faces the CPC's 5 V Z80. Find the reason with the table in section 2.
