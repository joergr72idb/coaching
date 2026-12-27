# S5: The Sinclair QL - 32 bits and multitasking in 1984

The QL was ahead of its time and late at the same time. A 68000-family processor, a
multitasking operating system and a built-in network - in a home computer of January 1984, the
same month as the Apple Macintosh. It sold badly, but it has fans today, and this course builds a
FujiNet for it.

Answers in `notes/S5.md`, solutions in `systems/answers.md`, section S5.

## 1. The machine

- **Sinclair Research**, UK (Clive Sinclair, who also made the ZX81 and ZX Spectrum). "QL" stands
  for *Quantum Leap*. Announced in **January 1984**, delivered months late; the first machines
  carried part of the ROM in an external plug.
- Meant for small offices: four office programs from Psion came with it (word processor,
  spreadsheet, database, charts).
- **Linus Torvalds** had a QL as a teenager in Finland and programmed it deeply - years before he
  started Linux.
- In 1986 Amstrad (S3) bought Sinclair's computer business and stopped the QL.

## 2. Inside

| Part | Sinclair QL |
|---|---|
| CPU | Motorola **68008**, 7.5 MHz: 32-bit registers inside (8 data, 8 address), an 8-bit data bus outside, 20 address lines (1 MB) |
| RAM | 128 KB, of which 32 KB are the screen; expandable |
| ROM | 48 KB: the operating system **QDOS** and **SuperBASIC** |
| Video | ZX8301 (Sinclair's chip, also refreshes the RAM): mode 4: 512 x 256 in 4 colours, mode 8: 256 x 256 in 8 colours |
| Other chips | ZX8302: microdrives, network, serial output, clock. Intel 8049 ("IPC"): keyboard, sound, serial input |
| Storage | 2 built-in **Microdrives**: a loop of tape in a small cartridge, about 100 KB |
| Ports | 2 serial (`ser1`, `ser2`), **2 network ports (QLAN)**, 2 joystick, ROM cartridge port, expansion slot, monitor/TV |

The QL had networking built in, in 1984: several QLs on one cable - but only QL to QL.

## 3. The memory map

The 68008 counts to 1 MB, so the addresses have 5 hex digits:

```
$00000-$0BFFF   ROM, 48 KB: QDOS and SuperBASIC
$0C000-$0FFFF   ROM cartridge port, 16 KB - the FujiNet board's ROM sits here
$18000-$1BFFF   I/O: the ZX8302, the ZX8301, the link to the IPC
$20000-$27FFF   the screen, 32 KB
$28000-...      system variables, then tables, the common heap, SuperBASIC, programs
   ...$3FFFF    the end of the 128 KB
$40000-$BFFFF   room for expansion RAM
$C0000-$FFFFF   ROMs and I/O of expansion cards
```

An unexpanded QL ignores address lines A18 and A19: above `$40000` the first 256 KB repeat.

## 4. What makes it special

**Multitasking.** QDOS runs several programs ("jobs") at once and switches between them many times
a second - in 1984, on a home computer. Windows on the screen are *channels*: `#0` is the command
line, `#1` and `#2` the output windows.

**Devices with names.** Everything is a channel with a device name: `scr_`, `con_` (screen and
keyboard), `ser1_`, `mdv1_` (microdrive), `win1_` (hard disk in the emulator) - and in this course's
FujiNet ROM `n1_` to `n8_`: `OPEN #3,"n1_tcp://host:port/"`.

**SuperBASIC** is structured: procedures with parameters and names, `REPeat`/`END REPeat` loops,
`IF` blocks over several lines. Capital letters in a keyword (`DEFine PROCedure`) show the short
form you may type.

## 5. On the network

There was no FujiNet for the QL - so the trainer is building one ([fujinet-ql](https://github.com/joergr72idb/fujinet-ql), not an official FujiNet project; the trainer can
show it). A board in the ROM cartridge port carries the driver in its ROM; at boot QDOS links
the `n1_`-`n8_` device and the BASIC keywords `FN_INFO`, `FN_GET` and `FN_LINK`. The cartridge port
can only be read, so bytes to FujiNet travel in the *address* of a read. It works in the emulator;
the real board comes next. Quest of the Four has a QL client (house SINCLAIR).

## 6. Try it

```sh
tools/machine.sh ql
```

The QL starts in SuperBASIC with 128 KB, as sold in 1984. You type in the bottom window (`#0`), the
results appear in the right one (`#1`). Type:

```
paper 0: ink 4: border 4,2: cls
print ver$
print peek_l(163872)
print peek_l(163872)-131072
100 DEFine PROCedure square(n)
110   PRINT n;" squared is ";n*n
120 END DEFine
square 12
for i=1 to 5: print i
mode 8
```

`peek_l` reads a long word: 4 bytes at once, a 32-bit number.

## Exercises

1. **128 KB.** 163872 is `$28020`, a system variable: the top of RAM. Write 262144 and 131072 in hex.
   Where does the RAM begin and end? Why is the result of the last line exactly 128 KB?
2. **Five hex digits.** Why do QL addresses have 5 hex digits and the C64's 4? How many address
   lines does each processor have?
3. **The screen.** 512 x 256 pixels in 4 colours: how many bytes? And 256 x 256 in 8 colours (mode 8
   uses 4 bits per pixel, one of them for flashing)? Compare with the memory map.
4. **The mirror.** On a QL without expansion, which address does a read of `$4C000` really reach?
   And `$CC000`? (Address lines A18 and A19 are ignored.) Why does that matter for a ROM in the
   cartridge port?
5. **A procedure.** Write a procedure `table n` that prints `n x 1` to `n x 10`.

## Questions

- What does "32-bit inside, 8-bit outside" mean for the 68008?
- What is multitasking, and why was it unusual in 1984?
- What is a channel in QDOS? Name four devices.
- How can a board on a port that can only be *read* send bytes to FujiNet?
