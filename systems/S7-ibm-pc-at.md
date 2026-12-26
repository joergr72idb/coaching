# S7: The IBM PC/AT - the machine that became the standard

Every PC on the desk today is a descendant of this one. The IBM PC of 1981 and its big brother,
the AT of 1984, were built from parts anyone could buy, and IBM printed the whole design in a
book. Other firms copied it, and within a few years "PC" meant a machine that runs the same
software, whoever made it. It was never the most exciting machine of its time. It won because
it was open.

Answers in `notes/S7.md`, solutions in `systems/answers.md`, section S7.

## 1. The machine

- **IBM**, USA. The **IBM PC** (model 5150) came out in **August 1981**: an Intel 8088 at 4.77 MHz,
  built in a year by a small team in Boca Raton from parts on the market, with **PC DOS** bought
  from Microsoft (Microsoft sold it to others as **MS-DOS**).
- IBM published the *Technical Reference*: circuit diagrams and the full listing of the BIOS.
  Compaq (1983) and many others built **clones** with their own BIOS, and these clones took over the
  market.
- The **PC/AT** (model 5170, "Advanced Technology") followed in **August 1984** with the **80286**,
  a 16-bit bus for expansion cards (later called **ISA**), a 1.2 MB floppy drive and, in the
  bigger models, a 20 MB hard disk. Expensive: a machine for offices, not for the living room.
- The emulator in this course is an AT with the 8 MHz 286 and IBM's BIOS of 15 November 1985.

## 2. Inside

| Part | IBM PC/AT (5170) |
|---|---|
| CPU | Intel **80286**, 6 or 8 MHz: 16-bit registers, a **16-bit data bus**, 24 address lines (16 MB, but only in *protected mode*) |
| RAM | 256 or 512 KB on the board, cards for more (the emulated one: 512 KB) |
| ROM | 64 KB: the **BIOS** (start-up test, the routines for keyboard, screen, disks, serial port) and, in IBM's own machines, a BASIC |
| Video | a **card** in a slot: MDA (text, green), **CGA** (colour, 640 x 200 in 2 colours, 320 x 200 in 4), later EGA |
| Sound | one speaker (the timer chip makes the tone) |
| Other chips | 8259 interrupt controllers, 8254 timer, 8237 DMA, a real-time clock with battery-backed CMOS memory |
| Storage | 5.25" floppy, 1.2 MB; hard disk |
| Ports | **serial (COM1)** and parallel (LPT1) on a card, keyboard; 8 expansion slots |

Almost everything is a card: the screen, the serial port, the disk controller. That's what made the
PC so easy to extend - and to copy.

## 3. The memory map: segments and the 640 KB

In *real mode* - the mode DOS runs in, the same as the 8088 of 1981 - the 286 has **20 address lines:
1 MB**. Its registers are 16 bits, so it builds each address from two: a **segment** and an
**offset**, written `B800:0000`:

```
linear address = segment x 16 + offset          B800:0000  ->  B8000
```

```
00000-003FF    interrupt vectors: 256 x 4 bytes (segment:offset of each handler)
00400-004FF    the BIOS's variables
00500-9FFFF    DOS, drivers, programs: the famous 640 KB (here 512 KB: up to 7FFFF)
A0000-BFFFF    video memory on the card: B0000 MDA text, B8000 CGA
C0000-EFFFF    ROMs of expansion cards
F0000-FFFFF    the BIOS ROM; after a reset the CPU starts at F000:FFF0, near the top
```

The 640 KB limit isn't in the processor: it's where IBM put the video memory.

**I/O ports.** Like the Z80 (S3), the x86 has a second address space for I/O with `IN` and `OUT`:
the serial port COM1 is at **3F8h**, the timer at 40h, the keyboard at 60h.

## 4. What makes it special

**The BIOS and DOS.** Programs don't touch the hardware directly (well, they shouldn't): they
call **interrupts**. `INT 10h` is the BIOS's screen, `INT 13h` its disks, `INT 21h` is DOS. Each
interrupt number points to a handler through the table at address 0. A driver can add its own:
the FujiNet driver installs **INT F5**.

**Drivers in CONFIG.SYS.** At start DOS reads `CONFIG.SYS` and loads the drivers listed there:
`DEVICE=A:\FUJINET.SYS FUJI_PORT=1`. Then `AUTOEXEC.BAT` runs. The Atari has its SIO routines in
ROM; the PC has nothing for a FujiNet until the driver is loaded.

**The text screen** at `B800:0000`: 80 x 25 characters, **two bytes each**: the character, then its
colour (attribute). A program can write a letter on the screen with one store into memory.

## 5. On the network

A **FujiNet with the RS-232 firmware** goes on the serial port. The DOS driver `FUJINET.SYS`
(fujinet-rs232) talks to it at 115200 baud and offers the network calls on INT F5; it also mounts
the FujiNet's disks as drives C: to J: and sets the clock from the FujiNet. The PC kit
(`development-kit-pc-and-fujinet`, public) builds it all: the Open Watcom C compiler,
fujinet-lib for DOS, FujiNet-PC and the 86Box emulator, whose COM1 talks to FujiNet-PC
(port 1987). Quest of the Four has a DOS client built with it.

An original AT has a **16450** UART without a buffer: at 115200 baud bytes can get lost. The
emulator reports a 16550A with a 16-byte FIFO.

## 6. Try it

```sh
tools/machine.sh pc
```

The AT boots FreeDOS from the floppy in A: - like the real one it takes about a minute: memory
test, the BIOS, then the FujiNet driver's messages. Read them: port, speed, firmware, INT F5. At
`B:\>` (the program disk), type:

```
ver
mem
dir a:
type a:\fdconfig.sys
hello
```

`hello` is one of the kit's sample programs, written in C.

## Exercises

1. **Segment and offset.** Work out the linear address of `B800:0000`, `0040:0013` and `B800:00A0`.
   Find a second way to write `B8000` as segment:offset. How many are there?
2. **1 MB.** Why do 20 address lines give 1 MB? Write 640 KB in hex. Why do the AT's 24 lines not
   help DOS?
3. **The screen.** 80 x 25 characters at 2 bytes each: how many bytes? At which address
   (segment:offset) is the first character of the second line? And the colour byte of the very
   first character?
4. **Where is my memory?** `mem` says how much conventional memory? Compare with the memory map.
   Why not 640 KB?
5. **INT F5.** The interrupt table has 4 bytes per entry. At which address is the entry for
   INT F5h? And for INT 21h?

## Questions

- Why did the IBM PC become the standard, and not a better machine?
- What is the difference between the BIOS and DOS?
- What does `FUJINET.SYS` do, and why does the PC need it when the Atari doesn't?
- Real mode, protected mode: what does the 286 gain in protected mode, and why does DOS not use it?
