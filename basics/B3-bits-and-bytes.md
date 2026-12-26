# B3: Bits and bytes in practice - masks, shifts, byte order, text

B1 showed how numbers are written, B2 how logic works. This lesson puts them together: how a
program picks single bits out of a byte, how numbers bigger than a byte are stored, and how text
becomes bytes. Every example comes from a project in this course.

Answers in `notes/B3.md`, solutions in `answers.md`, section B3.

## 1. Bit numbers

The bits of a byte are numbered from the right, starting at 0:

```
bit:     7   6   5   4   3   2   1   0
value: 128  64  32  16   8   4   2   1
         ^                           ^
     highest bit (MSB)          lowest bit (LSB)
```

"Bit 7 is set" means the byte is 128 or more. Half a byte - 4 bits - is a **nibble**: the high
nibble is bits 7-4, the low nibble bits 3-0 (one hex digit each, B1).

## 2. Masks: working on single bits

A **mask** is a byte that selects bits. The B2 operations, bit by bit:

| Goal | Operation | Example |
|---|---|---|
| **read** a bit (is bit 7 set?) | `x & 0x80` - not 0 = set | the Atari's inverse characters have bit 7 set |
| **clear** bits | `x & mask` with 0 where to clear | `c & 0x7F` clears bit 7 (Atari text: inverse letters to normal) |
| **set** bits | `x \| mask` | `c \| 0x80` makes a character inverse |
| **flip** bits | `x ^ mask` | `x ^ 0xFF` flips all eight |

Rule of thumb: AND with 0 forces 0, OR with 1 forces 1, XOR with 1 flips. AND with 1, OR with 0,
XOR with 0 leave the bit as it is.

## 3. Shifts: moving bits

`x << n` moves the bits n places left (zeros come in on the right), `x >> n` moves them right.

```
0000 0011 << 2  =  0000 1100          << 1 doubles a number, << 2 multiplies by 4
1001 1011 >> 4  =  0000 1001          >> 4 gives the high nibble
```

A real example: a DOS 2 disk stores a 10-bit sector number in two bytes - the high 2 bits in the
lowest bits of byte 125, the low 8 bits in byte 126:

```python
next_sector = ((b[125] & 3) << 8) | b[126]
#               keep 2 bits, move them up 8, put the low byte beside them
```

## 4. Numbers bigger than a byte: byte order

A 16-bit number needs two bytes. In which order are they stored? Both exist:

```
the number $1966 (6502 decimal):

little-endian (low byte first):   66 19      6502 and Z80 CPUs, the ATR header, the M4's ports
big-endian (high byte first):     19 66      most network protocols (MQTT lengths, TCP/IP headers)
```

Neither is "right" - but mixing them up is a classic bug. Always ask: "Which order does this
format use?"

## 5. Text is numbers too

A letter is stored as a number from a table. The common one is **ASCII** (1963):

| Character | Hex | Decimal | Note |
|---|---|---|---|
| `0` - `9` | `30` - `39` | 48 - 57 | digit value = code - `0x30` |
| `A` - `Z` | `41` - `5A` | 65 - 90 | |
| `a` - `z` | `61` - `7A` | 97 - 122 | lower case = upper case + `0x20` (bit 5) |
| space | `20` | 32 | |
| CR (carriage return) | `0D` | 13 | |
| LF (line feed) | `0A` | 10 | |

The 8-bit computers each changed the table a little: the Atari's **ATASCII** ends a line with
`$9B`, the C64's **PETSCII** swaps upper and lower case. That's why the Blues BBS converts text
for each caller (unit 6) and the C64 kit converts FujiNet's answers (unit 13).

## Exercises

**1. Read bits**

a) Is bit 7 set in `$9B`? In `$41`? b) Is bit 0 set (is the number odd)? Check `$9B`, `$40`.
c) Which bits are set in `$C2`? (The MQTT connect flags in unit 11: bit 7 = user name, bit 6 =
password, bit 1 = clean session.)

**2. Masks**

a) `$9B & $7F` = ?   b) `$41 | $80` = ?   c) `$41 ^ $20` = ?  - which letter is that?
d) Write a mask that keeps only the low nibble. And one that keeps only bit 3.

**3. Shifts**

a) `$05 << 4` = ?   b) `$F0 >> 4` = ?   c) In the DOS 2 example, byte 125 is `$09` and byte 126
is `$2C`. Which sector comes next?

**4. Byte order**

a) Write 1987 (`$07C3`) little-endian and big-endian.
b) The ATR header of an Atari disk image starts with `96 02 80 16`. The first two bytes are one 16-bit value,
   little-endian. Which?
c) An MQTT topic length is sent as `00 07` (unit 11). Big- or little-endian? How long is the topic?

**5. Text**

a) Write `CPC` as three hex bytes. b) What is `48 65 6C 6C 6F` as text?
c) How do you turn the character `7` into the number 7 in a program? And a lower case letter
   into upper case, with one bit operation?
d) A PC sends the line end `0D 0A`. An Atari would expect `9B`. What does the Atari show if it
   gets `0D 0A` instead?

**6. Look at a real file**

```sh
xxd -l 64 ../retro-game-battle/disk-images/atari/rgb.atr
```

`xxd` shows the offset (where in the file) on the left, the bytes in hex in the middle, and the
same bytes as ASCII on the right - unprintable ones as `.`.

a) Find the four header bytes from 4b.
b) The header is 16 bytes long. At which offset does the disk's first sector begin? Which line
   is that?
c) This sector is machine code (the boot loader), not text. How can you tell from the right-hand
   column? Then try `xxd -s 46096 -l 48` on the same file: what changes on the right, and why?
