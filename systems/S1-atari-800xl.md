# S1: The Atari 800XL - a computer that hands the work to its chips

The Atari 800XL is the machine of the Blues BBS, the MQTT sensor, the Retro Game Battle client
and the assembly lesson B10. Its idea: the processor should not do everything itself. Special chips draw
the screen, make the sound and read the keyboard, and the CPU only tells them what to do.

Answers in `notes/S1.md`, solutions in `systems/answers.md`, section S1.

## 1. The machine

- **Atari Inc.**, USA, **1983**. The 800XL replaced the Atari 400 and 800 from 1979. Those were
  designed by engineers who had built Atari's VCS game console; one of them, Jay Miner, later
  designed the chips of the Amiga.
- **Atari BASIC is built in**: switch on, and BASIC answers with `READY`. (Holding OPTION while
  switching on turns BASIC off, for games and FujiNet's CONFIG.)
- Everything else hangs on one cable, the **SIO bus**: disk drives, cassette, printer, modem - one
  plugged into the next ("daisy chain"). One of its engineers, Joe Decuir, later worked on USB.
- Successors: 65XE and 130XE (1985) - the same computer in a new case, the 130XE with 128 KB.

## 2. Inside

| Part | Atari 800XL |
|---|---|
| CPU | 6502C ("SALLY"), 1.77 MHz (PAL) / 1.79 MHz (NTSC) |
| RAM | 64 KB |
| ROM | 16 KB operating system + 8 KB Atari BASIC |
| Video | **ANTIC** (fetches the screen, has its own program) + **GTIA** (colours, sprites): 40 x 24 text, up to 320 x 192 pixels, 128 colours (16 hues x 8 brightness levels), 4 sprites ("players") + 4 "missiles" |
| Sound and more | **POKEY**: 4 sound voices; also the keyboard, the serial bus, timers, random numbers |
| Ports chip | PIA 6520: the joystick ports, and switching ROMs on and off |
| Storage | 1050 disk drive (5.25", 88 KB, 127 KB in "enhanced density"), 1010 cassette |
| Ports | 2 joystick, SIO, cartridge slot, parallel bus (PBI) at the back, TV and monitor |

## 3. The memory map

```
$0000-$00FF   zero page: variables of the OS and of BASIC
$0100-$01FF   the 6502 stack
$0200-$05FF   OS variables and buffers
$0600-$06FF   "page 6": free for small machine programs (B10 uses it)
$0700-...     DOS (if loaded), then your BASIC program
   ...        screen memory and the display list, at the top of RAM (below RAMTOP)
$A000-$BFFF   Atari BASIC (ROM, when switched on)
$C000-$CFFF   OS ROM
$D000-$D7FF   the chips: GTIA $D000, POKEY $D200, PIA $D300, ANTIC $D400
$D800-$FFFF   OS ROM (the floating point routines start at $D800)
```

Under the ROMs there is RAM as well - 64 KB in all. A program can switch the ROMs off through the
PIA and use it.

## 4. What makes it special

**The display list.** ANTIC is a small processor of its own. Its program, the *display list*, is a
list of instructions for the screen: "8 empty lines, a text line from address X, 23 more text
lines, jump back to the start". Every line can have its own mode: text, big letters and graphics
on one screen. An instruction can also ask for an interrupt at that line (a **DLI**): the CPU then
changes a colour in the middle of the screen. That's how the rainbow in the kit's demo works
(unit 2).

**Shadow registers.** The colours live in GTIA (`$D016`-`$D01A`). But BASIC programs poke **710**
or **712** - addresses in RAM. Fifty times a second, in the pause between two pictures (the
*vertical blank*), the OS copies these "shadows" into the chips. Poke the chip directly and the OS
overwrites your value at the next frame.

## 5. On the network

**FujiNet** started on the Atari: it plugs into the SIO bus and pretends to be eight disk drives, a
printer, a modem and a network device `N:` at the same time. The emulator talks to FujiNet-PC over
NetSIO. In this course: the Atari kit (units 1, 2), the Blues BBS (unit 6), Atari XL MQTT
(unit 11), the Atari clients of Retro Tron Battle, Retro Game Battle and Quest of the Four.

## 6. Try it

```sh
tools/machine.sh atari
```

The emulator starts in Atari BASIC. Type (F7 is the BREAK key in atari800):

```
PRINT FRE(0)
PRINT PEEK(106)*256
POKE 710,0:POKE 712,52
SETCOLOR 1,0,14
10 PRINT "HELLO ";:GOTO 10
RUN
```

`PEEK(106)` is RAMTOP: the page (256-byte block) where usable RAM ends. A colour byte is
**hue x 16 + brightness**; `SETCOLOR 2,3,4` writes the same into 710 as `POKE 710,52`.

## Exercises

1. **RAMTOP.** `PRINT PEEK(106)*256` gives 40960. Write it in hex. Why does the RAM for BASIC end
   exactly there? (Look at the memory map.)
2. **A colour byte.** `POKE 712,52`: write 52 in binary and split it into two nibbles (B3). Which
   nibble is the hue, which the brightness? Which `SETCOLOR` does the same? What does `POKE 712,0`
   give?
3. **The shadow.** Predict first: what happens with `POKE 53272,0`? (53272 = `$D018`, GTIA's
   background colour register.) Then try it. Explain with section 4.
4. **The chips in hex.** GTIA starts at 53248, POKEY at 53760, ANTIC at 54272 (decimal). Convert to
   hex and check against the memory map.
5. **Time per picture.** At 1.77 MHz and 50 pictures a second: how many CPU cycles are there per
   picture? ANTIC takes cycles away from the CPU to fetch the screen ("DMA"): what would that mean
   for a program that needs all of them?

## Questions

- Why does the Atari have so many chips, where other computers do more in the CPU?
- What is a display list, and what can it do that a fixed screen layout cannot?
- Why poke 710 and not the GTIA register?
- Where does FujiNet plug in, and what does it pretend to be?
