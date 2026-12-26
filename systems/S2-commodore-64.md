# S2: The Commodore 64 - sprites, the SID, and everything by POKE

The best-selling home computer model of all time. Its BASIC knows no command for colours, graphics
or sound: everything goes through `POKE` into the chips - which makes the C64 a very good
teacher of the memory map.

Answers in `notes/S2.md`, solutions in `systems/answers.md`, section S2.

## 1. The machine

- **Commodore Business Machines**, USA, **1982**. Estimates of the number sold range from 12.5 to
  17 million - more than any other single computer model.
- Commodore owned the chip maker **MOS Technology**, where the 6502 had been designed in 1975. So
  Commodore built its own CPU, video and sound chips, and could sell the C64 cheaply.
- BASIC V2 is built in - an old Microsoft BASIC with only the basics. The C64C (1986) is the same
  computer in a flatter case.

## 2. Inside

| Part | Commodore 64 |
|---|---|
| CPU | 6510 (a 6502 with a small I/O port at addresses 0 and 1), 0.985 MHz (PAL) / 1.023 MHz (NTSC) |
| RAM | 64 KB, plus 1 KB of colour RAM (4 bits per character) |
| ROM | 20 KB: BASIC V2 (8 KB), KERNAL (8 KB, the operating system), character set (4 KB) |
| Video | **VIC-II**: 40 x 25 text, 320 x 200 pixels, 16 colours, **8 sprites**, raster interrupts |
| Sound | **SID** 6581: 3 voices, 4 waveforms, an analog filter - a real synthesizer |
| I/O | 2 x **CIA** 6526: keyboard, joysticks, timers, the serial bus, the user port |
| Storage | 1541 disk drive (5.25", 170 KB per side) on the serial **IEC** bus; Datasette (tape) |
| Ports | 2 joystick, expansion port (cartridges), user port, serial bus, cassette, video |

The 1541 has its own 6502, RAM and ROM: the disk drive is a small computer itself.

## 3. The memory map

```
$0000-$0001   the 6510's port: which ROMs are visible
$0002-$00FF   zero page
$0100-$01FF   the stack
$0400-$07E7   the text screen: 1000 bytes, one per character (40 x 25)
$0801-$9FFF   BASIC program and variables ("38911 BASIC BYTES FREE")
$A000-$BFFF   BASIC ROM (RAM underneath)
$C000-$CFFF   4 KB free RAM - a favourite place for machine programs
$D000-$DFFF   the chips: VIC-II $D000, SID $D400, colour RAM $D800, CIA 1 $DC00, CIA 2 $DD00
$E000-$FFFF   KERNAL ROM (RAM underneath)
```

## 4. What makes it special

**Sprites.** The VIC-II draws 8 small pictures (24 x 21 pixels) over the screen, anywhere, without
the CPU drawing a single pixel: it only writes the X and Y position into the VIC-II. Games move a
player by changing two bytes. And the VIC-II reports when two sprites touch (collision).

**Raster interrupts.** The VIC-II can call the CPU at a chosen screen line. Change the border colour
there, and the border has two colours - that's the start of raster bars (unit 13).

**Colour RAM.** The screen at `$0400` says *which* character; the colour RAM at `$D800` says *in
which colour*. Two memories for one character - poke a character and forget its colour, and it may
stay invisible.

## 5. On the network

FujiNet and **Meatloaf** connect to the serial IEC bus and pretend to be disk drives with special
device numbers. In the kit, the VICE emulator (a FujiNet fork) speaks IEC over TCP to FujiNet-PC
(unit 13). In this course: the C64 kit, the C64 clients of Retro Tron Battle, Retro Game Battle
and Quest of the Four.

## 6. Try it

```sh
tools/machine.sh c64
```

The emulator starts with `READY.` Type in lower case - the C64 shows it as capitals:

```
print fre(0)
poke 53280,0:poke 53281,6
print peek(53280) and 15
poke 1024,1:poke 55296,1
```

53280 (`$D020`) is the border colour, 53281 the background. 1024 is the first byte of the screen,
55296 (`$D800`) the first byte of colour RAM.

## Exercises

1. **A negative memory.** `print fre(0)` gives a negative number. Add 65536. Which number from the
   start screen do you get (almost)? Why was it negative? (B4: a 16-bit number read as signed.)
2. **Upper bits.** `poke 53280,0` and then `print peek(53280)` gives 240, not 0. Write 240 in
   binary. The VIC-II only has 4 bits per colour register: what do the other 4 bits read as? Why
   does `and 15` fix it?
3. **A character in two places.** `poke 1024,1:poke 55296,1` puts a white `A` at the top left.
   Where is the third character of the second line? (40 characters per line.) Write both
   addresses (screen and colour RAM) in hex.
4. **Find the chips.** Convert 53248, 54272, 56320 to hex: which chips are they?
5. **The disk drive is a computer.** The 1541 has its own 6502. Name one advantage and one
   disadvantage of putting a computer into the drive.

## Questions

- Why could Commodore sell the C64 so cheaply?
- What does a sprite save the CPU?
- What is colour RAM, and why does the C64 need it next to the screen memory?
- How does a FujiNet or Meatloaf look to the C64?
