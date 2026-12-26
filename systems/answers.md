# Solutions for the systems (S1-S9)

Try first, then compare. The numbers were checked in the kits' emulators (2026-12-06).

## S1 - Atari 800XL

1. 40960 = `$A000`. Atari BASIC's ROM starts there: the RAM above it is hidden while BASIC is on.
   (Without BASIC, RAMTOP moves up to `$C000`: 8 KB more.)
2. 52 = `0011 0100`: upper nibble 3 = the hue, lower nibble 4 = the brightness (only even values
   count: bit 0 is ignored). `SETCOLOR 4,3,4` does the same (register 4 = 712 = the border).
   `POKE 712,0` gives a black border.
3. Nothing visible, or one flicker: the OS copies 710 into `$D018` at the next vertical blank, 1/50 s
   later, and your value is gone. To keep a colour, write the shadow (710), or switch the copying off.
4. 53248 = `$D000` (GTIA), 53760 = `$D200` (POKEY), 54272 = `$D400` (ANTIC).
5. 1,770,000 / 50 = about 35,400 cycles per picture. ANTIC takes some of them (more in text and high
   resolution modes): a program that counts cycles - music, raster effects - must know how many are
   left, or switch the screen off (fast loaders and demos do).

## S2 - Commodore 64

1. -26627 + 65536 = 38909: almost the 38911 of the start screen (two bytes are used by an empty
   program). `FRE` returns a 16-bit number that BASIC reads as signed: everything above 32767
   comes out negative.
2. 240 = `1111 0000`. The register only stores the lower 4 bits; the upper 4 are not connected and
   read as 1. `and 15` (`0000 1111`) keeps the lower 4 bits.
3. Line 2 (counting from 0: line 1) starts at 1024 + 40 = 1064; its third character (index 2) is
   1066 = `$042A`, its colour at 55296 + 42 = 55338 = `$D82A`.
4. 53248 = `$D000` VIC-II, 54272 = `$D400` SID, 56320 = `$DC00` CIA 1.
5. Advantage: the drive does the disk work itself (and can even run programs - fast loaders use
   that); the C64 is free meanwhile. Disadvantage: cost (a second computer), and the slow serial
   cable between the two becomes the bottleneck.

## S3 - CPC 6128

1. 16 KB screen at `&C000`, the firmware's and BASIC's variables at the top of `&8000`-`&BFFF`, and
   the second 64 KB, which BASIC doesn't use for programs (it's for RAM disks, data, banked
   programs). The M4 board's ROM takes some bytes too: about 42,100 instead of about 42,250.
2. A thin line at the top of the screen: 80 bytes = the first pixel line across the whole width.
   `&C800` is the second pixel line of the first character row (each pixel line of a character row
   is `&800` further); `&C050` (80 bytes on) is the first pixel line of the second character row.
3. `PEEK` reads memory, `INP` reads an I/O port: two different spaces, with different signals on the
   bus (the Z80's `/MREQ` vs `/IORQ`). The chips sit in I/O space, so the memory map shows only RAM
   and ROM.
4. 16,000 bytes for each: mode 0 4 bits per pixel (16 colours) x 160 x 200; mode 1 2 bits (4
   colours) x 320 x 200; mode 2 1 bit (2 colours) x 640 x 200. 160 x 200 x 4 bits = 128,000 bits =
   16,000 bytes - the 16 KB at `&C000` (16,384, with a few bytes unused).
5. `EVERY 25 GOSUB 100`. `TIME/300` counts seconds since switching on (TIME is in 1/300 s).

## S4 - Apple IIe

1. -16384 + 65536 = 49152 = `$C000`, the keyboard. A 16-bit address read as signed: Applesoft
   accepts both forms. Old programs use the negative one because Integer BASIC, the Apple II's
   first BASIC, only knew whole numbers from -32768 to 32767.
2. 13 is RETURN (the last key pressed). `$C010` clears bit 7 ("key waiting").
3. -16336 + 65536 = 49200 = `$C030`. Any access moves the speaker; the value is not stored anywhere.
   `FOR I=1 TO 100: POKE -16336,0: NEXT` - a buzz, not a clean tone: BASIC is too slow and uneven for
   a tone. Machine programs make music this way.
4. 1152 = `$0480` is line 1 (the second line, counting from 0). 1064 = `$0428` is line 8 (the ninth
   line): the `C` appears in the middle of the screen, not on line 2.
5. `A9 C4` LDA #$C4 (the code of `D`), `8D 01 04` STA $0401, `60` RTS: a `D` appears in the second
   column of the first line - next to the `A`.
6. The C64: its BASIC programs also start at `$0801` = 2049. Both BASICs come from Microsoft.

## S5 - Sinclair QL

1. 262144 = `$40000`, 131072 = `$20000`. The RAM runs from `$20000` (the screen is at its start) to
   `$3FFFF`: `$40000 - $20000 = $20000` = 131,072 bytes = 128 KB.
2. The 68008 has 20 address lines: 2^20 = 1 MB = `$00000`-`$FFFFF`, 5 hex digits (each digit is 4
   lines). The 6510 has 16: 64 KB, 4 digits.
3. Mode 4: 512 x 256 x 2 bits = 262,144 bits = 32,768 bytes. Mode 8: 256 x 256 x 4 bits = 32,768
   bytes too. Both fit exactly into the 32 KB at `$20000`-`$27FFF`.
4. `$4C000` -> `$0C000` (A18 is ignored: subtract `$40000`); `$CC000` -> `$0C000` too (A18 and A19
   ignored: subtract `$C0000`). At boot QDOS looks for ROMs at `$0C000` and in the expansion area at
   `$C0000`-`$DC000`: it finds the cartridge's ROM a second time at `$CC000`. The FujiNet ROM checks
   whether its driver is already linked, so it isn't linked twice.
5. ```
   200 DEFine PROCedure table(n)
   210   FOR i=1 TO 10: PRINT n;" x ";i;" = ";n*i
   220 END DEFine
   ```
   Then `table 7`.

`ver$` gives `JSL1` in the emulator: the Minerva ROM, a later free replacement for the QL's ROM. An
original QL says e.g. `JM` or `JS`.

## S6 - Atari ST

(Checked in Hatari 2.5 with EmuTOS 1.4 on a 1 MB ST, 2026-12-07.)

1. `00 10 00 00` = `$00100000` = 1,048,576 bytes = 1 MB: phystop is the first address *after* the
   RAM. Big-endian, high byte first. A 6502 would store the same number little-endian: `00 00 10 00`.
2. `00 0F 80 00` = `$000F8000`. `$100000 - $F8000 = $8000` = 32,768 bytes below the end of RAM. The
   screen needs 320 x 200 x 4 bits = 256,000 bits = 32,000 bytes: it fits, with 768 bytes to spare.
   TOS puts the screen at the very top of RAM, so programs get one block of memory below it.
3. The difference divided by 200 gives the seconds (2,000 for 10 seconds). The ST counts four times
   as often as the 800XL (50 Hz) and less often than the CPC's `TIME` (300 Hz). Quest of the Four's
   ST client uses this counter as its clock.
4. Colour 0 becomes `$0007`: pure blue (R 0, G 0, B 7). Everything drawn in colour 0 turns blue,
   where white was: the border around the picture, the menu bar, the labels under the icons. The
   green desktop turns blue-green: its pattern is a checkerboard of green dots and colour-0 dots.
   It stays blue (still `00 07` ten seconds later): the ST has no shadow registers that the
   operating system copies 50 times a second (the 800XL has, S1) - the palette register *is* the
   colour. `$0777` is white again.
5. The 68000 has 24 address lines: 2^24 = 16 MB = `$000000-$FFFFFF`, 6 hex digits. The QL's 68008
   has 20 (1 MB, 5 digits), the C64's 6510 has 16 (64 KB, 4 digits). Each hex digit is 4 lines.
6. Writing a word to `$000001` is an odd address: address error, **3 bombs**. `$000400` is in the
   protected first 2 KB: from user mode that's a bus error, **2 bombs**. A 6502 reads and writes
   single bytes only, so "odd" doesn't exist for it, and it has no protected memory at all.
7. 320 x 200 x 4 bits = 32,000 bytes. One line: 320 pixels x 4 bits = 1,280 bits = 160 bytes
   (20 groups of 16 pixels x 8 bytes). Colour 5 = `0101`: bit 0 (the lowest) goes to the first word,
   bit 1 to the second, bit 2 to the third, bit 3 to the fourth. So the highest bit (bit 15) of the
   first and the third word is set, in the second and fourth it is clear.

## S7 - IBM PC/AT

1. `B800:0000` = `B800` x 16 + 0 = `B8000`. `0040:0013` = `00400` + `13` = `00413` (the BIOS's word
   with the memory size in KB). `B800:00A0` = `B80A0`. Other ways to write `B8000`: `B000:8000`,
   `B7FF:0010`, `A801:FFF0`, ... Every segment from `A801` to `B800` works with the right offset:
   4096 ways. That's why two different pointers can mean the same byte.
2. 2^20 = 1,048,576 bytes = 1 MB: `00000`-`FFFFF`, 5 hex digits. 640 KB = 655,360 = `A0000`: the
   first address of the video area. The 24 lines (16 MB) only work in protected mode; DOS runs in
   real mode, which behaves like an 8086 with 20 lines. (One trick reaches 64 KB more: the 21st
   line, A20, gives the "high memory area" just above 1 MB.)
3. 80 x 25 x 2 = 4000 bytes (`FA0`). A line has 80 x 2 = 160 = `A0` bytes: the second line starts
   at `B800:00A0`. The first character is at `B800:0000`, its colour at `B800:0001`.
4. `mem` shows **512K** conventional memory (tried 2026-12-10): DOS can use `00000`-`7FFFF`. The
   PC kit sets the AT's CMOS to 512 KB base memory, like an AT with 512 KB on its board; IBM's
   128 KB card brought it to 640 KB. The limit of the memory map would allow 640 KB; the machine
   just has less.
5. Entry = number x 4. `F5` x 4 = `3D4`: at `0000:03D4`. `21` x 4 = `84`: at `0000:0084`.

`FUJINET.SYS` reports at boot: port 3F8h (COM1), 115200 baud, the firmware version and "INT F5
Functions installed". `hello` prints the DOS version (7.10 for FreeDOS) and checks INT F5.

## S8 - ZX Spectrum

1. 256 x 192 = 49,152 bits = 6144 bytes (16384-22527). 32 x 24 = 768 attribute bytes
   (22528-23295). Together 6912 bytes. The C64's bitmap needs 8000 + 1000 = 9000 bytes for 320 x 200.
2. 56 = `0011 1000`: FLASH 0, BRIGHT 0, PAPER `111` = 7 (white), INK `000` = 0 (black): black on
   white, the Spectrum's default.
3. 178 = `1011 0010`: FLASH 1, BRIGHT 0, PAPER `110` = 6 (yellow), INK `010` = 2 (red). The top left
   8 x 8 block turns yellow, anything drawn in it red, and the two swap all the time (FLASH). Tried
   2026-12-10: the first digit on the screen flashed red on yellow.
4. PROG, where the BASIC program starts: 23755 (tried 2026-12-10). One byte only counts to 255, so
   the address needs two: 23755 = 92 x 256 + 203. The Z80 stores the **low byte first** (203 at
   23635, 92 at 23636): little-endian, like the 6502. The 68000 (S6) stores the high byte first.
5. 65535 - 65368 + 1 = 168 bytes = 21 characters of 8 bytes (they sit on the keys A to U in
   graphics mode).

The Spectrum's values: RAMTOP (23730) = 65367, P_RAMT (23732) = 65535 (the last byte of RAM on a
48K), UDG (23675) = 65368, CHANS (23631) = 23734.

## S9 - Amiga

(Checked 2026-12-26 in the Amiga kit: FS-UAE 3.1.66, Amiga 500, AROS ROM SVN50730, through `tools/mcp_talk.py`.
The structure offsets come from the NDK's `exec/libraries.i` and `exec/execbase.i`. With a real Kickstart,
or another memory setup, the addresses differ, and the reasoning stays the same.)

1. `00 C0 05 8C` = `$00C0058C`: exec.library is at `$C0058C`, in the trapdoor's "slow" RAM
   (`$C00000`-`$C7FFFF`), not in chip RAM. Big-endian: the high byte first. One fixed address is
   enough, because exec.library knows where everything else is: its lists of libraries, devices and
   tasks. Every program starts at address 4 and asks Exec for the rest by name. That's why the ROM
   and the RAM layout can change without breaking programs.
2. At offset 20: `00 33` = version 51, at 22: `00 03` = revision 3: exec.library 51.3, the same 51
   that `hello` printed (`exec.library version 51`). AROS counts its own versions. Kickstart 1.3's
   exec is version 34, and 3.1's is 40.
3. Offset 38: `FF 3F FA 73`. NOT `$00C0058C` = `$FF3FFA73`: it matches. After a reset, Exec looks at
   address 4 and checks that the base and its complement still fit. If they do, RAM has survived, and
   Exec can keep things like the reset vectors (`ColdCapture`) and RAM disks. If they don't, it starts
   from scratch. One random bit pattern rarely matches its own inverse by chance.
4. Offset 62: `00 08 00 00` = `$80000` = 512 KB of chip RAM (`$000000`-`$07FFFF`). The screen is read
   by Agnus and Denise through DMA, without the CPU, and the chips can only reach chip RAM. Only the
   CPU ever reads exec.library's structure, so it can be in any RAM.
5. `11 11 4E F9 00 F8 00 F8`: marker `$1111`, then `JMP $00F800F8`. `disassemble` shows
   `jmp $F800F8`. The text at `$F80018` is `AROS ROM`. (The jump table works the same way: at
   exec's base minus 552, `$C00364`, `disassemble` shows `jmp $FE9860`, where `OpenLibrary` lives in
   the ROM.)
6. After `newshell` there is one more `CLI` process and one more `CON` process (the handler for the
   new window): 17 *waiting* entries before, 19 after, plus the `ThisTask` line (the task that
   ran when the emulator stopped between two frames; here console.device, which shows up in the list
   too). Nearly everything is waiting. A waiting task takes no CPU time. It only becomes
   ready when its signal arrives (a key, a message, a timer). So Exec can switch between ready tasks
   by itself, and dozens of waiting ones cost nothing.
7. 320 x 256 x 5 bits = 409,600 bits = 51,200 bytes, much more than the ST's 32,000 bytes (320 x
   200 x 4 bits). PAL has 256 lines instead of 200, and there is a fifth bitplane. 4 + 4 + 4 bits = 12 bits = 4096
   colours to choose from. The ST's shifter has 3 bits each, 512 colours.
