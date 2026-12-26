# B10: Assembly - your first 6502 programs, step by step in the debugger

In B5 you ran a program **by hand**: four instructions, a table, a pencil. Now the computer does
it, and you watch: an emulated Atari XL runs your program, stops at the first instruction, and
lets you go one step at a time - with every register and flag visible. Then you write to the
screen, loop, call a subroutine and add 16-bit numbers.

Everything runs on your own PC: no FujiNet, no network, nothing that other projects use.

Answers in `notes/B10.md`, solutions in `answers.md`, section B10.

## 1. The tools

```
asm/first.s  --ca65 (assembler)-->  sandbox/asm/first.xex   (an Atari program file)
                                    sandbox/asm/first.lst   (the listing: your code + its bytes)
             --atari800 (emulator, with its monitor = debugger)-->  stops at "start"
```

`tools/a8.sh` does all of it:

| Command | What it does |
|---|---|
| `tools/a8.sh build asm/first.s` | assemble only; then look at `sandbox/asm/first.lst` |
| `tools/a8.sh mon asm/first.s` | assemble, run, stop at `start`, open the monitor in this terminal |
| `tools/a8.sh mon asm/hex.s puthex` | the same, but stop at the label `puthex` (or a hex address) |
| `tools/a8.sh win asm/first.s` | the same with an Atari window, so you see the screen |
| `tools/a8.sh shot asm/screen.s` | run without a window and save the screen as `sandbox/asm/screen.png` |

(The Atari development kit must be next to this folder: `../development-kit-atari-xl-and-fujinet`.)

## 2. The monitor - the commands you need

| Command | Meaning |
|---|---|
| `G` | execute **one** instruction (step) |
| `O` | step **over** a `JSR`: run the whole subroutine, stop after it |
| `CONT` | continue running (until the next `BRK` or breakpoint) |
| `SHOW` | show the registers |
| `M 0600` | show memory from `$0600` (16 bytes per line; addresses are always hex here) |
| `MS BC40` | the same, with the bytes shown as Atari screen characters |
| `STACK` | show the stack |
| `BPC 2E10` | set a breakpoint: stop when the program reaches `$2E10` |
| `HISTORY` | the last 64 instructions that ran |
| `HEX 200`, `DEC C8`, `BIN 9B` | number conversion (B1!) |
| `SHEX HELLO` | the screen codes of a text |
| `QUIT` | leave the emulator |

A step shows one line:

```
 93 113 A=07 X=FF Y=FF S=FB P=--*----- PC=2E01: A9 FF     LDA #$FF
 |   |  registers .............. flags    the NEXT instruction: address, bytes, mnemonic
 |   cycle within the screen line (114 per line)
 screen line the TV beam is on
```

The flags `P` are eight letters, a `-` where the flag is 0:

| N | V | * | B | D | I | Z | C |
|---|---|---|---|---|---|---|---|
| negative: bit 7 of the result | overflow: signed result wrong | (always 1) | break | decimal mode | interrupts off | zero: result was 0 | carry |

## 3. Assembly language in five minutes

```
label:  lda     #$05            ; comment
        sta     $0600
```

- A **label** names an address. `start` is where the program begins.
- The **mnemonic** (`lda`) is the instruction, three letters.
- The **operand** says what with. `#$05` = the number 5 itself ("immediate");
  `$0600` = the byte **at** address `$0600`. Forgetting the `#` is the most common beginner bug.
- `;` starts a comment.

The instructions used in this lesson (the 6502 has 56):

| Group | Instructions |
|---|---|
| load / store | `LDA LDX LDY` (load A, X, Y) - `STA STX STY` (store) |
| copy between registers | `TAX TXA TAY TYA` |
| count | `INX INY DEX DEY` (+1 / -1), `INC DEC` (memory +1 / -1) |
| arithmetic | `ADC` (add with carry) - `SBC` (subtract with borrow) - `CLC SEC` (carry = 0 / 1) |
| bits (B3) | `AND ORA EOR` - `ASL LSR` (shift left / right) |
| compare | `CMP CPX CPY` (subtract, set flags, keep nothing) |
| branch | `BEQ BNE` (Z = 1 / 0) - `BCS BCC` (C = 1 / 0) - `BMI BPL` (N = 1 / 0) |
| jump | `JMP` - `JSR` (call a subroutine) - `RTS` (return) |
| stack | `PHA` (push A) - `PLA` (pull A) |
| stop | `BRK` |

Addressing modes you'll meet: `#$05` immediate, `$0600` absolute, `$0600,x` absolute + X,
`$58` zero page (the first 256 bytes, faster), `($58),y` indirect: "the address stored at
`$58`/`$59`, plus Y".

Always `CLC` before `ADC` and `SEC` before `SBC`: the 6502 has no add-without-carry.

## Exercise 1 - the B5 program, for real

```sh
cd ~/retro/coaching
tools/a8.sh build asm/first.s
less sandbox/asm/first.lst
tools/a8.sh mon asm/first.s
```

1. **Predict:** in the listing, find the bytes of each instruction. Compare with B5, section 5:
   same bytes?
2. In the monitor: `G` four times, then `M 0600`. Fill in your B5 table again from the screen.
   Was your hand-made table right?
3. The second number on each line counts cycles. How many cycles does each instruction take? Which
   one is slowest, and why could that be (how many bytes does the CPU read or write for it)?
4. `QUIT`, start again, and this time just `CONT`. Where does it stop, and why there?

## Exercise 2 - what the flags say

`tools/a8.sh mon asm/flags.s`, then `G` after `G`.

1. **Predict before each `ADC`/`SBC`:** what will A be, and which of N, V, Z, C will be set?
   Write it down, then step.
2. `$FF + $01`: which flags, and what do they mean together (B4, section 2)?
3. `$7F + $01`: as unsigned 128 is fine - why is V set? (B4, section 3: read it as signed.)
4. `5 - 7` with `SEC` first: A = ? Is C set afterwards? (On the 6502, C after `SBC` means "no
   borrow was needed".)
5. Look at the flags at the `LDA #$05` line: V is still set from an earlier instruction. Which
   instructions change V, which don't? What does that mean for a program that tests V later?

## Exercise 3 - a loop

`tools/a8.sh mon asm/loop.s`

1. **Predict** what `M 0600` will show at the end. Then step through two rounds with `G` and
   `CONT` to the end.
2. How often does `BNE` jump back? Use the byte after `D0` in the listing: `F7` is a **relative**
   jump - as a signed byte (B4), how far back is it?
3. Change the program to write `15, 14 ... 0` (counting down with `DEX`). Hint: `BNE` checks Z, and
   `DEX` sets Z when X reaches 0 - so you might not need `CPX` at all.
4. **Bug hunt:** change `cpx #16` to `cpx #0`. Predict, then run and look at `M 0600` and `M 0700`.
   How many bytes were written, and why?

## Exercise 4 - on the screen

```sh
tools/a8.sh shot asm/screen.s
```

Open `sandbox/asm/screen.png`.

1. Change the two colours. An Atari colour byte is `hue × 16 + brightness`: high nibble = hue
   (0-15), low nibble = brightness (0-14, even values). Make the border green (hue `C`).
2. Write your own name. Find the screen codes with the monitor: `tools/a8.sh mon asm/screen.s`, then
   `SHEX YOURNAME`. Why is `A` `$21` on screen, but `$41` in ATASCII?
3. Stop the program when the text is written: `tools/a8.sh mon asm/screen.s done`, then `M 58`.
   The first two bytes are SAVMSC: where is the screen in memory (little-endian, B3)? Look at it
   with `MS` and that address. Can you find your text?
4. What does `jmp done` at `done:` do, and why is it there? (What would happen at the end without
   it?)

## Exercise 5 - a subroutine and 16-bit maths

```sh
tools/a8.sh shot asm/hex.s
```

1. **Predict** the four hex digits on the screen before you look: `$1987 + $0039` = ?
2. Change the numbers to `$00FF + $0001`. Which instruction carries the 1 into the high byte?
3. `tools/a8.sh mon asm/hex.s puthex` stops at the first call of `puthex`. Type `STACK`. Find the
   return address: which two bytes, in which order (B3)? Why is it one less than the address of
   the instruction after the `JSR`?
4. Step through `puthex` for the first byte (`$19`): what is A after the four `LSR`s, and after
   `AND #$0F`?
5. **The hidden bug:** delete the first `clc` and run it again. Does the result change? Look at
   the flags at `start` (`SHOW`). Why is this bug dangerous even though "it works"?

## Exercise 6 - your own program

Write `sandbox/asm/try/times10.s` (copy `first.s` as a start): it takes a number in A and stores
A × 10 at `$0600` - **without a multiply instruction** (the 6502 has none).

Hint (B3): `ASL` doubles. `x × 10 = x × 8 + x × 2`.

Test with 23: `M 0600` must show `E6` (`DEC E6` in the monitor = 230). What happens with 30, and
how could you tell from the flags?

## Check questions

1. What's the difference between `LDA #$10` and `LDA $10`?
2. Which three flags do you look at most, and what does each say?
3. What does `JSR` put on the stack, and what does `RTS` do with it?
4. Why must you `CLC` before `ADC` - even if "it worked without"?

## If you get stuck

`HISTORY` shows what really ran. "De Re Atari" and the Atari BASIC/OS books in
`../reference/atari/`, and the instruction list on
[6502.org](http://www.6502.org/tutorials/6502opcodes.html). Write down the line that surprised you.
