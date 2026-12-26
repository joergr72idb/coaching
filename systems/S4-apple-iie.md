# S4: The Apple IIe - open slots, few chips, clever software

Where the Atari and the C64 have special chips, the Apple II has clever wiring and software. No
video chip, no sound chip, no sprites - but seven slots for cards, and a manual with the full
circuit diagram and ROM listing. The IIe was built for ten years.

Answers in `notes/S4.md`, solutions in `systems/answers.md`, section S4.

## 1. The machine

- **Apple**, USA. Steve Wozniak designed the Apple II in **1977**; the **IIe** ("enhanced")
  followed in **1983** and was sold until 1993 - the longest-built Apple II.
- **Open**: seven expansion slots inside, documented down to every wire. Cards added 80 columns,
  more memory, printers, disk controllers, a Z80 for CP/M.
- **VisiCalc** (1979), the first spreadsheet program, made the Apple II an office computer. In
  American schools it was everywhere.
- Applesoft BASIC (from Microsoft) is built in. Apple II's floppy controller, the **Disk II**, is
  famous: Wozniak replaced most of the usual chips with software.

## 2. Inside

| Part | Apple IIe |
|---|---|
| CPU | 6502 (the enhanced IIe: 65C02), 1.02 MHz |
| RAM | 64 KB; 128 KB with the extended 80-column card in the auxiliary slot |
| ROM | 16 KB: Applesoft BASIC + the monitor (a small debugger) |
| Video | no video chip: ordinary logic plus two Apple chips (MMU, IOU). Text 40 x 24 (80 with the card), lo-res 40 x 48 in 16 colours, hi-res 280 x 192 in 6 colours, double hi-res with 128 KB |
| Sound | a loudspeaker. Every access to `$C030` moves it once - the program makes the tone |
| I/O | "soft switches": addresses at `$C000`-`$C0FF` |
| Storage | Disk II, 5.25", 140 KB; DOS 3.3 or ProDOS |
| Ports | 7 slots + auxiliary slot, game port (paddles, joystick), cassette, video |

The colours of hi-res are a trick of the American TV standard (NTSC): a pattern of black and white
pixels looks coloured on a colour TV.

## 3. The memory map

```
$0000-$00FF   zero page
$0100-$01FF   the stack
$0400-$07FF   text screen (and lo-res) - lines NOT in order: line 1 starts at $0480, line 8 at $0428
$0800-...     Applesoft program (from 2049 = $0801)
$2000-$3FFF   hi-res page 1
$4000-$5FFF   hi-res page 2
$9600-$BFFF   DOS 3.3 (ProDOS uses the top of this area too)
$C000-$C0FF   soft switches: keyboard $C000, clear keyboard $C010, speaker $C030, text/graphics $C050-$C057
$C100-$C7FF   the ROMs of the cards: slot n at $Cn00
$D000-$F7FF   Applesoft BASIC ROM
$F800-$FFFF   the monitor ROM
```

## 4. What makes it special

**Soft switches.** On the Apple, *touching* an address is enough: a read of `$C050` switches to
graphics, `$C051` back to text. The value read doesn't matter. Fewer chips, more addresses.

**Slots.** Each slot has its own 256 bytes of ROM space (`$Cn00`), and the system looks there for
cards. A disk controller in slot 6 has its boot code at `$C600` - that's what "boot slot 6" means.

**The interleaved screen.** The text lines are not in order in memory, so the hardware can fetch
them with less logic. Programs use a table or the ROM's routines to find a line.

## 5. On the network

**FujiNet** speaks **SmartPort**, Apple's protocol for daisy-chained drives. The IIc and IIGS have it
built in; a **IIe needs a SmartPort-capable controller card**. FujiNet then looks like eight SmartPort
drives plus clock, printer, modem and network. The kit's emulator, FujiNet Go, has the FujiNet firmware
built in and starts in its CONFIG program (unit 15). In this course: the Apple II kit and its demo,
the Apple client of Retro Game Battle and of Quest of the Four.

## 6. Try it

```sh
tools/machine.sh apple2
```

The emulator starts in FujiNet's CONFIG. Use the menu **Machine -> Reset**: the monitor answers with
`*`. Press **Ctrl-B** and RETURN: Applesoft answers with `]`. Type:

```
PRINT FRE(0)
PRINT PEEK(-16384)
POKE -16336,0
PRINT PEEK(103)+PEEK(104)*256
HOME
POKE 1024,193: POKE 1152,194
CALL -151
300: A9 C4 8D 01 04 60
300G
```

`CALL -151` enters the monitor: `300: ...` writes bytes from `$0300`, `300G` runs them. Ctrl-C and
RETURN goes back to BASIC.

## Exercises

1. **Negative addresses.** Applesoft's `PEEK` takes -16384. Add 65536 and write the result in hex.
   Which address is it? Why can a negative number mean an address? (B4: two's complement.)
2. **The keyboard.** `PRINT PEEK(-16384)` shows the last key. What key has the code 13? Bit 7 is
   set while a key waits to be read. Which address clears it (memory map)?
3. **The speaker.** `POKE -16336,0` clicks once. Which address is -16336? The value 0 doesn't matter:
   why? (Section 4.) Write a loop that clicks 100 times. Does it sound like a tone?
4. **The screen.** `POKE 1024,193` puts an `A` top left, `POKE 1152,194` a `B` - on which line?
   Predict: where does `POKE 1064,195` put a `C`?
5. **Your first monitor program.** `A9 C4 8D 01 04 60`: decode it with the 6502 table from B10. What
   does it do, and where do you see it?
6. **2049.** `PEEK(103)+PEEK(104)*256` gives 2049. Which other computer in this course starts BASIC
   programs at the same address?

## Questions

- How can the Apple II make sound and pictures without a sound or video chip?
- What is a soft switch?
- What is a slot, and how does the computer find a card's code?
- What does a IIe need for FujiNet, and why does a IIc not?
