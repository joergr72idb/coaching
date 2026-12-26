# Unit 1: The `make shot` loop

## The problem

The AI has no eyes or ears on the desktop. It can compile an Atari program, but it cannot see
whether the program does the right thing. Before this loop, a person had to look every time and
report back - slow, and the reason the loop exists.

## The solution

The emulator runs without a window and records everything; the recording is checked afterwards.

```
KEYS='wait 300; type 1; joy up 12'      <- what a person would press, with timing
        |
        v
tools/keyscript.py                       <- turns it into atari800's input file:
        |                                   one line per frame (keys, stick, console keys)
        v
atari800 -playback file                  <- SDL "dummy": no window, no sound card,
         -record-video build/shot.avi       but every frame + the sound go into the AVI
         -netsio 9996                       FujiNet-PC alongside, as usual
        |                                   (atari800 quits when the input file ends)
        v
ffmpeg   -> build/shot.png               <- the last frame as a picture the AI can "read"
```

Three points:

- **Frame-exact.** `wait 300` = 300 emulated frames (6 s PAL), not 6 s of wall time. The same
  KEYS give the same run every time - a failure can be reproduced.
- **The AVI holds more than the last frame.** `ffmpeg -ss 14 -i build/shot.avi -frames:v 1 x.png`
  takes a frame at 14 s (used to check that the demo's scroller moves). The audio track was
  measured per second (loudness) - that showed the melody starting after the 4-bar intro.
- **Same idea, four implementations:** C64 through VICE's binary monitor (real time, wall-clock
  timing), CPC through the emulator's command API, Apple II through a small C program on
  FujiNet Go's library. The Makefile target is `make shot` in every kit.

Where to read the code: `../development-kit-atari-xl-and-fujinet/Makefile` (target `shot`) and
`tools/keyscript.py` in the same kit.

## Exercise 1

```sh
cd ../development-kit-atari-xl-and-fujinet
make shot XEX=build/demo.xex FRAMES=300 NETSIO_PORT=9996 WEB_PORT=8002
```

(9996/8002 because the live BBS uses the default ports 9997/8000.) Then open `build/shot.png`.

**Before running it - predict:** what will the picture show at frame 300 (6 s)? Compare with
the picture at frame 1200 (`../development-kit-atari-xl-and-fujinet/docs/demo.png` is a similar
one). Think about what the demo program does in its first seconds.

Write the prediction into `notes/01.md`, then run it.

## Exercise 2 (after 1)

Take three frames out of `build/shot.avi` at 2 s, 4 s and 6 s with ffmpeg and compare them.
What changes between them, what doesn't?

## Check question

Why is "frame-exact" (atari800) better for testing than "wall clock" (VICE on the C64)?
Give one situation where wall-clock timing could make a test fail although the program is fine.
