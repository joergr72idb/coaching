# Solutions for the basics (B1-B11)

Try first, then compare. Where there is more than one right way, one is shown.

## B1 - Number systems

1. a) 15  b) 128  c) 255  d) 100  e) 65 (the letter `A` in ASCII, B3)
2. a) `0100 0000`  b) `0110 0100`  c) `0111 1111`  d) `1100 1000`  e) `1111 1111`
3. a) `C0`  b) `7F`  c) `1010 0101`  d) `0011 1100`
4. a) 255  b) 49152  c) 64442  d) 53280
5. a) `$1966`  b) `$7C3` (`$07C3` as 16 bits)  c) `$17F0`  d) `$D020` - the same as 4d.
   `40 c=c+1:poke 53280,c and 15` changes the C64's border colour again and again: 53280 is
   `$D020`, the VIC-II's border colour register (B5).
6. a) 2^16 = 65,536. An 8-bit CPU like the 6502 or Z80 has 16 address lines, so it can number
   65,536 bytes = 64 × 1024 = 64 KB (B5).
   b) In hex the borders of memory areas are round numbers: `$C000`, `$D000`, `$E000` are 49152,
   53248, 57344 in decimal. Areas are powers of two, and hex shows them directly.
   c) `FFF` = 4095, `999` = 999. Each hex digit has 16 possibilities instead of 10.
   d) `1100 0000`. A marker must be recognisable in a stream of bytes. The FujiBus framing (SLIP)
   guarantees `C0` never appears *inside* a packet: a `C0` in the data is replaced by two other
   bytes. So every `C0` is a packet border.

## B2 - Boolean algebra

1. a)

   | A | B | A ∧ ¬B |
   |---|---|---|
   | 0 | 0 | 0 |
   | 0 | 1 | 0 |
   | 1 | 0 | 1 |
   | 1 | 1 | 0 |

   b) 8 rows (2^3); the output is 1 in exactly one row, A = B = C = 1.
2. Both columns are 1, 1, 1, 0 for the rows 00, 01, 10, 11.
3. a) ¬A = NAND(A, A)
   b) A ∧ B = NAND( NAND(A, B), NAND(A, B) )  - a NAND followed by a NOT
   c) A ∨ B = NAND( NAND(A, A), NAND(B, B) )  - by De Morgan: ¬(¬A ∧ ¬B)
4. a) 8 rows; ROMDIS_EN is 1 only in the row ROMSEL = A15 = A14 = 1.
   b) `$C000` = `1100 0000 0000 0000`, `$FFFF` = `1111 1111 1111 1111`: in the whole area the
   two top bits are `11`. `$8000` = `1000 0000 0000 0000`: A14 = 0, so no ROMDIS.
5. a)

   | /RD | /DRIVE | DRIVE | DIR | /OE | buffer on? | direction |
   |---|---|---|---|---|---|---|
   | 1 | 1 | 0 | 0 | 0 | on | CPC → board (listening) |
   | 1 | 0 | 1 | 0 | 0 | on | CPC → board (listening) |
   | 0 | 1 | 0 | 0 | 1 | **off** | - |
   | 0 | 0 | 1 | 1 | 0 | on | **board → CPC** |

   b) Row 4: the CPC reads (`/RD = 0`) and the board wants to answer (`/DRIVE = 0`). Only then
   does the board drive the CPC's data bus - exactly right.
   c) In row 3 the CPC reads from someone else - RAM or its own ROM. That chip drives the data
   bus. If our buffer drove it at the same time, two outputs would fight ("bus contention"): the
   CPU reads garbage, and the chips can get hot or be damaged.
   d) A NOT: NOR(x, x) = ¬(x ∨ x) = ¬x.
6. a) `0000 1010`  b) `1100 1111`  c) `0011 0101`
   d) `& 0000 1111` keeps the low nibble and clears the high one; `^ 1111 1111` flips all bits.

## B3 - Bits and bytes

1. a) `$9B` = `1001 1011`: yes. `$41` = `0100 0001`: no.
   b) `$9B`: bit 0 is 1, odd. `$40`: bit 0 is 0, even.
   c) `$C2` = `1100 0010`: bits 7, 6 and 1 - user name, password, clean session.
2. a) `$1B`  b) `$C1`  c) `$61` = `a` - XOR with `$20` switches between upper and lower case.
   d) low nibble only: `$0F`; bit 3 only: `$08`.
3. a) `$50`  b) `$0F`  c) `($09 & 3) << 8` = `$100` = 256; `| $2C` (44) = **300**.
4. a) little-endian `C3 07`, big-endian `07 C3`.
   b) `96 02` little-endian = `$0296`, the ATR "magic number".
   c) Big-endian (high byte first): `$0007` = 7 - the topic `AtariXL` has 7 letters.
5. a) `43 50 43`  b) `Hello`
   c) digit: `c - '0'` (or `c - 0x30`, or `c & 0x0F`). Upper case: clear bit 5, `c & 0xDF`.
   d) No new line: in ATASCII, `$0D` and `$0A` are graphics characters, not line ends. The Atari
   shows two small symbols and continues on the same line.
6. a) `9602 8016` at the very start.
   b) Offset 16 = `0x10`, the second line of the dump.
   c) Machine code doesn't make words: the right column shows dots and random characters. At
   offset 46096 (the DOS 2 directory) the file names appear on the right: `AUTORUN SYS`, `CONFIG  COM`, ...

## B4 - Arithmetic

1. a) `0001 0000` (15 + 1 = 16)  b) `0111 1111` (85 + 42 = 127)
   c) 128 + 128 = 256: kept `0000 0000`, the carry is 1.
2. a) 260 - 256 = **4**  b) `$0001`  c) 3 - 5 = -2 → 256 - 2 = **254**
   d) 2^24 = 16,777,216 frames ÷ 50 = 335,544 s ÷ 86,400 = **3.88 days**.
   e) **416** frames = 8.32 s. (Without `& 0xFFFFFF` the result would be negative - or, as an
   unsigned number, about 4 billion.)
3. a) -1 = `1111 1111` `$FF`; -2 = `1111 1110` `$FE`; -16 = `1111 0000` `$F0`;
   -128 = `1000 0000` `$80`.
   b) `$F6` = -10; `$80` = -128; `$7F` = +127.
   c) -3 = `1111 1101`; `0000 0111 + 1111 1101 = 1 0000 0100` → 8 bits: `0000 0100` = 4.
   d) 256 patterns: 128 have bit 7 = 0 (0 to 127 - zero is one of them), 128 have bit 7 = 1
   (-1 to -128). Zero "uses up" one place on the positive side.
4. | A | B | SUM | CARRY |
   |---|---|---|---|
   | 0 | 0 | 0 | 0 |
   | 0 | 1 | 1 | 0 |
   | 1 | 0 | 1 | 0 |
   | 1 | 1 | 0 | 1 |

   SUM = A XOR B, CARRY = A AND B.
5. a) 42 → `$42` = `0100 0010`; 1988 → `19 88` = `0001 1001 1000 1000`.
   b) No: the low nibble `A` (10) is not a decimal digit.
   c) 2026.
6. The score jumps from 255 to **0**. Avoid it with a 16-bit score (two bytes, carry into the
   high byte), or by stopping at 255, or by checking before adding.

## B5 - How a computer works

1. | PC | opcode | instruction | A | carry | `$0600` |
   |---|---|---|---|---|---|
   | `$C000` | `A9` | `LDA #$05` | 5 | ? | ? |
   | `$C002` | `18` | `CLC` | 5 | 0 | ? |
   | `$C003` | `69` | `ADC #$03` | 8 | 0 | ? |
   | `$C005` | `8D` | `STA $0600` | 8 | 0 | **8** |

   8 bytes read: 2 + 1 + 2 + 3. (The CPU also *writes* one byte at the end.)
2. Little-endian: low byte `00` first, then the high byte `06`.
3. a) `LDA #$0F` - `STA $D020`
   b) `$D020`, the VIC-II's border colour register: the border turns colour 15 (light grey).
   c) `POKE 53280,...` - BASIC's `POKE address,value` does what `STA` does: writes one byte to
   an address.
4. a) `$D000` = `1101 0000 0000 0000`, `$DFFF` = `1101 1111 1111 1111`: the top four lines
   A15-A12 are `1101` in the whole area. A decoder only has to check these four.
   b) `$1000` = 4096 addresses.
5. a) 1 / 4,000,000 s = 250 ns.
   b) About **one** Z80 tick (255 ns ÷ 250 ns).
   c) 250 MHz → 4 ns per tick: about **63** ticks. In that time the RP2350 must see the address,
      decide, fetch the ROM byte and drive the bus - in software. Imitating hardware with a
      program needs a chip many times faster than the one it imitates.
6. a) The video chip reads the screen memory (`$0400`...) for every frame it draws. Change the
   memory, and the next frame shows it.
   b) From the bytes in the screen memory themselves: in lo-res, each nibble of a byte is the
   colour of one block. To change a colour, the program rewrites the bytes (unit 15).
   c) Code and data share the same memory (the "von Neumann" design). Useful: loaders that unpack
   a program, fast tricks that patch an instruction. Dangerous: a bug that writes to the wrong
   address can destroy the program itself.

## B6 - Networks

1. a) `curl` shows only the content; `nc` shows the whole answer: status line, headers, empty
   line, content. `curl` speaks HTTP for you - with `nc` you speak it yourself.
   b) `HTTP/1.0 200 OK`: success. `/nothing.txt` gives `404 File not found`.
   c) One line per request: the client's address, the time, the request line, the status code.
   d) `curl` = `m4_http_get` (the M4 does HTTP for the CPC); `nc` with `printf` = the raw TCP
      socket, where the program writes the request itself.
2. a) `0d 0a` = CR LF, the line end of HTTP (and most internet protocols).
   b) After the first `0d 0a 0d 0a` - an empty line ends the header.
3. a) Yes, as `127.0.0.1:18080`: only programs on this computer can connect. `0.0.0.0` means all
   network interfaces - other computers in the network could connect too.
   b) The line is gone.
4. a) Each poll is a whole new HTTP request: more bytes, more waiting, and a direction only
   arrives with the next poll (unit 9 measured 70-300 ms). It was done because the C64 and CPC
   network add-ons couldn't keep a TCP socket open from BASIC reliably.
   b) UDP never waits for a lost packet to be resent: for fast games, a lost update is better
   than a late one. Here TCP was simpler: little data, a local network that rarely loses
   packets, and TCP is what the retro network add-ons offer.
   c) 2^32 ≈ 4.3 billion - fewer than the devices in the world today. Hence routers that share
   one address between many devices (NAT), and the newer IPv6 with 128-bit addresses.

## B7 - Voltage and logic levels

1. a) 3.3 V / 10,000 Ω = 0.33 mA.
   b) R = 3 V / 0.010 A = **300 Ω** (the next standard value: 330 Ω - a little less current).
   c) 1.3 V / 0.010 A = 130 Ω (standard 150 Ω).
   d) 5 V × 0.15 A = 0.75 W.
2. a) 0.3 V = 0; 1.4 V = undefined; 2.6 V = 1; 4.9 V = 1.
   b) Yes: 2.4 V ≥ 2.0 V, margin 0.4 V. (Low side: 0.4 V ≤ 0.8 V, margin 0.4 V.)
   c) No: 2.4 V is far below 3.5 V - the Z80's 1 may be read as 0 or undefined.
   d) Yes: 2.62 V ≥ 2.0 V.
3. a) The CPC is on while the board is still unpowered (tolerance only "while powered"); and the
   pins that are not 5 V tolerant at all (on the RP2350B, GPIO 40-47).
   b) Its inputs take up to 5.5 V even with no supply, and its outputs are off then (Ioff), so the
   RP2350 never sees the CPC's 5 V, whatever is switched on first.
4. a) 3.3 V / 10 kΩ = 0.33 mA - no problem; the output can sink several mA.
   b) Random values (noise, or whatever charge is left). `/DRIVE` floating low would let the
   board drive the data bus during someone else's read - bus contention (B2, exercise 5c).
5. A 3.3 V-side shifter's input needs VIH 2.0 V, which the NMOS Z80's VOH min of 2.4 V meets. A
   translator powered at 5 V (CMOS) would need 0.7 × 5 V = 3.5 V - more than the Z80 guarantees.

## B8 - Schematics and datasheets

1. `+5V ── 300 Ω ── ▷| ── GND`: the LED's bar (cathode, the shorter leg, the flat side of the
   case) faces GND.
2. a) Opposite pin 1 is pin 14; opposite pin 3 is pin 12 (in an n-pin DIP, opposite of p is
   n + 1 - p). b) Pin 20 = VCC (top right), pin 10 = GND (bottom left): diagonal corners.
3. a) The board drives from A (RP) to B (CPC): `/OE = L`, `DIR = H`.
   b) `/OE = H`: both sides isolated, whatever DIR is. `/OE` decides.
   c) DIR = NOR(/RD, /DRIVE), /OE = NOR(/RD, DRIVE) - and B2's table row 4 (DIR = 1, /OE = 0) is
   exactly 3a.
4. a) 5 V doesn't destroy it (below 6.5 V), but it's outside the recommended range, so the
   datasheet's timings and levels no longer hold. Not a good idea. b) Absolute maximum: where
   damage starts. Recommended: where the chip works as specified. Between the two: no damage, but no
   guarantee either.
5. a) 5.5 V (recommended input voltage; 6.5 V absolute maximum). b) 2.0 V. c) a few nanoseconds -
   about 6-7 ns maximum at 3.3 V depending on the manufacturer: check your PDF. d) Ioff ("partial
   power-down"): with VCC = 0 the outputs are off and no current flows through the inputs - the
   chip is safe and harmless when unpowered. This is why the board survives either power order.
6. Yes, same net label = same net. On the board: continuity test between the two points, power off
   (B9).

## B9 - Hands on

1. a) In the "V Ω" (COM for black) socket. In the "A" socket the meter is nearly a short: across a
   supply its fuse blows (or the supply/the board is damaged). b) About 1.5-1.6 V; reversed, the
   same with a minus sign - no harm, the meter just shows the direction.
2. a) Within the printed tolerance (gold band = 5 %, brown = 1 %). b) With the cable connected,
   the beeper would also find paths through the circuit - and the meter's test current flows into
   the computer.
3. a) About 5 V (4.75-5.25 V is normal). b) About 2.5 V: the meter averages a fast square wave that
   is high half the time. Around 2.5 V means "there is a clock"; 0 V or 5 V would mean it's stuck.
4. a) With 5 V, 1 kΩ and an LED dropping about 2 V: (5 - 2) / 1000 = about 3 mA. b) U across the
   resistor / 1 kΩ. c) They should agree within a few percent (meter and resistor tolerance).
5. a) Free: 3.3 V. On GND: 0 V. b) 0.33 mA. c) The resistor limits the current to a tiny value -
   that is exactly what a pull-up is for: a weak default that any driver can override.
6. a) Damage grows with time (heat), and unplugging takes a second. Thinking can take minutes.
   b) Section 3 (unpowered inputs): measure the supply and the signals on the board while the CPC
   is on and the board is still off - which pins already see voltage?

## B10 - Assembly

(Checked in the emulator. Cycle and line numbers at the start of each monitor line may differ
from run to run - the program starts at a slightly different moment.)

1. 1. The same bytes: `A9 05 18 69 03 8D 00 06`, then `00` for `BRK`.
   2. A goes 5, 5, 8, 8; `$0600` = `08`.
   3. `LDA #`, `CLC`, `ADC #`: 2 cycles each; `STA $0600`: **4** - three bytes to read (opcode +
      two address bytes) and one to write.
   4. Just after the `BRK` (PC = `$2E09`): the script switched on "stop at BRK".
2. 1./2. `$FF + $01`: A = `$00`, **Z** and **C** set: the result is 0 and a carry went out - 256
      doesn't fit in 8 bits.
   3. A = `$80`, **N** and **V** set. As signed: 127 + 1 = -128 - a positive plus a positive gave a
      negative. V says "the signed result is wrong".
   4. A = `$FE` (-2); C is **clear**: a borrow was needed (5 < 7). N is set.
   5. Only the arithmetic instructions (`ADC`, `SBC`), `BIT`, `CLV` and `PLP` change V; loads and
      `SEC` don't. A flag keeps its old value until an instruction that sets it - test a flag right
      after the instruction you care about.
3. 1. `00 01 02 ... 0F`.
   2. 15 times (16 rounds, the last one falls through). `F7` = -9: from `$2E0B` (the address
      after the BNE) back to `$2E02`, the `TXA` at `loop`.
   3. For example:

      ```
      start:  ldx     #15
      loop:   txa
              sta     $0600,x
              dex
              bpl     loop          ; until X goes below 0 (BNE would skip X = 0)
              brk
      ```

      (With `BNE` the loop stops *before* writing at X = 0 - a classic off-by-one.)
   4. 256 bytes, `$0600-$06FF` = `00 ... FF`; `$0700` unchanged. X counts to `$FF`, `INX` wraps to
      `$00` (B4), only then is X = 0 and `BNE` falls through.
4. 1. Green border: `lda #$C4` (or `$C6`, `$C8` ...) before `sta COLOR4`.
   2. ATASCII `$20-$5F` are screen codes `$00-$3F` (subtract `$20`); ANTIC's character set is in a
      different order than ATASCII.
   3. `M 58` starts `40 BC`: the screen is at `$BC40` (on a 64 KB XL with BASIC off). `MS BC40`
      shows the text.
   4. An endless loop: the program never ends, so the screen stays as it is. Without it the CPU
      would run into the bytes after it - the text data - and execute them as instructions.
5. 1. `19C0`.
   2. `0100`: the `ADC num2+1` for the high bytes adds the carry from the low bytes' `ADC`.
   3. `STACK` shows `01FA: 20 2E` = `$2E20`, little-endian. `JSR` pushes the address of its own
      last byte; `RTS` pulls it and adds 1 - that's the 6502's way.
   4. After four `LSR`: `$01`; after `AND #$0F` (on the copy pulled from the stack): `$09`.
   5. No change - the carry happens to be clear when the program starts (`SHOW` at `start`:
      no `C`). The bug is invisible until the program is called from somewhere that leaves C
      set; then every result is 1 too big. Bugs that "work" are the most expensive ones.
6. ```
   start:  lda     #23
           asl                     ; x2
           sta     $0601
           asl                     ; x4
           asl                     ; x8
           clc
           adc     $0601           ; x8 + x2
           sta     $0600
           brk
   ```

   With 30 the result is 300: A = `$2C` (300 - 256 = 44) and **C is set** after the `ADC` - the
   flag tells you the result didn't fit. (With bigger numbers an `ASL` can already shift a 1 out
   into C.)

Check questions: 1. `#$10` loads the number 16; `$10` loads the byte at address `$10`. 2. Z (was
it zero / equal), C (carry, unsigned overflow, borrow), N (bit 7, negative). 3. The return address
minus 1, two bytes, high byte pushed first (so it lies little-endian in memory); `RTS` pulls it, adds
1 and jumps there. 4. `ADC` always adds C. If C is left over from earlier code, the sum is 1 too big
- sometimes.

## B11 - The logic analyser

1. a) Your firmware's numbers. The wiki's (original Pico): with 8 / 16 / 24 channels up to
   98,303 / 49,151 / 24,576 samples before and 131,069 / 65,533 / 32,765 after the trigger, at up
   to 100 MS/s. A Pico 2 with release 6 should offer more of both. b) recording time = samples /
   rate. With the wiki's 32,765 at 100 MS/s: 327.65 µs; at 1 MS/s: 32.8 ms.
2. a) 41.7 ns, 10 ns, 5 ns, 2.5 ns.
   b) 6, 25, 50 and 100 samples per 250 ns.
   c) "At all" (at least 4 samples, section 2): 100, 200 and 400 MS/s - at 24 MS/s a 40 ns gap
      is less than one sample and can vanish. Within 10 % (± 4 ns): only 400 MS/s (± 2.5 ns);
      200 MS/s gives ± 5 ns = 12.5 %, 100 MS/s ± 10 ns = 25 %.
   d) 400 MS/s: **always** - 3 ns is more than one period (2.5 ns), so a sample always falls
      between the two edges. 200 MS/s: sometimes (in about 3 of 5 cases), 100 MS/s: about 3 in 10,
      24 MS/s: about 7 in 100. "Sometimes" means: repeat the capture before you believe an order.
3. a) One bit: 1 / 9600 s = 104.17 µs. Start bit's fall to stop bit's rise: start + 8 data bits
      = 9 bits = 937.5 µs (the last data bit of `U` is 0, so the line rises only at the stop bit).
      The square wave: one period = 2 bits = 208.3 µs, so **4800 Hz**.
   b) Within one sample period (1 µs at 1 MS/s) plus the adapter's baud-rate error (usually
      under 1-2 %).
   c) `$41` = `%01000001`, lowest bit first: 1,0,0,0,0,0,1,0. The line: idle 1, start 0, then
      1, 0, 0, 0, 0, 0, 1, 0, stop 1.
   d) At 4800 the decoder expects bits twice as long. It samples in the wrong places and shows
      wrong characters or a framing error (no 1 where it expects the stop bit). A wrong baud rate
      is the most common cause of garbage on a serial line.
4. a) The memory lasts 100 times shorter. With the wiki's 32,765 samples (24 channels) that is
   327 µs - not even a third of the byte. With 8 channels (131,069 samples) it just fits (1.31 ms).
   b) 50 kS/s: 20 µs per sample, about 5 samples per bit - the decoder usually still works, but
   each edge is only known to ± 20 µs. Below about 4 samples per bit (about 38 kS/s) decoding
   becomes unreliable; at 2 per bit it fails.
   c) Either it records at once, whatever is on the line at that moment (here: an idle 1), or it
   waits forever for an edge that never comes. Both say "the trigger, not the signal, is wrong" -
   check the trigger channel first.
5. With pre-trigger samples you see the idle line (1) before the start bit. It matters most when
   you look for a *cause*: what happened just before the error, the glitch or the crash.
6. a) Not fine: the Z80 guarantees at least 2.4 V for a 1 (B7). 2.1 V means something pulls the
   line down - a second driver, too much load, or nobody drives it at all. The analyser's input
   (switch on 3V3: a 1 from about 1.9 V) still reads 1, but only just; another chip may not. The analyser can't show
   this - only the multimeter or a scope can.
   b) Without the common ground the inputs are measured against nothing defined, and the 5 V
   signals look for a way back to their ground - through the analyser's inputs and protection
   diodes.
   c) Crosstalk on a long wire next to a busy signal, a missing or long ground wire, a slow edge
   crossing the threshold twice, or the analyser's own trigger/rate setting (a sample right on
   an edge can show 0, 1, 0). Real glitches exist too - but check the wiring first.
   d) Every path through a shifter chip has a delay (a few ns). Four channels on the same chip
   are delayed by about the same amount, so the *order* of their edges stays true. Spread over
   different chips, the analyser could show a few ns of difference that isn't in the circuit -
   exactly the size of what stage 5 wants to measure.
   e) 1. The voltage switch: on L (EXT) with nothing on VREF every channel reads 0 - move it to
   C (3V3). 2. The pin: is the wire on the header row `1` (not on the Pico's own pins), and is
   the other end on the 3V3 row? 3. The software: the right channel, and a trigger that can fire
   (a "rising" trigger on a line that never goes high waits for ever).
