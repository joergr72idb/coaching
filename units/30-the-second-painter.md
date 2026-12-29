# Unit 30: The second painter - who writes into the Amiga's chips?

Your program makes the screen red. The screen is black. There's no mistake in the line, the compiler has no complaint, and the value really
arrives in the chip. Only now and then something red flickers. On most computers that would be a riddle. On the Amiga it's normal: the processor isn't the only one who writes
there. The Retro Workbench's **Chips** panel (since 0.1.14 on the Amiga too) shows what's in the chips and *who wrote it last*. In this unit
you find two bugs with it, and then you program the second painter yourself. Answers go into `notes/30.md`.

**When:** after B4 (hexadecimal), S9 (the Amiga) and unit 25 (the inspector). You need the Amiga kit (v1.11 or newer, with FS-UAE built again
after the update), `../retro-workbench`, and VS Code with the workbench 0.1.14 or newer (`tools/prepare.sh --workbench` fetches them).
Stay in the course folder and in **one** terminal: later exercises use `U`, `KIT` and `am`. Take headphones or turn the sound down.

## Exercise 1 - the patient

```sh
U=$PWD/sandbox/u30
KIT=$(cd ../development-kit-amiga-and-fujinet && pwd)
make -s -C $KIT new DIR=$U NAME=lamp
cat > $U/core/main.c <<'END'
/* The lamp: the whole screen is meant to turn red, with an A (440 Hz) from the loudspeaker. */
#include "retro_platform.h"
#include <exec/memory.h>
#include <proto/exec.h>

#define CHIP(a) (*(volatile unsigned short *)(a))
#define CHIP_LONG(a) (*(volatile unsigned long *)(a))

static const signed char wave[8] = { 0, 90, 127, 90, 0, -90, -127, -90 };
unsigned int turns;

/* noinline: stays a function of its own, so that the inspector can name it */
__attribute__((noinline)) void lamp(unsigned int colour)
{
    CHIP(0xDFF180) = colour;                    /* COLOR00, the background */
    ++turns;
}

__attribute__((noinline)) void tone(signed char *sample)
{
    CHIP_LONG(0xDFF0A0) = (unsigned long)sample;    /* AUD0LC, where the wave is */
    CHIP(0xDFF0A4) = sizeof wave;               /* AUD0LEN, how long it is */
    CHIP(0xDFF0A6) = 1007;                      /* AUD0PER: 3546895 / 8 / 440 */
    CHIP(0xDFF0A8) = 40;                        /* AUD0VOL */
    CHIP(0xDFF096) = 0x8201;                    /* DMACON: sound 0 on */
}

int main(void)
{
    signed char *sample;
    unsigned int start, i;

    rp_init();
    rp_text(2, 2, "THE LAMP IS RED", 15);
    sample = AllocMem(64, MEMF_CHIP | MEMF_CLEAR);
    for (i = 0; i < sizeof wave; ++i)
        sample[i] = wave[i];
    tone(sample);
    for (;;) {
        lamp(0xF00);
        start = rp_clock();
        while (rp_clock() - start < RP_HZ / 10)
            ;
    }
}
END
cat > $U/retroworkbench.json <<END
{ "retroworkbench": "0.1", "name": "The lamp", "machines": { "amiga": {
  "dir": "platforms/amiga", "build": "make DEV=$KIT", "program": "platforms/amiga/build/lamp" } } }
END
mkdir -p $U/.vscode
echo '{ "retroWorkbench.kitFolders": ["../../.."] }' > $U/.vscode/settings.json
make -s -C $U/platforms/amiga DEV=$KIT && ls -l $U/platforms/amiga/build/lamp
```

Read `main.c` before you start anything. How often per second does it write the red? What will you see and hear? Write it down.
Why does the wave have to go into memory from `MEMF_CHIP`? (S9 has the answer.)

## Exercise 2 - look, then ask

Open `sandbox/u30` in VS Code with the workbench, trust the folder, open the Amiga's **inspector** and press **Start emulator**. It takes about 15
seconds until the text is there.

1. What do you see? Watch the red for a while: where does a flash begin, where does it end, and is it always the same height?
2. In **Chips**, press **Refresh**. Find `COLOR00` in the group *Denise*. Which value is in it, and who wrote it last, in which line of the picture? Hold
   the mouse over the line: how often has it been written? Refresh again after about five seconds. How many writes per second is that, and how many of them can be yours?
3. A chip register like `COLOR00` can only be written on an Amiga. What could a program do that wants to know its own background colour? And
   how can the panel know it nevertheless?

## Exercise 3 - caught in the act

1. **Who writes?** beside `COLOR00`. The machine stops. Read the line above the registers: who was it, at which address, which value?
2. Press **Continue** about twelve times and make a tally: copper or `lamp`? What's the ratio, and does it fit your numbers from exercise 2?
3. Write down the picture's line for both of them, from the panel. A PAL picture has 312 lines, counted from the top. Now explain the flashes: from which line to
   which line is the background red, why does each one begin at another height, and why is there a red strip at the very top as well? **Clear** the breakpoint and **Continue**.
4. Finish the sentence: "My program writes the red correctly, but ..."

## Exercise 4 - the second painter's program

The **copper** is a small processor of its own inside Agnus. It has three instructions; two of them are enough here, and each is two words long
(*Amiga Hardware Reference Manual*, PDF p. 27-30):

| Instruction | First word | Second word |
|---|---|---|
| MOVE: write a value into a chip register | the register, as an offset from `$DFF000` | the value |
| WAIT: wait for the beam | picture line (high byte), column (low byte, always odd) | the mask, usually `$FFFE` |

Open the group **Copper list** in the panel (a click on its name).

1. Find the instruction that makes the background black. At which address is it, and which four bytes is it made of? Which byte would you
   have to change for red? Write the address down: you'll need it.
2. Which WAIT stands before it? Convert its first byte to decimal and compare it with the line from exercise 3.
3. What does the last instruction, `$FFFF $FFFE`, wait for? Why is that a good way to say "the end"?
4. Your program didn't write this list. Who did? (The panel shows who set `COP2LC`; `$F80000` and up is the ROM.)

## Exercise 5 - you are the copper's programmer

Close the emulator. Start it again from a **second terminal** in the course folder, so that the first one can talk to it:

```sh
make -s -C ../development-kit-amiga-and-fujinet mcp PROGRAM=$PWD/sandbox/u30/platforms/amiga/build/lamp
```

In the first terminal, when the text is on the screen (if your address from exercise 4 isn't `$FAAC`, take yours plus 2 here):

```sh
am() { python3 tools/mcp_talk.py $KIT/tools/amiga_mcp.py "$@" | sed -n '/^   /p'; }
am read_memory '{"addr": "$FAA8", "length": 16}'
am write_memory '{"addr": "$FAAE", "data": "0F00"}'
```

1. Two bytes, once. What does the screen do now, and how long does it stay like that? Why does one write do here what ten writes a second couldn't?
2. Back to black: write `0000` there. Now a bigger one. The eleven instructions from `$FACC` on are colours that nobody needs here (`COLOR08` to `COLOR18`; the
   last two belong to the mouse pointer).
   In their place comes this. Decode it first, on paper, one instruction per line, and draw what it will show:

   ```
   2805FFFE 0100B201 01800000 6B05FFFE 01800D00 AE05FFFE 01800FC0 F005FFFE 01008201 01800000 FFFFFFFE
   ```

   (`$100` is `BPLCON0`: the program's text is switched on in line 40 and off in line 240, as in the old list. If your list begins elsewhere, move the
   address by the same amount.)
3. Then:

   ```sh
   am write_memory '{"addr": "$FACC", "data": "2805FFFE 0100B201 01800000 6B05FFFE 01800D00 AE05FFFE 01800FC0 F005FFFE 01008201 01800000 FFFFFFFE"}'
   ```

   Was your drawing right? How much work does this picture cost the 68000 per second?
4. Change the list so that it shows *your* flag or a sunset with more steps. What's the smallest distance between two WAITs that you'd dare?
   Why must the lines go up?

Close the emulator with `am quit`.

## Exercise 6 - repair it properly

Changing the copper list in memory was fun, but the operating system built it, and may build it again at any time. The proper way is to
tell the owner of the list. On the Amiga that's the graphics library:

```c
#include <proto/graphics.h>
#include <proto/intuition.h>
#include <intuition/intuitionbase.h>

SetRGB4(&IntuitionBase->FirstScreen->ViewPort, 0, 15, 0, 0);    /* colour 0: red, green, blue, 0 to 15 each */
```

1. Put it into `lamp()` in place of the write to `$DFF180`, with the function's `colour` cut into its three digits. Build in VS Code and start the inspector's emulator.
2. The lamp is red. Who writes `COLOR00` *now*, says the panel? Surprised? What has changed in the copper list?
3. How often would you have to call `lamp()` now?
4. You know this pattern from other machines. On the Atari XL a program writes the colour into `$02C6`, not into the chip at `$D018`. Who copies
   it, and when? What's the common rule?

## Exercise 7 - the second bug

The A is meant to have 440 Hz (a tuning fork, a tuner app, or an "A" from the net). Compare: something's wrong with yours, and it isn't the colour's fault.

1. Look at `AUD0LEN` and `AUD0PER` in the group *Paula*. What does the panel say about the frequency, and about the length?
2. The wave has 8 bytes. What does Paula play after them? (Look at the `AllocMem` line.) Why does it sound just one octave lower and not completely wrong?
3. In which unit does Paula count the length? Look at the register's meaning again, or at the *Hardware Reference Manual*, PDF p. 157. Repair the line in `tone()`, build, and check with the
   panel *and* your ears.
4. Work out `AUD0PER` for the next higher A (880 Hz) with these 8 bytes. The panel warns at small values, "too fast for the DMA" (the limit is about 124). What would you change to play an A of 7040 Hz
   nevertheless?

## Exercise 8 - a real program

Open `../solder-bugs` in VS Code (`tools/prepare.sh` has fetched it for unit 29), build it and start its Amiga inspector.

1. Which function writes the sound registers? Play a little and catch it with **Who writes?** beside `AUD0PER`. For which note, and with which frequency?
2. Look at the colours. Which are written by the program, which by the copper? Did the programmer fall into the trap from exercise 1?
3. The sound registers are written directly by the program, and that works. Why does nobody overwrite *them*? What would happen if a second
   program on this multitasking computer did the same, and how would a well-behaved program avoid it?

## Check questions

1. A value arrives in the chip and still has no effect. What do you ask first, and what second?
2. What are the copper's instructions MOVE and WAIT for? What does it do better than the processor?
3. What's the difference between "the last value in the register" and "the value during the whole picture"?
4. Why was `SetRGB4` the right repair, and the changed list in memory only an experiment?
5. A length can be counted in bytes, words or samples. How do you notice a mix-up, and how do you avoid it?
6. Find an example outside of retro computers where a value that you set by hand is overwritten by somebody else a moment later. (Think of configuration files
   on a server.) Where do you have to change it there?

## If you get stuck

`../retro-workbench/extension/README.md` (search for `Chips`), the Amiga kit's README (`chips`, `write_memory`), and S9 for the machine itself. If the panel says that FS-UAE
has to be built again: `tools/setup-linux.sh fs-uae` in the kit's folder (macOS: `tools/setup-macos.sh fs-uae`), about 5 minutes.
