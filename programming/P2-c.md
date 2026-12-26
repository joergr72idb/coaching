# P2: C - the language of the kits

Every kit in this course builds a C compiler, and the projects - FujiNet libraries, game clients,
the network tests - are written in C. This lesson writes the sample program from P1 again in C,
compiles it with the Atari kit's **cc65** and measures it. Then you'll see what a compiler gains,
and where it costs bytes.

Answers in `notes/P2.md`, solutions in `programming/answers.md`, section P2.

## 1. What C is

- **C** was made around **1972** at Bell Labs by **Dennis Ritchie**, to write the Unix operating
  system in. It is small, close to the machine, and runs almost everywhere: Linux, Windows' kernel,
  the ESP32 in a FujiNet - all C.
- C is **compiled**: before the program runs, a compiler translates all of it into machine code,
  once. The Atari then runs 6502 code, just as if you had written it in assembly (B10). No
  interpreter reads your lines while it runs.
- **cc65** is a C compiler for 6502 machines (Atari, C64, Apple II, ...). Its parts: `cc65` (C to
  assembly), `ca65` (assembler), `ld65` (linker). `cl65` calls all three.

## 2. From the text to the program

```
prog/fill.c --cc65--> assembly --ca65--> object file --ld65--> fill.xex (+ cc65's library)
```

```sh
tools/a8.sh build prog/fill.c          # -> sandbox/asm/fill.xex, and sandbox/asm/fill.c.s
tools/a8.sh shot  prog/fill.c 300      # run without a window for 300 frames: sandbox/asm/fill.png
tools/a8.sh win   prog/fill.c          # with a window, stopped at main; in the monitor CONT runs on (B10)
```

`.xex` is the Atari's program format: DOS (or the emulator) loads it and jumps to its start. The
compiler's own assembly output, `sandbox/asm/fill.c.s`, is for P3.

## 3. C in five minutes

```c
#include <stdio.h>               /* bring in the declarations of printf, putchar, ... */

int main(void)                   /* the program starts here */
{
    unsigned char p;             /* every variable has a type, declared before use */
    unsigned int i;
    for (i = 0; i < 960; ++i) {  /* start; condition; step */
        ...
    }
    return 0;
}
```

| Type in cc65 | Size | Range |
|---|---|---|
| `unsigned char` | 8 bits, 1 byte | 0 to 255 |
| `unsigned int` | 16 bits, 2 bytes | 0 to 65535 |
| `int` | 16 bits | -32768 to 32767 |
| `long` | 32 bits | about ±2 billion |

On your PC an `int` has 32 bits; on the 6502 cc65 uses 16. The 6502 itself only knows 8: every
16-bit number costs two bytes and twice the work (B10, exercise 5).

## 4. Pointers: an address in a variable

In BASIC you write `POKE 712,70`. In C:

```c
*(unsigned char *)712 = 70;      /* the byte at address 712 becomes 70 */
POKE(712, 70);                   /* the same, as a macro from <peekpoke.h> */
```

`(unsigned char *)712` says: 712 is the address of a byte. The `*` in front means "the byte there".
A variable can hold such an address - a **pointer**:

```c
unsigned char *screen = *(unsigned char **)88;   /* the 2-byte address stored at 88/89 */
screen[5] = 33;                                  /* the byte at screen + 5 becomes 33 (A) */
```

Line 1 is P1's `S=PEEK(88)+256*PEEK(89)` in one go: the 6502 stores addresses low byte first, and
so does cc65.

## 5. The sample program

`prog/fill.c`:

```c
#include <stdio.h>
#include <peekpoke.h>

int main(void)
{
    unsigned char *screen = *(unsigned char **)88;   /* SAVMSC: where the screen starts */
    unsigned char p;
    unsigned int i, t;

    POKE(20, 0); POKE(19, 0);                         /* the clock to 0 */
    for (p = 1; p <= 4; ++p) {
        POKE(712, p * 16 + 6);                        /* border colour */
        for (i = 0; i < 960; ++i)
            screen[i] = p + 32;                       /* screen code: A, B, C, D */
    }
    t = PEEK(19) * 256 + PEEK(20);
    putchar(125);                                     /* clear the screen */
    printf("%u\n", t);
    for (;;)
        ;
}
```

Line by line the same as P1. Two differences: `i` is an `unsigned int` because 959 doesn't fit in
a byte, and the program ends in an endless loop - otherwise it would return to DOS, and the screen
would be gone.

## 6. Try it

```sh
tools/a8.sh build prog/fill.c
tools/a8.sh shot prog/fill.c 300
```

Open `sandbox/asm/fill.png`: the number top left is the time in jiffies. `build` also tells you how
many bytes the program has.

## Exercises

1. **How much faster?** Compare your time with P1's. How many times faster is C? Where did the time
   go in BASIC?
2. **One byte too small.** Predict, then try: make `i` an `unsigned char` (`unsigned char i;` and
   `unsigned int t;`). What does the compiler say? What does the program do? And how big is it now -
   why?
3. **A switch.** `CFLAGS=-Cl tools/a8.sh shot prog/fill.c 300` compiles with `-Cl`: local variables
   become *static* (they get a fixed address instead of a place on cc65's stack). Measure. P3 shows
   why it helps.
4. **The library.** Replace the inner loop by one call: `memset(screen, p + 32, 960);` (with
   `#include <string.h>`). Measure. Who wrote `memset`, and in which language?
5. **The bytes.** The program has over 3000 bytes. Which line pulls in most of them? Try it: replace
   `printf("%u\n", t);` by something smaller, e.g. writing the number into the screen yourself.

## Questions

- What does a compiler do that an interpreter doesn't, and when does each one work?
- What is a pointer? Write `POKE 712,70` in C in two ways.
- Why is an `int` 16 bits in cc65 and 32 bits on your PC?
- Why does the C program end in `for (;;);`?
