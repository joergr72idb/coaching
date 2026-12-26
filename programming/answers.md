# Solutions for programming (P1-P3)

Try first, then compare. All times were measured on 2026-12-10 in the Atari kit's emulator (an
800XL, PAL: 50 jiffies a second) and the C64 kit's VICE.

## P1 - BASIC

1. 4 x 960 = 3840 `POKE`s into the screen (plus 4 for the border and 2 for the clock). 1686 jiffies =
   33.7 s; 33.7 s / 3840 = about **8.8 ms** per pass of the inner loop - for `NEXT`, an addition, a
   `POKE` and another addition. In that time the 6502 runs about 15,000 cycles: several thousand instructions.
2. An address has 16 bits, a byte only 8: the address is stored in two bytes, the **low byte first**
   (at 88), the high byte after it (at 89). With BASIC in the Atari: 64 + 156 x 256 = **40000**
   (`$9C40`). `PEEK(88)+PEEK(89)` = 220: an address in page zero - the program would write over the
   OS's variables and crash.
3. Inverse letters: bit 7 of a screen code (+128) means "show inverted" (B3). Light letters on a
   dark ground become dark letters in light boxes.
4. a) The loop on one line: **1648** jiffies, about 2% faster. b) `C=P+32` before the loop: **1491**,
   about 12% faster. b) helps more: the original adds `P+32` 3840 times, and in Atari BASIC every
   addition is a floating-point addition in BCD (6 bytes) through the OS's slow maths routines. a)
   only saves BASIC the step from one line to the next.
5. Atari: 1686 / 50 = **33.7 s**. C64: 1291 / 60 = **21.5 s** - for 4000 `POKE`s, not 3840. Reasons
   for the Atari's slowness: Atari BASIC does all its arithmetic in BCD floating point through the OS's
   maths routines, which are slow; and ANTIC takes part of the CPU's time to fetch the screen (S1),
   so the 1.77 MHz don't all go to the program. The C64 loses much less to its VIC-II.

## P2 - C

1. 1686 / 28 = about **60 times** faster. In BASIC each `POKE S+I,P+32` meant: read the tokens,
   look up S, I and P, two floating-point additions, convert the result into an integer, and only
   then the store. In C all of that was decided once, by the compiler.
2. cc65 warns: **"Result of comparison is always true"**: an `unsigned char` can never reach 960, so
   `i < 960` never fails. `i` runs 0 ... 255, wraps round to 0 and starts again: the program fills
   the first 256 bytes of the screen with `A` for ever, with the border of pass 1, and never prints a
   time. The program shrinks to **620 bytes**: the compiler knows that nothing after the endless
   loop can ever run, and leaves `printf` out.
3. **14** jiffies, twice as fast. Without `-Cl` every access to `i`, `p` or `screen` goes through
   cc65's software stack; with it, they sit at fixed addresses (P3, section 3).
4. **1** jiffy. `memset` comes from cc65's library: written by the cc65 developers in **assembly**,
   and carefully (P3, exercise 4).
5. `printf`. Without it - e.g. `POKE(1536, t);` instead of the `printf` line, the time then sits at
   address 1536 - the program has **1182 bytes** instead of 3175: `printf` brings 2 KB of code to
   understand `%u` and friends. A routine that writes the digits into the screen memory itself costs
   a few dozen bytes.

## P3 - Assembly and C

1. 100 passes: `002F` = **47 jiffies**: 0.47 per fill, about **1.9** for four. The `0002` from
   section 2 was right, but only because the clock happened to tick twice.
2. Per byte 6 + 2 + 3 = 11 cycles; 4 x 960 x 11 = **42,240** cycles (the last 192 of each fill need
   2 more each for `CPY`, about 1500 more). At 1.77 MHz (PAL: 1,773,447 Hz) that is 0.024 s =
   **1.2 jiffies**. Measured: 1.9. The difference is **ANTIC**: to draw the text screen it reads the
   screen memory, the character set and the display list over the same bus, and the 6502 has to wait
   - in this mode about a third of all cycles.
3. The line calls `ldaxysp` (load a 16-bit value from cc65's stack), `incaxy` (add Y: the + 32) and,
   for `++i`, `addeqysp` (add to a value on the stack). With `-Cl` the variables are at fixed
   addresses (`M0001` to `M0003`): `ldaxysp` and `addeqysp` are gone, `++i` becomes `inc M0003`; only
   `incaxy` is left.
4. `memset` splits the area into two halves and fills both at once with two pointers (`ptr1`, `ptr2`),
   and its loop is unrolled: per pass `STA (ptr1),Y`, `STA (ptr2),Y`, `INY`, twice, then one `BNE`.
   That is four bytes per `BNE` instead of one: per byte about 8 cycles instead of 11, and the pages
   are only counted half as often.
5. Open. A good answer: the logic and the output in BASIC or C, and only the inner loop - the part
   that runs thousands of times - in assembly. That's how the projects in this course are built.
