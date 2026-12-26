# Unit 2: The Atari demo - display list, DLI, VBI, POKEY

The demo in the Atari kit: a rainbow logo, raster bars, a fine scroller, a four-voice POKEY tune,
and the temperature in Celle, which the Atari fetches itself through FujiNet. Unit 1 showed how
to *see* it without a screen; this unit is about how it *works*.

Code: `../development-kit-atari-xl-and-fujinet/samples/demo.c` (130 lines: network + texts) and
`samples/demo.s` (520 lines: everything that moves). Answers go into `notes/02.md`.

## The idea: C prepares, the interrupts play

```
main() in demo.c                         once, at the start
  fetch_temperature()   N1:HTTPS + JSON through FujiNet  -> "3.4"
  fills logo[], panel[], scroll_buf[]    (screen codes, not ASCII)
  demo_start()          in demo.s: display list, DLI vector, VBI, POKEY on
  for (;;) ;            and then: nothing. The CPU just waits.

every frame (50 per second, PAL)
  ANTIC reads the display list           -> what kind of line comes where
  VBI (vertical blank)  scroll, draw the colour tables, play one step of music
  DLI A, DLI B          write one colour per scan line, in time with the beam
```

The main program ends in an endless loop. **Everything you see moving happens in interrupts.**
That's the classic Atari demo pattern, and it works the same in 1983.

## Part 1: the display list (ANTIC's program)

ANTIC, the Atari's video chip, doesn't have a fixed screen. It runs a small program, the
**display list**, that says line by line what to show. From `demo.s`:

```
dlist:  .byte   $70,$70,$F0             ; 24 blank lines, DLI A on the last one
        .byte   $47                     ; mode 7 + LMS
        .word   _logo
        .byte   $07
        .byte   $70,$70,$70,$70,$70     ; 40 lines for the bars
        .byte   $42                     ; mode 2 + LMS
        .word   _panel
        .byte   $02,$02,$02,$02,$02,$02,$82     ; last panel line: DLI B
        .byte   $70,$70,$70,$70
        .byte   $57                     ; mode 7 + LMS + HSCROL
dl_scr: .word   _scroll_buf             ; the VBI moves this along the text
        .byte   $70
        .byte   $41                     ; jump and wait for vertical blank
        .word   dlist
```

How to read one byte:

| Bits | Meaning |
|---|---|
| low 4 bits | the mode: `0` = blank lines, `2` = 40-column text (8 scan lines), `7` = big text (16 scan lines) |
| for mode 0: bits 4-6 | how many blank lines minus 1: `$70` = 8 blank lines |
| `$40` (bit 6) | **LMS**: "load memory scan" - the next two bytes are the address of the line's data |
| `$10` (bit 4) | **HSCROL**: this line can be scrolled sideways by the `HSCROL` register |
| `$80` (bit 7) | **DLI**: at the end of this line, interrupt the CPU |
| `$41` | jump back to the start and wait for the next frame |

## Exercise 1 - count the scan lines (paper)

1. Decode every byte above into "how many scan lines, which mode". Add them up. The comment at
   the top of `demo.s` says 24 + 32 + 40 + 64 + 32 + 16 + 8. Do you get the same?
2. `$F0` = `$80 + $70`. What two things does it say?
3. `demo.s` defines `LINES_A = 72` and `LINES_B = 48`. DLI A fires at the end of the 24 blank
   lines and colours every line until the panel starts. Which lines are those 72? Same for
   DLI B's 48.

## Part 2: DLI and WSYNC - racing the beam

A display list interrupt (DLI) runs while the TV's electron beam draws the screen. `dli_a`
writes **one colour per scan line**:

```
@line:  ldy     pf,x            ; this line's logo colour
        lda     bk,x            ; this line's background colour
        sta     WSYNC           ; wait until the beam reaches the end of the line
        sta     COLBK
        sty     COLPF0
        inx
        cpx     #LINES_A
        bne     @line
```

`WSYNC` ($D40A) is a special address: writing *anything* to it stops the CPU until the current
scan line ends. So the two colour writes happen in the short gap at the left edge, before the next
line is drawn. That gives clean horizontal colour bands: the raster bars and the rainbow logo.

## Exercise 2 - predict, then try

1. **Predict:** what would you see without `sta WSYNC`? (Hint: the loop runs much faster than
   the beam draws a line.)
2. **Try it** in the kit (a real change, undone afterwards):

   ```sh
   cd ~/retro/development-kit-atari-xl-and-fujinet
   # in samples/demo.s, in dli_a, put a ';' before the first "sta WSYNC" in @line
   make build/demo.xex
   make shot XEX=build/demo.xex FRAMES=300 NETSIO_PORT=9996 WEB_PORT=8002
   ```

   Look at `build/shot.png`. Was your prediction right? Then undo the change:
   `git restore samples/demo.s` and `make build/demo.xex` again. `git status` must be clean.

   (Ports 9996/8002 as in unit 1: the live BBS has the defaults.)

## Part 3: the VBI - once per frame

The vertical blank interrupt runs when the beam goes back to the top. `vbi` does four things:

```
vbi:    lda #<dli_a / sta VDSLST ...   ; next frame starts with DLI A again
        lda #0 / sta ATRACT            ; no colour cycling after 9 minutes
        inc frame
        jsr scroll                     ; move the scroller
        jsr bars                       ; draw the colour tables bk/pf for the next frame
        jsr music                      ; one step of the POKEY tune
        jmp XITVBV
```

The **scroller** uses two tricks together:

- `HSCROL` shifts the line by 0-15 colour clocks. Every frame it goes down by 2 - a smooth slide.
- When it passes 0, `and #15` wraps it back into 0-15 (with steps of 2: from -2 to 14), and the **LMS address** in the display list (`dl_scr`)
  moves one character along `scroll_buf`. The display list is changed while it is running.

A mode 7 character is 16 colour clocks wide, so 8 frames move the text by one character.

## Exercise 3 - read the scroller

1. How fast is the scroller in characters per second (PAL, 50 frames/s)?
2. Why does DLI A set `VDSLST` to `dli_b` at its end, and the VBI set it back to `dli_a`?
   What would happen if the VBI didn't?
3. **Change the speed:** in `scroll:`, `sbc #2` becomes `sbc #1`. Predict the new speed, build,
   take two frames 1 s apart from the AVI (unit 1, exercise 2) and measure how far the text
   moved. Then `git restore samples/demo.s`.

## Part 4: POKEY in the VBI

The music runs at 50 steps per second in `music:`. POKEY has four voices; each has a frequency
register `AUDFn` and a control register `AUDCn` (upper 4 bits: distortion, lower 4: volume).
The tune is data: patterns of notes, a bass line, a drum type (kick, snare, hi-hat) per 16th step.

## Exercise 4 - find it in the code

Search `demo.s` for `music:`. Find:

1. Where the tempo is set: how many frames per 16th step? (Look at `tick`.) How many 16th steps
   per second does that make?
2. Which voice plays the drums? A kick writes `$A0` into the upper bits of `AUDC4`, a snare
   `$80`. Which one is a pure tone and which one noise?

You don't need to understand every line. Write down what you found and one question you still
have.

## Check questions

1. Why does `main()` end in `for (;;) ;`, and why is that not a "hang"?
2. What does the CPU do between the end of DLI B and the next VBI?
3. The demo fetches the temperature *before* `demo_start()`. Why would a network call inside the
   VBI be a bad idea? (Think: how long may a VBI take?)
4. Explain the display list to a friend from the Atari-Club in two sentences.

## If you get stuck

**De Re Atari** (German edition, in `../reference/atari/`) explains each part: ANTIC and the
display list from page 12, display list interrupts 48, scrolling 60, sound 134, the VBI 164.
Search with `../reference/_tools/find.sh "display list" atari`. Then write down the line that
stopped making sense.
