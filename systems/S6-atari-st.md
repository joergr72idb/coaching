# S6: The Atari ST - a desktop with a mouse for everyone

In 1985 a computer with a mouse, windows and a 68000 processor cost a fortune - the Apple
Macintosh. The Atari 520ST brought the same idea for a third of the price. It became the computer
of music studios, and in Germany one of the most popular machines of its time. It is the newest
machine in this course, and the only one without BASIC in ROM.

Answers in `notes/S6.md`, solutions in `systems/answers.md`, section S6.

## 1. The machine

- **Atari Corp.**, USA, **1985**. In 1984 Jack Tramiel - who had founded Commodore and left it
  that January - bought Atari's home computer business. His team built the 520ST in about half a
  year; the press called it the "Jackintosh".
- **ST** stands for *Sixteen/Thirty-two*: a 16-bit data bus and 32-bit registers inside.
- The desktop is **GEM** from Digital Research: icons, windows, a mouse. Underneath runs **TOS**, the
  operating system (GEMDOS for files, BIOS and XBIOS for the hardware).
- **MIDI ports are built in.** Synthesizers plug straight in, which made the ST the standard computer
  in music studios: Cubase (Steinberg, Hamburg) and Notator (C-Lab) were written for it.
- Successors: 1040ST (1986, 1 MB, built-in floppy drive and power supply), STE (1989, better sound and
  graphics), Mega ST, TT, Falcon (1992).

## 2. Inside

| Part | Atari ST (1040ST) |
|---|---|
| CPU | Motorola **68000**, 8 MHz: 32-bit registers (8 data, 8 address), a **16-bit** data bus, 24 address lines (16 MB) |
| RAM | 512 KB (520ST) or 1 MB (1040ST) - the course's emulator is a 1 MB ST |
| ROM | 192 KB: TOS with GEM. In the course: **EmuTOS**, a free replacement |
| Video | the **Shifter** (with the chips GLUE and MMU): low resolution 320 x 200 in 16 colours, medium 640 x 200 in 4, high 640 x 400 in black and white; a palette of 512 colours. No sprites |
| Sound | **YM2149** from Yamaha: 3 voices and noise - the same family as the CPC's AY chip (S3) |
| I/O | **MFP 68901** (timers, interrupts, the serial port), two **ACIA 6850** (keyboard, MIDI), a DMA chip for floppy and hard disk |
| Keyboard | its own processor, the **IKBD** (a Hitachi 6301): reads keys, mouse and joysticks and sends them to the ST as bytes |
| Storage | 3.5" floppy disks, 360 KB (single-sided) or 720 KB; hard disks on the DMA port |
| Ports | MIDI in/out, serial (RS-232), parallel (printer), DMA (hard disk), floppy, cartridge, monitor, 2 joystick/mouse |

## 3. The memory map

24 address lines: the addresses have 6 hex digits. A 1 MB ST:

```
$000000-$0003FF   exception vectors: where the 68000 jumps on reset, errors and interrupts
$000400-$0007FF   system variables, e.g. $42E phystop (end of RAM), $44E the screen's address,
                  $4BA a counter that runs at 200 Hz, $4F2 where the operating system starts
$000800-...       TOS's work area, then programs
$0F8000-$0FFFFF   the screen: 32 KB at the top of RAM
$FA0000-$FBFFFF   cartridge port, 128 KB
$FC0000-$FEFFFF   TOS ROM, 192 KB
$FF8000-$FFFFFF   the chips: video $FF8200 (colours $FF8240-$FF825E), floppy/DMA $FF8600,
                  sound $FF8800, MFP $FFFA00, keyboard ACIA $FFFC00, MIDI ACIA $FFFC04
```

The 68000 has two modes. In **supervisor mode** (the operating system) everything is allowed; in **user
mode** (normal programs) the first 2 KB and the chips are protected. That's why the kit's `hello.c`
reads `$4F2` through the XBIOS call `Supexec`: it runs a function in supervisor mode.

## 4. What makes it special

**Bombs.** When the 68000 hits an error it cannot go on from, TOS draws a row of little bombs - the
number of bombs is the number of the exception: 2 = bus error (a protected or missing address),
3 = address error, 4 = illegal instruction. An address error happens when a program reads a *word*
(2 bytes) at an *odd* address: the 68000 can't do that. The 6502 and Z80 never complain - they
read any byte anywhere.

**Big-endian.** The 68000 stores the *high* byte first: `$12345678` lies in memory as `12 34 56 78`.
The 6502 and Z80 do it the other way round (B3). That's why the ST client of Quest of the Four, like
the QL's, has to turn the protocol's little-endian numbers around.

**Bitplanes.** In low resolution 16 pixels share four words (8 bytes). Each word holds one bit of
each of the 16 pixels; the four bits of a pixel together are its colour number, 0 to 15. The colour
number points into the palette: 16 registers at `$FF8240`, each a word `$0RGB` with 3 bits per
colour (0-7) - 8 x 8 x 8 = 512 colours.

## 5. On the network

There is no FujiNet for the ST yet. In this course the ST goes online two ways:

- **Quest of the Four** has an ST client (`clients/atarist`). It sends its network calls as small
  frames over the serial port (19200 baud) to a bridge on the PC, `tools/st_bridge.py`, which makes
  the TCP connection. In the emulator the serial port is a pseudo terminal; on a real ST it's a
  null-modem cable.
- The kit's second goal is **STinG**, the TCP/IP stack for TOS: the ST speaks IP itself, over SLIP
  or PPP on the serial port to a PC that routes (`docs/sting.md` in the kit).

The FujiNet firmware also has a build for the RS-232 port, so a FujiNet on the ST's serial port is
possible - built on the same idea as the QL's FujiBus over a serial line (S5).

## 6. Try it

```sh
tools/machine.sh st
```

Hatari starts a 1 MB ST with EmuTOS: the GEM desktop with a menu bar and the drives. Double-click on
drive C to open it (that's the folder `stdisk/` of the kit). There is no BASIC to type into - so you
look inside with the emulator's **debugger**, the ST's monitor:

- press **AltGr+Pause** in the Hatari window: the ST stops, and the debugger answers in the
  **terminal** where you started `machine.sh`
- `m $42e` shows memory from `$42E` (the first bytes of the line are the ones at that address)
- `w $ff8240 $00 $07` writes the bytes `00 07` from `$FF8240`
- `r` shows the 68000's registers, `d` disassembles, `h` lists all commands
- `c` lets the ST run again

Hatari reads numbers with `$` as hex. Without `$` they are decimal.

## Exercises

1. **The end of RAM.** `m $42e`: the first four bytes are the system variable phystop. Write them as
   one 32-bit number. How much RAM is that? In which byte order are they stored - and how would a
   6502 store the same number (B3)?
2. **Where is the screen?** `m $44e`: four bytes again, the screen's address. How far below the end
   of RAM is it, in bytes? The screen needs 320 x 200 pixels x 4 bits. Does it fit?
3. **A clock at 200 Hz.** `m $4ba` (the counter `_hz_200`, 4 bytes), then `c`, wait about 10
   seconds, AltGr+Pause, `m $4ba` again. Subtract: how many seconds were you away? Compare with the
   clocks of the Atari 800XL (50 Hz, S1) and the CPC (`TIME`, 300 Hz, S3).
4. **A colour by hand.** Predict first: what happens with `w $ff8240 $00 $07`, then `c`? Which parts
   of the screen change? Then try it, and put it back with `w $ff8240 $07 $77`. Is there a shadow
   register that undoes your change, as on the Atari 800XL (S1)?
5. **Six hex digits.** Why do the ST's addresses have 6 hex digits, the QL's 5 and the C64's 4? How
   many address lines does each processor have, and how much memory can it reach?
6. **Bombs (paper).** A program writes a word to address `$000001`. How many bombs, and why? And if
   it writes a word to `$000400` from user mode? Why does a 6502 never show such an error?
7. **Bitplanes (paper).** Low resolution: 320 x 200 pixels, 4 bits per pixel. How many bytes is the
   screen? How many bytes is one line? The first pixel of the screen has colour 5 (`0101`): in which
   of the first four words is its bit set?

## Questions

- What does "ST" stand for, and what is 16-bit and what is 32-bit about the 68000?
- Why did musicians buy the ST?
- What is the IKBD, and which other machine in this course has a computer inside a part (S2)?
- The ST and the QL both use the 68000 family. Name two differences between them.
- How does the ST client of Quest of the Four get onto the network without a FujiNet?
