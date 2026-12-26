# S9: The Amiga - custom chips, a copper and a real multitasking system

In 1985 the Amiga could do things that other home computers couldn't: 4096 colours, four voices of sampled
sound, and several programs running at once, each in its own window. It got there with three custom chips and
an operating system that was years ahead of its time. In this lesson you look inside the running
system: its tasks, its libraries and the one fixed address everything starts from.

Answers in `notes/S9.md`, solutions in `systems/answers.md`, section S9.

## 1. The machine

- **Amiga Corporation**, a small firm in California, designed it. Its chip designer was **Jay Miner**,
  who had designed the chips of the Atari 400/800 before (S1). **Commodore** (S2) bought the firm in 1984.
- The **Amiga 1000** came out in **July 1985**. The **Amiga 500** (1987) put it into a keyboard case
  with a 3.5" drive for home users, and it became the model everyone knew. Later came the A2000
  (with slots), the A600 and the **A1200** (1992, the AGA chips).
- Several million Amigas were sold. Germany and the UK were among its biggest markets. Games, demos
  and video work (Video Toaster, the TV series *Babylon 5*) made it famous.
- Commodore went bankrupt in **April 1994**. The Amiga lived on with its fans, and AmigaOS is still
  developed today.

## 2. Inside

| Part | Amiga 500 |
|---|---|
| CPU | Motorola **68000**, 7.09 MHz (PAL): the same CPU as the Atari ST (S6) |
| RAM | 512 KB **chip RAM**; with the trapdoor card another 512 KB at `$C00000` |
| ROM | **Kickstart**, 256 KB (1.2/1.3) or 512 KB (2.0 and later): the core of the operating system |
| **Agnus** | the DMA controller: it fetches the picture, the sound and the disk data from chip RAM on its own. It contains the **copper** and the **blitter** |
| **Denise** | turns bitplanes into pixels, 8 hardware sprites |
| **Paula** | 4 sound channels (8-bit samples via DMA), the floppy, the **serial port**, the interrupts |
| 2 x 8520 CIA | timers, keyboard, the parallel port, the mouse buttons |
| Video | 320 x 256 (PAL) with up to 32 of **4096** colours; 640 x 256 with 16; HAM shows all 4096 at once |
| Storage | 3.5" floppy, 880 KB |

The three chips (OCS, the *Original Chip Set*) do their work by **DMA**: they read memory without the
CPU. They can only reach **chip RAM**. The screen, the sounds and the disk buffers must be there.
Other RAM (*fast RAM*, or *slow RAM* like the trapdoor's) is for programs and data only.

The **copper** is a tiny coprocessor with three instructions: WAIT for a screen position, MOVE a value
into a chip register, SKIP. Its program, the *copper list*, can change colours in the middle of the
screen, in every line. Jay Miner had done the same idea before on the Atari: the display list and
its interrupts (S1). The **blitter** copies and combines rectangles of memory and draws lines, faster
than the 68000.

## 3. The memory map (Amiga 500)

```
$000000-$07FFFF   chip RAM, 512 KB (address 4: the pointer to exec.library)
$A80000-$B7FFFF   (only in this emulator: 1 MB extra RAM that FS-UAE adds for AROS)
$BFD000           CIA-B (on the even bytes)
$BFE001           CIA-A (on the odd bytes): bit 6 = left mouse button, 0 = pressed
$C00000-$C7FFFF   "slow" RAM, the trapdoor card's 512 KB
$DFF000-$DFF1FF   the custom chips' registers: $DFF180 = COLOR00, the background colour
$F80000-$FFFFFF   ROM: Kickstart (or AROS)
```

Like the ST, the 68000 stores the high byte first (big-endian). And like on the ST, writing a word
or a long to an odd address is an error.

## 4. What makes it special

**Pre-emptive multitasking.** **Exec**, the core of the system, switches between tasks many times a second
by itself (the timer interrupt). A program doesn't have to give up the CPU, which was rare on home
computers in 1985. Each task has a **priority**. A task that waits for something (a key, a disk
block, a message) uses no CPU time at all. A **process** is a task that can also use AmigaDOS (files,
a shell).

**Only one fixed address.** Apart from the hardware, the system has exactly one fixed place:
**address 4** holds a pointer to `exec.library`. Everything else is found from there.
A program opens other libraries by name: `OpenLibrary("dos.library", 0)` returns where it is in memory
this time. A library's functions sit in a jump table *below* its base address, 6 bytes each.
`OpenLibrary` itself is at exec's base minus 552. So the operating system can live anywhere, and a
new ROM breaks no program that keeps to the rules.

**Kickstart and Workbench.** The ROM holds the core: Exec, graphics, Intuition (windows), parts of
AmigaDOS. The desktop, **Workbench**, and the shell commands (`dir`, `list`, `avail`) used to come from the
Workbench disk. AmigaBASIC (by Microsoft) was on the Workbench disk too. There is no BASIC in ROM.

**Guru Meditation.** When a program crashed the whole system, a red flashing box said
"Guru Meditation" and an error number. Without memory protection, one bad program could take down
everyone else's.

**AROS.** Commodore's Kickstart is still sold and copyrighted. **AROS** is a free, open
reimplementation of AmigaOS 3.1, written from the documented interfaces. Its 68000 ROM replacement
boots in the emulator, without a Commodore ROM. The kit uses it. AROS's ROM has fewer parts than a
Kickstart. For example, it has no `serial.device`, so the kit's FujiNet code drives Paula's serial
registers itself.

## 5. On the network

The Amiga has a serial port (Paula, a 25-pin plug). The Amiga kit
(`development-kit-amiga-and-fujinet`, public) uses it for FujiNet: FujiBus packets go over the serial
line to FujiNet-PC, built as an RS-232 FujiNet. In the emulator the "cable" is a pipe on the PC
(`tools/ptybridge.py`). A real Amiga would take a real serial cable to a real FujiNet: the same
packets, a different wire. The kit compiles C with vbcc (on Linux) or GCC 6.5 from amiga-gcc (on
macOS), with the NDK, Commodore's developer headers.

## 6. Try it

```sh
tools/machine.sh amiga
```

An Amiga 500 with AROS starts in a window. First the kit's `hello` runs: it prints the exec version
and fetches a line over FujiNet. Then a shell waits: `1>`. The keyboard is a US one: on a German keyboard,
Y and Z are swapped. Type:

| Type | What happens |
|---|---|
| `echo hello` | the shell's own command |
| `resident` | the commands the shell has built in |
| `dir` | `object not found`: AROS's ROM has no `C:` folder with `dir`. That came from the Workbench disk |
| `newshell` | a second shell opens: process 2, in its own window, running at the same time |

The machine also has a debugger port: `machine.sh` starts it with the kit's MCP server switched
on (unit 16). In a second terminal, from this folder:

```sh
A=../development-kit-amiga-and-fujinet/tools/amiga_mcp.py
tools/mcp_talk.py $A read_memory '{"addr": "$4", "length": 4}'
tools/mcp_talk.py $A tasks
tools/mcp_talk.py $A libraries
tools/mcp_talk.py $A disassemble '{"addr": "$F80002", "count": 2}'
```

`read_memory` shows the bytes, `tasks` shows Exec's task lists, `libraries` shows its library list.
The custom chips (`$DFF000`) and the CIAs can't be read this way: reading some of their registers changes
them.

## Exercises

1. **Address 4.** Read the 4 bytes at `$4`. Where is `exec.library`? Which RAM is it in (memory map)?
   Why does the whole system need only this one fixed address?
2. **The library header.** A library starts with a node (14 bytes), then flags, sizes, and at
   offset 20 the **version** (a word) and at 22 the **revision**. Read 64 bytes from exec's base.
   Which version and revision? Compare with what `hello` printed.
3. **A safety check.** At offset 38, `ChkBase` is the base address with every bit flipped
   (`NOT base`). Find it in your dump and check it. Why would Exec store its own address a second
   time, inverted? (Think of a reset: is RAM still good?)
4. **Chip RAM.** At offset 62, `MaxLocMem` is the top of chip RAM. How much chip RAM does this Amiga
   have? Why must the screen be in chip RAM, and the `exec.library` structure doesn't have to be?
5. **The ROM.** Read 32 bytes at `$F80000`. The first word is a marker, the next is `$4EF9`: the 68000's
   `JMP` to a long address. Where does it jump? Check with `disassemble`. Which text do you find in
   the first 32 bytes?
6. **Tasks.** Run `tasks`, then type `newshell` in the Amiga and run `tasks` again. What is new? How
   many tasks are *waiting*, and why is that good for a system that switches tasks by itself?
7. **The screen.** 320 x 256 pixels with 32 colours = 5 bitplanes. How many bytes is that? Compare
   with the ST (S6, 32,000 bytes for 16 colours). A colour register holds 4 bits each for red, green
   and blue: how many colours can it choose from?

## Questions

- What do Agnus, Denise and Paula each do, and why do the screen and the sound have to be in chip RAM?
- How is the copper like the Atari's display list? Who designed both?
- Why can AmigaOS live anywhere in memory? What does a program need to know to call `OpenLibrary`?
- What is AROS, and why does the kit use it instead of a Kickstart?
- What did Exec do in 1985 that the C64 and the Spectrum couldn't, and what did it lack (think of the Guru)?
