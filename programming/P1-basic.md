# P1: BASIC - the language in the ROM

Every machine in this course greets you with BASIC: switch on, and a few seconds later you can type
a program. This lesson teaches the BASIC you have already been typing in S1-S8, and then uses it
for the **sample program** that P2 (C) and P3 (assembly) write again: fill the screen four times
and measure how long it takes. At the end of P3 you can compare all three.

Answers in `notes/P1.md`, solutions in `programming/answers.md`, section P1.

## 1. What BASIC is

- **BASIC** ("Beginner's All-purpose Symbolic Instruction Code") was made in **1964** at Dartmouth
  College by John Kemeny and Thomas Kurtz, so that students who weren't scientists could program.
- In the home computers of the 1980s it sat in the **ROM**: no disk needed, no compiler, nothing to
  install. Most machines had a BASIC by **Microsoft** (the C64's BASIC V2, the Apple's Applesoft);
  the Atari's was written by Shepardson Microsystems, the CPC's by Locomotive Software, the
  Spectrum's by Nine Tiles.
- BASIC is **interpreted**: the program stays as text (as tokens) in memory, and the
  interpreter reads and carries out one statement after the other, every time it runs. Easy to
  change and try - and slow, as you'll measure.

## 2. Lines, RUN and LIST

A line with a **number** at the front is stored as part of the program; a line without one runs at
once (*direct mode*):

```
PRINT 6*7                 runs at once: 42
10 PRINT "HELLO"          stored as line 10
20 GOTO 10                stored as line 20
LIST                      shows the program, sorted by line number
RUN                       runs it (BREAK stops it)
NEW                       deletes the program
```

To change a line, type it again with the same number. To delete it, type just the number. Numbers
in steps of 10 leave room for lines in between.

## 3. The language in ten words

| Statement | Does | Example |
|---|---|---|
| `A=5` (`LET`) | stores a number in a variable | `S=PEEK(88)+256*PEEK(89)` |
| `PRINT` | shows numbers and text | `PRINT "TIME ",T` |
| `INPUT` | asks for a number | `INPUT N` |
| `IF ... THEN` | does the rest of the line only if the condition is true | `IF N>10 THEN PRINT "BIG"` |
| `GOTO` | jumps to a line | `GOTO 100` |
| `FOR ... NEXT` | counts a variable from a start to an end | `FOR I=0 TO 959 ... NEXT I` |
| `GOSUB ... RETURN` | calls a subroutine and comes back | `GOSUB 1000` |
| `REM` | a remark, ignored | `REM FILL THE SCREEN` |
| `PEEK(A)` | reads the byte at address A | `PEEK(20)` |
| `POKE A,V` | writes the byte V to address A | `POKE 712,70` |

Several statements fit on one line with `:` between them. In Atari BASIC every number is a
floating-point number of 6 bytes, even a loop counter; text needs `DIM A$(20)` first.

## 4. PEEK and POKE: BASIC touches the memory

`PEEK` and `POKE` are the door from BASIC to the machine (B5): any address, any byte. The sample
program uses four places in the Atari's memory:

| Address | What | |
|---|---|---|
| 88, 89 | SAVMSC: where the text screen starts, low byte first | `PEEK(88)+256*PEEK(89)` |
| 712 | COLOR4: the border colour (16 x hue + brightness) | `POKE 712,70` |
| 19, 20 | the OS clock: 20 counts up every frame (50 times a second on a PAL Atari), 19 counts the overflows of 20 | `POKE 20,0:POKE 19,0` |
| screen + 0 ... 959 | the 40 x 24 characters, as screen codes (`A` = 33, B3) | `POKE S+I,33` |

One tick of the clock is a **jiffy**: 1/50 s on a PAL machine.

## 5. The sample program

`prog/fill.bas`:

```
10 REM FILL THE SCREEN 4 TIMES
20 S=PEEK(88)+256*PEEK(89)
30 POKE 20,0:POKE 19,0
40 FOR P=1 TO 4
50 POKE 712,P*16+6
60 FOR I=0 TO 959
70 POKE S+I,P+32
80 NEXT I
90 NEXT P
100 T=PEEK(19)*256+PEEK(20)
110 PRINT CHR$(125):PRINT T
```

Line 20 finds the screen, line 30 sets the clock to 0. Four passes (line 40): each one gets a new
border colour (50) and writes its letter - A, B, C, D - into all 960 places of the screen (60-80).
Then the clock is read (100), the screen cleared (`CHR$(125)` is the Atari's clear-screen
character) and the time printed: in jiffies.

## 6. Try it

```sh
tools/machine.sh atari
```

Atari BASIC starts (`READY`). Type the program line by line, `LIST` it, then `RUN`. Watch the
screen fill up, letter after letter. Note the number at the end.

Without typing: `tools/a8.sh bas prog/fill.bas 4500` types it into an Atari without a window and
saves the last screen as `sandbox/asm/fill.bas.png` (it takes about 1.5 minutes).

**The same on the C64** (`prog/fill64.bas`, start it with `tools/machine.sh c64`): BASIC V2 has no
`PEEK(88)`: the screen is always at 1024, and it has 25 lines, so 1000 bytes. The screen code of `A`
is 1, the border is at 53280, and the clock is the variable `TI` (it counts 1/60 s, on every C64).

```
10 REM FILL THE SCREEN 4 TIMES
20 S=1024
30 TI$="000000"
40 FOR P=1 TO 4
50 POKE 53280,P
60 FOR I=0 TO 999
70 POKE S+I,P
80 NEXT I
90 NEXT P
100 T=TI
110 PRINT CHR$(147);T
```

## Exercises

1. **Count.** How many `POKE`s does the Atari program make in all? From your time: how long does one
   pass of the inner loop (lines 60-80) take, in milliseconds?
2. **Two bytes.** Why does line 20 read two addresses and multiply one by 256? What would
   `PEEK(88)+PEEK(89)` give?
3. **Inverse.** Predict, then try: line 70 becomes `70 POKE S+I,P+32+128`. What do the letters look
   like? (B3: bit 7 of a screen code.)
4. **Faster BASIC.** Change the program in two ways, one after the other, and measure each:
   a) the inner loop on one line: `60 FOR I=0 TO 959:POKE S+I,P+32:NEXT I` (delete 70 and 80);
   b) back to the original, then `55 C=P+32` and `70 POKE S+I,C`.
   Which helps more, and why?
5. **Atari against C64.** The C64's processor is slower (0.98 MHz against 1.77 MHz), but its BASIC
   fills the screen faster. Convert both times to seconds. What could make Atari BASIC so slow?

## Questions

- What is the difference between a line with a number and one without?
- What does "interpreted" mean, and what does it cost?
- What do `PEEK` and `POKE` do, and why are they dangerous?
- Why does the program measure the time with the OS clock and not with a stopwatch?
