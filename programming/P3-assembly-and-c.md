# P3: Assembly and C - the sample program by hand, and what the compiler made of it

B10 taught you the 6502's instructions. Now the sample program from P1 and P2 gets written a third
time, in assembly - and then you look inside the C version: which instructions did cc65 make, why is
it slower than yours, and how do C and assembly work together? At the end you compare all three.

Answers in `notes/P3.md`, solutions in `programming/answers.md`, section P3. Needs B10, P1, P2.

## 1. The sample program in assembly

`prog/fillasm.s` (the whole file has comments on every line; here the heart of it):

```
start:  lda     #0              ; the clock to 0
        sta     RTCLOK+2
        sta     RTCLOK+1
        lda     #1
        sta     pass
next:   lda     pass            ; border colour: pass * 16 + 6
        asl
        asl
        asl
        asl
        ora     #6
        sta     COLOR4
        lda     pass            ; the screen code: pass + 32
        clc
        adc     #32
        jsr     fill
        inc     pass
        lda     pass
        cmp     #5
        bne     next
        ...                     ; read the clock, clear the screen, show the time in hex

fill:   ldx     SAVMSC          ; ptr = start of the screen
        stx     ptr
        ldx     SAVMSC+1
        stx     ptr+1
        ldx     #3              ; 3 whole pages of 256 bytes
        ldy     #0
page:   sta     (ptr),y
        iny
        bne     page            ; 256 times, until Y wraps round to 0
        inc     ptr+1
        dex
        bne     page
rest:   sta     (ptr),y         ; and the last 192 bytes: 960 = 3 x 256 + 192
        iny
        cpy     #192
        bne     rest
        rts
```

`* 16` is four shifts left (B3). The 6502 has no 16-bit counter, so `fill` counts in **pages**: Y
runs through 256 bytes, then the high byte of the pointer goes up by one. Three instructions per
byte: `STA`, `INY`, `BNE`.

```sh
tools/a8.sh build prog/fillasm.s        # 165 bytes; listing sandbox/asm/fillasm.lst
tools/a8.sh shot  prog/fillasm.s 200    # the time, in hex: sandbox/asm/fillasm.png
```

## 2. Too fast to measure

The result is `0002`: two jiffies, 1/25 s. The clock only counts whole frames, so 2 can mean
anything from just over 1 to just under 3. To measure something that fast, do it many times: in
exercise 1 you let it fill the screen 100 times.

## 3. What the compiler made: `sandbox/asm/fill.c.s`

`tools/a8.sh build prog/fill.c` also writes cc65's assembly, with the C line above each part. The
inner loop `for (i = 0; i < 960; ++i) screen[i] = p + 32;` became (shortened):

```
L0006:  ldy     #$03            ; i < 960?  the high byte of i ...
        lda     (c_sp),y
        cmp     #$03
        ...                     ; ... then the low byte, against $C0 (960 = $03C0)
        ldy     #$03            ; screen + i: a 16-bit addition
        jsr     ldaxysp         ;   (a call into cc65's library)
        ...
        sta     ptr1
        ...
        lda     (c_sp),y        ; p
        ldy     #$20
        jsr     incaxy          ; + 32 (another call)
        ldy     #$00
        sta     (ptr1),y        ; the one store that matters
        ldy     #$02            ; ++i
        ldx     #$00
        lda     #$01
        jsr     addeqysp        ; (and another)
        jmp     L0006
```

About 30 instructions and three subroutine calls for every byte, where `fillasm.s` needs three
instructions. The reasons:

- **Local variables live on a stack in memory.** The 6502's own stack is only 256 bytes, so cc65
  keeps a second one, `c_sp`, and reaches every local variable through it: `lda (c_sp),y`. That's
  what `-Cl` changes (P2, exercise 3): static locals get fixed addresses.
- **`i` is 16 bits**, and the 6502 works in 8: each comparison and each addition is done twice.
- **`p + 32` is worked out again for each byte.** The compiler doesn't notice it never changes
  inside the loop. (P1, exercise 4b: BASIC didn't either.)

cc65 is a simple compiler: it makes correct code, but not clever code. Big compilers for modern
processors do much more.

## 4. C and assembly together

The usual way: C for the frame - the logic, the output - and assembly only where the time is spent.
`prog/fillfn.s` is the `fill` loop as a C function:

```
; void __fastcall__ fill(unsigned char code);
        .export _fill
        .importzp ptr1
_fill:  ldx     SAVMSC
        stx     ptr1
        ...                     ; the same loop as in fillasm.s, with cc65's ptr1
        rts
```

- **The name:** C's `fill` is `_fill` in assembly; `.export` makes it visible to the linker.
- **The argument:** with `__fastcall__` (cc65's default) the last argument arrives in **A** (and X
  for the high byte of a 16-bit value). One byte, one register: nothing to fetch from the stack.
- **`ptr1`** is one of cc65's scratch pointers in page zero: a function may use it freely.

`prog/fillmix.c` declares it with `void __fastcall__ fill(unsigned char code);` and calls
`fill(p + 32);`. Build both files together:

```sh
tools/a8.sh shot prog/fillmix.c+prog/fillfn.s 300
```

## 5. All five side by side

| Version | Jiffies (1/50 s) | Bytes |
|---|---|---|
| P1: Atari BASIC | 1686 | the program in BASIC's memory |
| P2: C (cc65 -O) | 28 | 3175 |
| P2: C with `-Cl` | 14 | 3133 |
| P3: C + `fill` in assembly | 2 | 3125 |
| P3: assembly | 2 (100 passes: 47) | 165 |
| P2, exercise 4: C with `memset` | 1 | 3209 |

Measured on 2026-12-10 in the Atari kit's emulator (PAL). Most of the C versions' bytes are
`printf` and cc65's start-up code, not the loop.

## Exercises

1. **100 times.** Copy `prog/fillasm.s` to `sandbox/fill100.s` and change `cmp #5` into `cmp #101`:
   100 passes. Measure. How long does one fill take? And four?
2. **Count the cycles.** `STA (zp),Y` takes 6 cycles, `INY` 2, `BNE` 3 when it jumps. How many cycles
   are 4 x 960 bytes? At 1.77 MHz, how many jiffies? Compare with exercise 1. Why is the real Atari
   slower than your sum? (Think about who else reads the memory: ANTIC, S1.)
3. **Read the compiler.** Open `sandbox/asm/fill.c.s` (after `tools/a8.sh build prog/fill.c`). Find
   the line `screen[i] = p + 32;`. Which library routines does it call? Then build with `CFLAGS=-Cl`
   and compare: what disappeared?
4. **`memset` beats you.** cc65's `memset` (P2, exercise 4) needs 1 jiffy, `fill` 2. Its source is in
   the kit: `src/cc65/libsrc/common/memset.s`. Find its inner loop. What does it do per pass that
   `fill` doesn't?
5. **Your choice.** Take a program of your own idea - a loop that draws, counts or fills. Write it in
   BASIC first, then decide: which part would you move to C, which to assembly, and why?

## Questions

- Why is assembly faster than the C version - what exactly does the compiler do more?
- What does `__fastcall__` mean, and where is the argument when `fill` starts?
- When is BASIC the right choice, when C, when assembly?
- Why do the projects in this course use C with a little assembly, and not assembly only?
