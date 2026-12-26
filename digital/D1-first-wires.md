# D1: First wires - switches, LEDs, power and the first gate

B2 drew gates on paper. Here they get real wires, but in the browser: the **DigiTrainer** is a
simulator of the TEL Digi-Trainer 2, an old school trainer for digital electronics, built from
photos of the real board. You plug patch cables between jacks, switch on, flip switches and watch
LEDs - and the simulator tells you when you would have burnt something on a real bench.

Answers in `notes/D1.md`, solutions in `digital/answers.md`, section D1. After B2; B7 helps with
section 6.

## 1. Open the DigiTrainer

**<https://manibecker.github.io/DigiTrainer/>** - a browser is all you need, on a PC or a tablet.
This lesson was written with version **v0.70**. The simulator is still growing: if something looks
different, note it.

The board is German, like the original: *Schalter* = switch, *Buchse* = jack, *Hauptschalter* =
main switch. Hover over a jack and its name appears.

**Golden rule: wire only while the trainer is OFF.** The simulator won't let you plug cables while
it's on (the status line says "Power ON - Wiring disabled") - just like on a real bench,
where you never rewire a live circuit.

| To do | How |
|---|---|
| plug a cable | drag from one jack to another |
| remove a cable | click it to mark it, then **Del** - or right-click it |
| undo | **Ctrl+Z** or the **↶** button |
| zoom | mouse wheel, or **+** / **−** |
| see the levels | tick **Debug** (red = 1, light blue = 0, grey = undefined) |
| save your circuit | **Projekt** - in the browser, or as a JSON file |

## 2. A tour of the board

Find each of these on the board before you go on:

- **Main switch** (top left) with its red power light.
- **+5 V and GND jacks**: twelve of each, spread over the board. All +5 V jacks are connected
  inside, all GND jacks too.
- **Switches S0-S7** (bottom): each has **two** jacks - `S n` gives the switch's level, `S n NOT`
  the opposite.
- **LEDs D0-D7** (bottom right): each lights when its jack `D n` gets a 1.
- **L0-L4**: five passive rails of four jacks each - just connected to each other, nothing else.
  Handy as a distribution point.
- **IC sockets 0-5** with real chips in them: 74LS02 (NOR), 74LS04 (NOT), 74LS08 (AND), 74LS86
  (XOR), 74LS00 (NAND) and a CD4069 (CMOS NOT).
- For later lessons: the clock generator, a 4-bit counter, the 7-segment display, an ALU and an A/D
  converter.

## 3. A switch, an LED

Trainer OFF. One cable: **S 0 → D 0**. Switch on, flip S0. Then add a second cable (switch off
first!): **S 0 NOT → D 1**.

Now tick **Debug**. The cables take the colour of their level, and the 0/1 appears under the
switches and LEDs. Flip S0 and watch the colours.

## 4. A whole byte

Wire all eight: S0 → D0, S1 → D1, ... S7 → D7. Now the board shows a byte. Look closely **where
bit 0 is** - on the left or on the right? (Compare with H1, if you did it.)

Save it: **Projekt** → give it a name → save in the browser; then also **export** it as a JSON file.
Open the file in a text editor: what does the simulator store?

## 5. The first gate: a NOT

Now a real chip: the **74LS04** in **socket 1** has six inverters. A chip needs power, like every
chip on every board: +5 V on its VCC pin, GND on its GND pin. Without them it does nothing.

A trap first: the 74LS04 has **14 pins**, but socket 1 has **16 jacks**. Pins 1-7 sit on jacks 1-7;
pins 8-14 sit on jacks **10-16**. Two jacks (8 and 9) are not connected. So the chip's VCC (pin 14)
is on **jack 16**. Hover over a jack: the simulator shows what's behind it.

Remove the cables from section 4, then wire:

| From | To | What |
|---|---|---|
| +5 V | IC 1 jack 16 | VCC |
| GND | IC 1 jack 7 | GND |
| S 0 | IC 1 jack 1 | input 1A |
| IC 1 jack 2 | D 0 | output 1Y |

Switch on, flip S0, fill in the truth table in your notes. (The DigiTrainer manual's experiment 1
does the same - this lesson then goes further.)

## 6. When nothing lights up

Real circuits fail in a few typical ways. Try each one on purpose, and **predict first**:

**a) No GND.** Remove the GND cable from jack 7. Switch on, flip S0.

**b) An open input.** Put GND back. Now remove the cable S 0 → jack 1, so the input hangs in the
air. With Debug on: what does D0 show? In real TTL (the "LS" family), an open input acts like a 1.

**c) The same with CMOS.** Socket 5 holds a **CD4069**, the CMOS cousin of the 74LS04. It has 14
pins in a **20**-jack socket: VCC (pin 14) is on **jack 20**, GND on jack 7, the first inverter's
input on jack 1 and output on jack 2. Wire VCC, GND and jack 2 → D 1, leave jack 1 open. Switch on.

**d) Two outputs on one wire.** Try to connect **S 0** to **S 1**. Then try **+5 V** to **GND**.

## Exercises

1. **A byte.** With the wiring of section 4, set the byte `35h`. Which switches are up? Write what
   you see on the LEDs from left to right - and explain why it looks mirrored.
2. **NOT twice.** Send S0 through **two** inverters of the 74LS04 (jack 2 → jack 3, output on jack 4)
   to D0. What does the circuit do? Why would anyone build it?
3. **Without a gate.** The `S n NOT` jacks are inverters too. Show S0 and NOT S0 on two LEDs without
   using any chip. Then: what does the 74LS04 give you that `S 0 NOT` doesn't?
4. **What failed?** For each case of section 6, write: what did D0 (or D1) show, which colour did
   Debug give, and what would have happened on a real board?
5. **The project file.** In your exported JSON file from section 4: what is in it, what is not?
   Change one wire **in the text editor**, import the file again and check.

## Questions

- Why must the trainer be off while you wire?
- What is the difference between jack number and pin number on socket 1?
- An LED stays dark. Name three possible reasons.
- Why does an open TTL input act like a 1, and why is an open CMOS input worse?
