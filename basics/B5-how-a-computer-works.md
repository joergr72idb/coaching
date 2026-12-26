# B5: How a computer works - CPU, memory, bus, and a program step by step

An 8-bit home computer has the same parts as today's PC: a processor, memory, input and output,
and wires between them. In the C64 or the CPC you can still see each part on the board. This
lesson explains the parts, how they talk over the **bus**, and then you run a small machine
program by hand - exactly as the CPU does it.

Answers in `notes/B5.md`, solutions in `answers.md`, section B5.

## 1. The parts

```
             +---------+
   clock --->|   CPU   |   registers: a few bytes inside the CPU
             +---------+
                 |  address bus (16 lines: which byte?)
                 |  data bus    ( 8 lines: the byte itself)
                 |  control     (read or write? memory or I/O? when?)
   ==============+===========================================  the bus
        |              |                |                |
     +-----+        +-----+       +----------+     +-----------+
     | ROM |        | RAM |       | video    |     | I/O chips |
     +-----+        +-----+       | chip     |     | keyboard, |
   fixed program   working        +----------+     | sound,    |
   (BASIC, OS)     memory                          | joystick  |
                                                   +-----------+
```

| Part | What it does | In the machines of this course |
|---|---|---|
| **CPU** | fetches instructions and carries them out | 6502 (Atari, C64 as 6510, Apple II), Z80 (CPC) |
| **clock** | the beat: one step per tick | Atari 1.77 MHz, C64 0.99 MHz, CPC 4 MHz, Apple IIe 1.02 MHz |
| **ROM** | memory that keeps its content without power: the operating system, BASIC | 16-48 KB |
| **RAM** | working memory, lost when switched off | 64 KB (CPC 6128: 128 KB, switched in banks) |
| **I/O** | the way to the outside: screen, keyboard, sound, disk, network | ANTIC/GTIA/POKEY (Atari), VIC-II/SID (C64), ... |

## 2. The bus

The CPU talks to everything over the same wires:

- **Address bus**, 16 lines on an 8-bit computer: the number of the byte the CPU wants. 16 lines
  give 2^16 = 65,536 addresses - that's where the 64 KB limit comes from (B1).
- **Data bus**, 8 lines: the byte itself, travelling in either direction. "8-bit computer" means
  this bus is 8 bits wide.
- **Control lines**: read or write? (`/RD`, `/WR` on the Z80, `R/W` on the 6502), and when is the
  data valid?

A read, step by step: the CPU puts the address on the address bus, says "read", the chip that is
responsible for that address puts its byte on the data bus, the CPU takes it. Which chip answers
is decided by **address decoding** - logic gates (B2) that look at the high address lines. You saw
that in B2, exercise 4: the FujiNet board answers only when A15 and A14 are 1.

## 3. The memory map

Each address belongs to something. A part of the C64's map:

```
$0000-$03FF   system area (zero page, stack, OS variables)
$0400-$07E7   the text screen: 1000 bytes, one per character (40 x 25)
$0801-$9FFF   BASIC programs
$A000-$BFFF   BASIC ROM
$C000-$CFFF   free RAM
$D000-$DFFF   I/O: VIC-II video ($D000), SID sound ($D400), colour RAM, CIA chips
$E000-$FFFF   KERNAL ROM (the operating system)
```

Writing to `$D020` doesn't store a byte in memory - it changes the border colour. That's
**memory-mapped I/O**: devices sit in the memory map, and the CPU talks to them like to memory.
The 6502 machines all work this way.

The Z80 (CPC) also has a **separate I/O space** with its own instructions `IN` and `OUT` and its
own control line `/IORQ`. That's why the FujiNet for the CPC answers on **ports** `&FBBA` and
`&FBBB` instead of memory addresses.

## 4. Inside the CPU: registers and the cycle

The 6502 has very few registers - each one byte, except the program counter:

| Register | Name | Use |
|---|---|---|
| A | accumulator | calculations happen here |
| X, Y | index registers | counters, offsets |
| PC | program counter (16 bit) | the address of the next instruction |
| SP | stack pointer | the top of the stack (page `$01`) |
| P | status | flags: carry (B4), zero, negative, ... |

The CPU repeats forever:

```
1. FETCH    read the byte at address PC   (that's the opcode)
2. DECODE   what instruction is it, how many bytes does it need?
3. EXECUTE  read the operands, compute, write the result
4. PC moves on to the next instruction - and back to 1
```

A program is nothing but bytes in memory. Whether a byte is an instruction, a number or a letter
depends only on how the CPU (or a program) reads it.

## 5. A program by hand

These four instructions are at address `$C000` (6502):

| Address | Bytes | Instruction | Meaning |
|---|---|---|---|
| `$C000` | `A9 05` | `LDA #$05` | load the number 5 into A |
| `$C002` | `18` | `CLC` | clear the carry flag |
| `$C003` | `69 03` | `ADC #$03` | A = A + 3 + carry |
| `$C005` | `8D 00 06` | `STA $0600` | store A at address `$0600` |

In memory, that's simply: `A9 05 18 69 03 8D 00 06`.

## Exercises

**1. Run it as the CPU**

Make a table with the columns PC, opcode, A, carry, and memory `$0600`. Go through the program
above step by step. What's in `$0600` at the end? How many bytes did the CPU read in total
(instructions and operands)?

**2. Little-endian again**

In `8D 00 06`, the address `$0600` is stored as `00 06`. Which byte order is that (B3)?

**3. Decode a real program**

The bytes `A9 0F 8D 20 D0` run on a C64. `A9` is `LDA #`, `8D` is `STA` (absolute address).
a) Write the two instructions. b) Which address is written, and what is it (section 3)?
c) Find the same thing in C64 BASIC in `../development-kit-c64-and-fujinet/samples/hello.bas`
   (B1, exercise 5). How is `POKE` related to `STA`?

**4. Address decoding**

a) On the C64, which address lines decide whether an address is in the I/O area `$D000-$DFFF`?
   (Write `$D000` and `$DFFF` in binary and compare the top four bits.)
b) How many addresses are in that area?

**5. Speed**

a) The CPC's Z80 runs at 4 MHz. How long is one clock tick, in nanoseconds?
b) The FujiNet board has 255 ns to answer a ROM read. How many Z80 ticks is that?
c) The RP2350 on the board runs at 250 MHz. How many of *its* ticks fit into the same 255 ns? Why
   does the board need such a fast chip to imitate a slow one?

**6. Thinking questions**

a) Why does the screen of the C64 change immediately when a program writes to `$0400`?
b) The Apple II has no colour registers at all (unit 15). Where does the colour of a block come
   from, then?
c) Why can a program that is bytes in memory also change itself? Is that useful or dangerous?
