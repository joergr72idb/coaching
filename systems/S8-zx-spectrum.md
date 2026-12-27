# S8: The ZX Spectrum - a whole computer in one chip and a rubber keyboard

The Spectrum was cheap, small and full of tricks to save parts. Its keyboard was rubber, its sound a
single bit and its colours came in blocks of 8 x 8 pixels. Britain loved it anyway: a whole
generation of British game programmers started on it. This lesson shows what Sinclair left out, and
how clever the rest is.

Answers in `notes/S8.md`, solutions in `systems/answers.md`, section S8.

## 1. The machine

- **Sinclair Research**, UK, the same firm as the QL (S5). The **ZX Spectrum** came out in **April
  1982**: 16 KB for £125, 48 KB for £175 - a fraction of the price of an Apple II.
- Hardware by Richard Altwasser, the BASIC in ROM by Steve Vickers (with Nine Tiles). "ZX" had
  already named the ZX80 and ZX81, black-and-white; "Spectrum" announced colour.
- Several million were sold. It was built under licence in the USA (Timex) and copied without one
  in Eastern Europe and the Soviet Union.
- Amstrad (S3) bought Sinclair's computers in 1986 and built Spectrums with a real keyboard and a
  tape or disk drive built in.

## 2. Inside

| Part | ZX Spectrum 48K |
|---|---|
| CPU | Zilog **Z80A**, 3.5 MHz (the same family as the CPC's, S3) |
| RAM | 16 or 48 KB |
| ROM | 16 KB: Sinclair BASIC and the tape routines |
| The **ULA** | one custom chip (Ferranti) for almost everything else: the screen, the keyboard, the sound, the tape |
| Video | 256 x 192 pixels; **15 colours** (8 colours, 7 of them also in BRIGHT) in blocks of 8 x 8 |
| Sound | a **beeper**: one bit to a small speaker, switched by the CPU |
| Storage | a normal **cassette recorder**; later the Microdrive (the same tape loops as the QL's) |
| Ports | the edge connector at the back (the whole bus: cards plug in here), TV, EAR and MIC for the tape |

There are only a handful of chips: the CPU, the ULA, the ROM and the RAMs. The ULA and the CPU share
the first 16 KB of RAM: when both want it, the CPU waits (*contended memory*).

## 3. The memory map

```
    0-16383    ROM, 16 KB: BASIC
16384-22527    the screen: 6144 bytes of pixels
22528-23295    the colours: 768 attribute bytes, one per 8 x 8 block
23296-23551    the printer buffer
23552-23733    system variables
23734-...      channel information, then the BASIC program (PROG = 23755)
  ...-65367    variables, workspace, the stack; RAMTOP = 65367
65368-65535    the user-defined graphics (UDG)
```

The Spectrum's manual gives the addresses in decimal, and so does everyone who programs it in
BASIC: `PEEK` and `POKE` take decimal numbers.

## 4. What makes it special

**Keywords on the keys.** You don't spell `PRINT`: at the start of a line the cursor shows **K**
(keyword mode), and the P key *is* `PRINT`. Every key has up to five meanings, printed on and
around it. After the keyword the cursor turns to **L** (letters). `PEEK` needs the *extended* mode:
CAPS SHIFT and SYMBOL SHIFT together give an **E** cursor, then O. A word is stored as one byte,
a *token*.

**Attributes.** Each 8 x 8 block has one byte for its colours:

```
bit   7      6        5 4 3         2 1 0
    FLASH  BRIGHT  PAPER (0-7)    INK (0-7)       0 black 1 blue 2 red 3 magenta
                                                  4 green 5 cyan 6 yellow 7 white
```

One block can only have two colours. A yellow sprite crossing a red one changes the colour of the
whole block: **colour clash**, the Spectrum's trademark.

**The screen in thirds.** The pixel bytes are not stored line after line: the screen is cut into
three thirds, and in each one the first rows of all eight character rows come first, then their
second rows. Loading a picture from tape shows it: the image builds up in stripes.

## 5. On the network

There is no FujiNet for the Spectrum. Its network card is the **Spectranet** (Dylan Smith, around 2010):
an Ethernet board on the edge connector with a W5100 chip that does TCP/IP itself, its own flash ROM
and RAM, and a menu on the NMI button. When the Spectrum calls it, the card swaps its own memory
into the bottom of the address space, where the ROM is. Programs use **sockets** (`socket`,
`connect`, `recv`) as on Linux. A layer that offers the FujiNet calls
(`network_open`, `network_read`) on top, so programs written for FujiNet run here too, is
[fujinet-network-zx-spectrum](https://github.com/joergr72idb/fujinet-network-zx-spectrum).
The ZX kit (`development-kit-zx-spectrum-and-spectranet`, public) builds the z88dk C compiler and
the Fuse emulator with an emulated Spectranet. In Fuse its sockets are the PC's own.

## 6. Try it

```sh
tools/machine.sh zx
```

A 48K Spectrum with the Spectranet starts in BASIC; at the top the Spectranet shows its version and
IP address. On the PC keyboard **Shift** is CAPS SHIFT, **Ctrl** (or Alt) is SYMBOL SHIFT,
Backspace deletes. Watch the cursor (K, L, E) and type:

| What you see | What you press |
|---|---|
| `CLS` | V, Enter |
| `PRINT 6*7` | P, then `6`, Ctrl+B (`*`), `7`, Enter |
| `PRINT PEEK 22528` | P, Shift+Ctrl (cursor E), O, then `22528`, Enter |
| `PRINT PEEK 23635+256*PEEK 23636` | the same way: PEEK is always E, then O |
| `POKE 22528,178` | O, then `22528`, Ctrl+N (`,`), `178`, Enter |
| `10 PRINT "hi"` | `10`, P, Ctrl+P (`"`), `hi`, Ctrl+P, Enter |
| `RUN` | R, Enter |

A wrong key in K mode gives a whole word: Backspace takes it back.

## Exercises

1. **The screen.** 256 x 192 pixels at 1 bit each: how many bytes? Plus 32 x 24 attribute bytes: how
   much is the whole screen? Compare with the C64's bitmap (8000 bytes + 1000 colours) and the
   memory map.
2. **An attribute.** `PEEK 22528` gives 56 on a fresh Spectrum. Split 56 into its bits: which ink,
   paper, bright, flash?
3. **A POKE.** Before you try it: what does `POKE 22528,178` do to the top left corner? Write 178 in
   binary first.
4. **PROG.** `PEEK 23635+256*PEEK 23636` reads a system variable of two bytes. What is it, and why
   is the second byte multiplied by 256? In which order are the two bytes stored? (Compare the Z80
   with the 68000 in S6.)
5. **The UDGs.** RAMTOP is 65367, the UDGs start at 65368. How many bytes do they have, and how many
   characters of 8 x 8 pixels is that?

## Questions

- What does the ULA do, and why did one chip instead of many make the Spectrum cheap?
- Why does a single attribute byte per 8 x 8 block cause colour clash?
- How does a key become a keyword, and what is stored in memory: the word or a token?
- How does the Spectranet differ from a FujiNet?
