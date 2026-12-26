# B11: The logic analyser

A multimeter shows a voltage that stands still. A computer's signals change millions of times a
second: the CPC's clock ticks every 250 ns (B5), and a whole memory read is over in less than a
microsecond. To see them you need an instrument that records many lines at once, very fast, and
shows them one under the other: a **logic analyser**. This lesson explains how it works, what its
numbers mean, and how to use the trainer's one - first on a slow, safe signal, then (with the
trainer) on the CPC.

Needs B5 (bus, clock), B7 (logic levels) and B9 (the rules at the table). Answers in
`notes/B11.md`, solutions in `answers.md`, section B11.

## 1. Three instruments, three questions

| Instrument | Shows | Good for | Blind to |
|---|---|---|---|
| multimeter | one voltage, averaged | "is there 5 V?", "is the clock running?" (B9: about 2.5 V) | anything that changes faster than about a tenth of a second |
| oscilloscope | the real voltage over time, on 2-4 channels | the *shape* of a signal: slow edges, ringing, a level that is "almost" high | the order of events on 10 lines at once |
| logic analyser | 0 or 1 over time, on 8-24 channels | the *order and timing* of many digital signals: buses, protocols | voltages: a line at 1.9 V shows as a clean 0 or 1 |

The logic analyser trusts the logic levels (B7). That is its strength - it can watch a whole bus
- and its weak point: if a level is bad, it still draws a neat 0 or 1. When something looks
impossible, check the levels with a scope or a multimeter.

## 2. How it works: sampling

The analyser does not watch the lines continuously. At a fixed rate it takes a **sample**: it reads
every input at the same moment and stores one bit per channel. Then it draws the stored samples
as a timing diagram.

- **Sample rate**, in samples per second: 200 MS/s ("mega-samples") = 200 million samples a second.
- **Sample period** = 1 / sample rate: at 200 MS/s, **5 ns** between two samples.

```
signal   ____/‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾\______
samples   |    |    |    |    |    |      one every 5 ns
stored    0    1    1    1    1    0
          ^ the edge happened somewhere in here: the analyser only knows "between two samples"
```

Three rules follow:

1. **Every edge is uncertain by one sample period.** At 5 ns per sample, a measured time of 40 ns
   really means "between 35 and 45 ns".
2. **A pulse shorter than the sample period can vanish** completely: it falls between two
   samples. A 3 ns glitch at 5 ns sampling is seen sometimes, missed sometimes.
3. **Two edges closer together than one sample period can't be ordered.** If they land in the same
   sample, they look simultaneous.

Rule of thumb: sample **at least 4 times** per shortest pulse you want to see, and **10 times or
more** when you want to measure its length.

## 3. Memory: how long you can record

Each sample needs memory. The analyser stores a fixed number of samples, so:

> recording time = number of samples / sample rate

At 200 MS/s, 30,000 samples last 150 µs. At 1 MS/s, the same 30,000 samples last 30 ms. So you
**choose the slowest rate that still shows what you need** - fast for a bus cycle, slow for a
serial line. A too-fast rate fills the memory before anything interesting happens.

## 4. The trigger: when to record

The memory is small, and the interesting moment is short. The **trigger** says when to record:

- **Edge trigger:** start when one channel rises (0 to 1) or falls (1 to 0).
- **Pattern trigger:** start when several channels show a chosen combination at the same time,
  e.g. "`/RD` = 0 and A15 = 1 and A14 = 1" - an upper ROM read on the CPC.
- **Pre-trigger samples:** the analyser records all the time into a ring buffer and keeps some
  samples from *before* the trigger. That shows what led up to the event - often the most
  interesting part.
- **Post-trigger samples:** how much to record after it.
- **Burst / repeated captures:** some analysers re-arm after each capture and record the same
  event several times, to see whether it is always the same.

If the trigger never fires, that is information too: the event you waited for never happened
(or your probe is on the wrong pin).

## 5. Connecting it: ground, levels, wires

1. **Ground first.** The analyser measures each input against its own GND. Connect its GND to the
   circuit's GND **before** any signal probe - without a common ground the readings are nonsense,
   and current can find a way through the inputs.
2. **The input voltage must fit.** A bare analyser chip on 3.3 V takes **3.3 V signals only**.
   A 5 V machine (the CPC, the C64, the Atari) needs a **buffer** in between - a level shifter
   whose inputs take 5 V (B7, B8): either one built into the analyser board, or a 74LVC245A on
   3.3 V of your own. Connecting 5 V straight to 3.3 V inputs damages the chip, sometimes slowly.
   **If the analyser has a voltage switch, set it before you connect anything** (section 6).
3. **Power order:** the analyser on first, the circuit second; the circuit off first, the
   analyser last. An unpowered chip with signals on its inputs can be powered *through* them
   (B7, section 3).
4. **Short wires**, and at high speed one GND wire per bundle of signals. A 20 cm flying lead
   picks up its neighbours' edges (crosstalk) and shows glitches that aren't in the circuit.
5. **Unconnected channels** show random values - or a steady 0 if the inputs have pull-downs,
   like the trainer's board. Ignore them, or switch them off in the software.

## 6. The trainer's analyser: gusmanb LogicAnalyzer V2 board with a Pico 2

A Raspberry Pi Pico 2 (an RP2350 board, a few euros) with free, open-source firmware and a desktop
program, both by Agustín Gimenez Bernad: [github.com/gusmanb/logicanalyzer](https://github.com/gusmanb/logicanalyzer).
The trainer's one is the project's own **V2 board**: the Pico 2 is soldered onto a carrier with
level shifters, a long 2-row input header and a voltage switch.

| | |
|---|---|
| Channels | 24 (several devices can be chained for more) |
| Sample rate | up to 100 MS/s on the original Pico; the Pico 2 firmware (release 6) is advertised with up to 200 MS/s, and 400 MS/s in a short "blast" mode |
| Memory | in the project's wiki for the original Pico: more samples with fewer channels (8 / 16 / 24 channels: up to about 131,000 / 65,000 / 32,000 samples after the trigger); the Pico 2 has more RAM, about three times as much according to the author |
| Triggers | edge (one channel, rising or falling); pattern (up to 16 channels, from channel 1-16); a fast pattern on up to 5 channels; burst mode with the edge trigger |
| Inputs | a bare Pico 2: the RP2350's pins, **3.3 V** only. The V2 board: six TXU0104 level shifters in front of them, inputs **0-5.5 V**, a 3-way switch for the input side (EXT / 3V3 / 5V0) |
| Software | "LogicAnalyzer" for Windows, macOS and Linux; channel names, a measure dialog (samples, duration, frequency), CSV export for PulseView, decoders for serial, I2C and SPI, and since release 6 the sigrok protocol decoders |

**Read the real numbers off your own device.** The table comes from the project's wiki and
README, which the author calls "a bit outdated", and the limits change with the firmware. When
the analyser is connected, open the capture settings and write down what *your* version offers:
maximum sample rate per mode, maximum pre- and post-trigger samples. That's exercise 1.

**The V2 board** (checked against its design files and TI's TXU0104 datasheet):

- **Signals go on the long header only** - rows `24|1` to `13|12`, each with two pins (channel 1
  and channel 24 share row `1`), then rows 3V3, 5V0, VREF and GND. Never on the Pico's own pins:
  those are behind the shifters.
- **The switch sets the voltage of the input side:** L = EXT (from the VREF pin on the header),
  C = 3V3, R = 5V0. **On L with nothing on VREF, every channel reads 0** - whatever you connect.
  The trainer lost an evening to exactly that.
- **For the CPC (and other 5 V TTL/NMOS machines): C, 3V3.** The inputs take up to 5.5 V in every
  position, so 5 V signals are safe. At 3.3 V a level counts as 1 from about 1.9 V and as 0 below
  about 0.9 V (a Schmitt trigger: two thresholds, B7) - right for TTL, whose 1 is only promised
  at 2.4 V. On R (5V0) the 1 threshold moves up to 2.7-3.3 V, and a weak 2.4 V from the Z80 may
  read as 0.
- **Each input has a weak pull-down** (5 MOhm): an open channel reads a steady 0, and the
  analyser hardly loads the circuit.
- **Every channel goes through a shifter chip** with a delay of a few ns (up to about 12 ns).
  Four channels share one chip (1-4, 5-8, ...) and match each other best (about 3 ns). Edges
  whose *order* matters go on the same chip.

**On a bare Pico 2** (no board) it's different: 3.3 V inputs without protection (for the CPC only
on the 3.3 V side of the FujiNet board, or behind a 74LVC245A probe buffer), and **RP2350 erratum E9**: an input that was driven high and is then left floating
can stay at about 2 V and keep reading 1 (the project's README post "Pico 2: born dead").

## 7. A first capture: a serial line

The safest signal to start with is a **3.3 V serial line**: slow, simple, and it says something
you can check.

A serial (UART) byte at 9600 baud, 8 data bits, no parity, 1 stop bit ("8N1"):

- The line rests at **1** (idle).
- **Start bit:** 0, for one bit time.
- **8 data bits, lowest bit first.**
- **Stop bit:** 1.
- One bit time = 1 / 9600 s = **104.17 µs**; one byte = 10 bits = about 1.04 ms.

```
idle  start  b0 b1 b2 b3 b4 b5 b6 b7  stop  idle
‾‾‾‾‾‾\____/‾‾...                     ‾‾‾‾‾‾‾‾‾‾‾      the character "U" = $55 = %01010101
```

`U` is the classic test character: `$55` sent lowest bit first is 1,0,1,0,1,0,1,0 - with the start
and stop bits the line simply alternates, a square wave you can measure (exercise 3).

**The setup** (with the trainer):

1. A **3.3 V** USB-serial adapter (check the jumper or the label: many are 5 V!) or a second Pico
   running a small program that sends on its UART. Only its TX and GND are needed.
2. Analyser GND to the adapter's GND, analyser channel 1 to TX.
3. Analyser first: plug it into the PC, open the LogicAnalyzer program, select the device.
4. Capture settings: channel 1 named `TX`, a sample rate of **1 MS/s** (about 104 samples per bit),
   a few hundred pre-trigger samples, a few thousand after; **edge trigger, channel 1, falling** -
   the start bit.
5. Start the capture, then send a character from the PC. On Linux, for example:

   ```sh
   stty -F /dev/ttyUSB0 9600 raw
   printf 'U' > /dev/ttyUSB0
   ```

6. Measure, then add the serial decoder (9600 baud, 8N1) and let it read the byte for you.

## 8. Reading a bus: the CPC's ROM read (with the trainer)

This is what the analyser was bought for: stage 5 of the trainer's FujiNet CPC
bring-up. Ten channels, straight from the CPC's expansion port to the
board's header, switch on **C (3V3)**. `/RD`, `/ROMEN`, ROMDIS and CLOCK go on channels 1-4 - one
shifter chip, so their edges keep their order:

| Channel | Signal | What it says |
|---|---|---|
| CLOCK | the Z80's 4 MHz | the time grid: 250 ns per tick |
| `/M1` | opcode fetch | the CPU reads an instruction |
| `/RD` | read | the CPU wants a byte |
| `/ROMEN` | the Gate Array's ROM select | "a ROM should answer now" |
| ROMDIS | from the board | "the CPC's own ROM: keep quiet" |
| `/DRIVE` | from the board | the board puts its byte on the data bus |
| D0 | data bit 0 | the byte itself (one bit of it) |
| ROMSEL | the board's GPIO | "our ROM is selected" |
| A15, A14 | address | upper ROM (both 1) or not |

The question the capture answers: **does ROMDIS go up before `/ROMEN` goes down?** If yes, the
CPC's own ROM never drives the bus while the board does. The model says ROMDIS comes about 2 ns
after `/RD` - closer than one sample at 200 MS/s (section 2, rule 3). That's why the blast mode
(400 MS/s, 2.5 ns) matters here.

You don't need to understand every line of the bring-up plan. You need to be able to read the
picture: find a ROM read, follow `/RD` down, see which line moves next.

## Exercises

**1. Know your instrument** (with the analyser connected, nothing else)

a) Open the capture settings. Write down the maximum sample rate, and the maximum pre- and
   post-trigger samples with 8, 16 and 24 channels. Do they match the table in section 6?
b) With 24 channels and the largest post-trigger number you found: how long can it record at
   the fastest rate? At 1 MS/s?

**2. Paper first: sample rates**

a) What is the sample period at 24 MS/s, 100 MS/s, 200 MS/s and 400 MS/s?
b) The CPC's clock has a period of 250 ns. How many samples per clock period at each of the
   four rates?
c) The FujiNet board's ROM read has 40 ns of margin in the worst case. Which of the four rates
   can show a 40 ns gap at all? Which can measure it to within 10 %?
d) Two edges really happen 3 ns apart. At which rates can the analyser tell their order -
   always, sometimes, never?

**3. The serial line** (section 7, with the trainer)

a) **Predict** before capturing: how long is one bit of `U` at 9600 baud? How long from the start
   bit's falling edge to the stop bit's rising edge? What frequency does the square wave have?
b) Capture, and measure all three with the measure dialog. How close are you?
c) Now send `A` (`$41`). **Draw** the line on paper first (idle, start, 8 bits lowest first,
   stop), then capture and compare.
d) Switch the decoder on. Does it say `U` and `A`? Change its baud rate to 4800: what does it
   decode now, and why?

**4. Choosing the settings**

a) Capture `U` again at 100 MS/s. What happens to the recording time? Do you still see the
   whole byte?
b) Now at 50 kS/s (if the software allows it). How many samples per bit? Is the decoder still
   happy? Where is the limit (section 2, rule of thumb)?
c) Without a trigger (or with the trigger on the wrong channel), what do you get?

**5. Pre-trigger**

Set the pre-trigger samples to 0, capture `U`. Then to 2,000. What do you see in the second
capture that the first one lacks? When would that part be the most important one?

**6. Thinking questions**

a) The analyser shows a clean 1 on a line where the multimeter reads 2.1 V. Is the line fine?
   (B7: which levels does a 5 V NMOS chip guarantee, which does a 3.3 V input need?)
b) Why must the analyser's ground be connected before any of its inputs?
c) A capture shows a 4 ns pulse on `/RD` that the Z80 can't produce. Name two things that could
   cause it (section 2 and section 5).
d) Why do `/RD`, `/ROMEN`, ROMDIS and CLOCK go on channels 1-4 and not spread over the header?
   (Section 6.)
e) The wire goes from channel 1 to the 3V3 row, and every channel still reads 0. What do you
   check first, second and third?
