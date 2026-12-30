# Unit 31: The ninth bit - sprites and the SID on the C64

A firefly flies to the moon. It never gets there: long before the right edge it vanishes and comes back at the left edge. And its chime sounds once, then never again.
The program has no typing mistake and the compiler is happy. Both faults are classics that every C64 programmer of the 1980s met: one is a bit
that lives in another register, the other a key that nobody lets go. The Retro Workbench's **Chips** panel (since 0.1.15 on the C64 too) shows
both, even in the sound chip, whose registers a program can't read. Answers go into `notes/31.md`.

**When:** after B4 (hexadecimal), S2 (the C64) and unit 25 (the inspector). You need the C64 kit (v1.10 or newer, set up), `../retro-workbench`, and VS Code with
the workbench 0.1.15 or newer (`tools/prepare.sh --workbench` fetches them). Stay in the course folder and in **one** terminal: later exercises use `U`,
`KIT` and `c64`. Take headphones or turn the sound down.

## Exercise 1 - the patient

```sh
U=$PWD/sandbox/u31
KIT=$(cd ../development-kit-c64-and-fujinet && pwd)
make -s -C $KIT new DIR=$U NAME=firefly
cat > $U/core/main.c <<'END'
/* The firefly: it flies from the left edge to the right one, over the moon, again and again.
 * A chime, an A (440 Hz), sounds whenever it sets off. */
#include <string.h>
#include "retro_platform.h"

#define POKE(a, v) (*(volatile unsigned char *)(a) = (unsigned char)(v))
#define PEEK(a)    (*(volatile unsigned char *)(a))
#define PICTURES   ((unsigned char *)0xE000)    /* 64 bytes for each sprite */
#define POINTERS   ((unsigned char *)0xCFF8)    /* the screen at $CC00 + 1016 */

static const unsigned char firefly[63] = {
    0x03,0x03,0x00, 0x01,0x86,0x00, 0x00,0x48,0x00, 0x00,0xFC,0x00,
    0x01,0xFE,0x00, 0x19,0xFE,0x60, 0x3D,0xFE,0xF0, 0x7E,0xFD,0xF8,
    0x7F,0x7B,0xF8, 0x3F,0x7B,0xF0, 0x0F,0x7B,0xC0, 0x00,0xFC,0x00,
    0x01,0xFE,0x00, 0x01,0xFE,0x00, 0x01,0xFE,0x00, 0x00,0xFC,0x00,
    0x00,0x78,0x00, 0x00,0x30,0x00, 0x00,0x00,0x00, 0x00,0x00,0x00,
    0x00,0x00,0x00
};
static const unsigned char moon[63] = {
    0x00,0x7E,0x00, 0x01,0xF8,0x00, 0x07,0xE0,0x00, 0x0F,0xE0,0x00,
    0x0F,0xC0,0x00, 0x1F,0x80,0x00, 0x3F,0x80,0x00, 0x3F,0x80,0x00,
    0x3F,0x80,0x00, 0x3F,0x80,0x00, 0x3F,0x80,0x00, 0x3F,0x80,0x00,
    0x3F,0xC0,0x00, 0x3F,0xE0,0x00, 0x3F,0xE0,0x00, 0x1F,0xF8,0x00,
    0x0F,0xFE,0x10, 0x0F,0xFF,0xF0, 0x07,0xFF,0xE0, 0x01,0xFF,0x80,
    0x00,0x7E,0x00
};
unsigned int flights;

void setup(void)
{
    memcpy(PICTURES, firefly, 63);
    memcpy(PICTURES + 64, moon, 63);
    POINTERS[0] = 128;                  /* $C000 + 128 * 64 = $E000 */
    POINTERS[1] = 129;
    POKE(0xD001, 108);                  /* the firefly's height */
    POKE(0xD027, 13);                   /* light green */
    POKE(0xD002, 300 - 256);            /* the moon at 300, 100 */
    POKE(0xD010, 2);
    POKE(0xD003, 100);
    POKE(0xD028, 7);                    /* yellow */
    POKE(0xD015, 3);                    /* both on */
}

void place(unsigned int x)
{
    POKE(0xD000, x);
}

void chime(void)
{
    POKE(0xD400, 0x45);                 /* 7493 = 440 Hz * 16777216 / 985248 */
    POKE(0xD401, 0x1D);
    POKE(0xD405, 0x09);                 /* attack 2 ms, decay 750 ms */
    POKE(0xD406, 0x00);                 /* sustain 0: the tone dies away */
    POKE(0xD418, 0x0F);                 /* full volume */
    POKE(0xD404, 0x11);                 /* triangle, key down */
}

int main(void)
{
    unsigned int x, start;

    rp_init();
    rp_text(2, 2, "THE FIREFLY VISITS THE MOON", 27);
    setup();
    for (;;) {
        ++flights;
        chime();
        for (x = 24; x < 344; x += 2) {
            place(x);
            start = rp_clock();
            while (rp_clock() == start)
                ;
        }
    }
}
END
cat > $U/retroworkbench.json <<END
{ "retroworkbench": "0.1", "name": "The firefly", "machines": { "c64": {
  "dir": "platforms/c64", "build": "make DEV=$KIT", "program": "platforms/c64/firefly.prg" } } }
END
mkdir -p $U/.vscode
echo '{ "retroWorkbench.kitFolders": ["../../.."] }' > $U/.vscode/settings.json
make -s -C $U/platforms/c64 DEV=$KIT && ls -l $U/platforms/c64/firefly.prg
```

Read `main.c` before you start anything (skip the two pictures). A sprite is 24 x 21 dots; the picture's left edge is at x = 24, its right edge at x = 343.

1. How many steps does one flight have, and how long does it take? (`rp_clock` counts 60 times a second.)
2. What will you see, and how often will you hear the chime? Write it down.
3. `place()` gets an `unsigned int`. How many bits has it, and how many does `POKE` pass on?

## Exercise 2 - where is the firefly?

Open `sandbox/u31` in VS Code with the workbench, trust the folder, open the C64's **inspector** and press **Start emulator**.

1. Watch two flights and compare with your prediction. Where does the firefly vanish, and where does it come back?
2. In **Chips**, press **Refresh** a few times and look at the group *Sprites*. Note `SP0X` each time. What's the largest value you can catch? What comes after `$FE`?
3. Now the moon, `SP1X`: its value has three digits. Where's the first one stored? Look at `MSIGX` and at `setup()`.
4. Finish the sentence: "The firefly can't get past 255 because ..."

## Exercise 3 - half a repair, and a whole one

1. The ninth bit is `x >> 8`. Add this line to `place()`, build in VS Code, and start the emulator again:

   ```c
       POKE(0xD010, x >> 8);
   ```

   The firefly flies through. What's wrong *now*? Find the reason in the panel before you read on.
2. `$D010` holds one bit for each of the eight sprites. Whose bits did you overwrite? Repair it so that only the firefly's bit changes. This register can be read, so
   `PEEK` helps.
3. There's a second way without `PEEK`. Which one, and when does it go wrong? (Think of a third sprite that a colleague adds.)
4. Between the two POKEs the firefly has the new low byte and the old ninth bit. At which step does that matter, and what would you see for a moment? How could a
   program avoid it?

## Exercise 4 - the picture behind the number

Close the emulator. Start it from a **second terminal** in the course folder, so that the first one can talk to it:

```sh
make -s -C ../development-kit-c64-and-fujinet mcp PROGRAM=$PWD/sandbox/u31/platforms/c64/firefly.prg
```

In the first terminal, when the firefly flies:

```sh
c64() { python3 tools/mcp_talk.py $KIT/tools/c64_mcp.py "$@" | sed -n '/^   /p'; }
c64 read_memory '{"addr": "$CFF8", "length": 2}'
c64 read_memory '{"addr": "$E000", "length": 63, "bank": "ram"}'
```

1. The first answer is `80 81`: that's where the two pictures are. Work out both addresses: VIC bank `$C000` + number × 64. (A sprite has 63 bytes. Why 64?)
2. Draw the first four rows of the firefly on squared paper: 3 bytes a row, each bit a dot. What do you see?
3. Read `$E000` again without `"bank": "ram"`. Something else! What does the processor see there, and what does the VIC-II see? (S2, section 3)
4. Two bytes, and the moon is four times as big. How much more memory does the bigger picture need?

   ```sh
   c64 write_memory '{"addr": "$D01D", "data": "02"}' write_memory '{"addr": "$D017", "data": "02"}'
   ```
5. Draw something of your own and write its 63 bytes to `$E000` (with `"bank": "ram"`). It flies at once. Which part of the program moves it, and which part draws it?

Close the emulator with `c64 quit`.

## Exercise 5 - the key that nobody lets go

A voice of the SID is like a key on a piano. Bit 0 of its control register, the **gate**, says whether the key is down. When the bit goes **from 0 to 1**, the tone starts: it rises
(*attack*), falls (*decay*) to a level (*sustain*) and stays there; when the bit goes to 0, it dies away (*release*).

1. Start the inspector's emulator. You hear one chime, at the first flight. What do `FREQ1`, `ATDCY1`, `SUREL1` and `VCREG1` in the group *SID* say, in your own words?
2. Is `chime()` called at all for the second flight? Prove it: **Who writes?** beside `VCREG1`, then **Continue** a few times. Which value is written, and which one was there before?
   **Clear** the breakpoint and **Continue**.
3. Finish the sentence: "The program presses the key every time, but ..."
4. Repair it with one line in `chime()`. In which place? Build, listen: a chime for every flight.

## Exercise 6 - play it yourself

1. In the inspector: **Who writes?** beside `FREQ1` (it watches both bytes). At the stop the low byte has just been written. **Step** once: now A holds the high byte, `$1D`. **Set** A to `$3A`, **Clear**, **Continue**.
   How does this chime sound, and the next one? What does `FREQ1` say each time?
2. The value for a tone is its frequency × 16777216 / 985248. Check the program's 7493, then work out the A an octave higher. Why isn't your result exactly `$3A45`?
3. 985248 Hz is the clock of a European (PAL) C64. An American one runs at 1022727 Hz. What frequency does our A have over there? Is it a semitone (about 6 %) off?
4. Two more voices. A voice has seven bytes: frequency (low, high), pulse width (low, high), control, attack/decay, sustain/release. Decode this first, on paper; it's for voices 2 and 3, from `$D407` on:

   ```
   E0 24 00 08 41 00 6A   DA 2B 00 00 21 00 6A
   ```

   Then start the emulator from the second terminal as in exercise 4. First only the first line; listen; then the second:

   ```sh
   c64 write_memory '{"addr": "$D407", "data": "E0 24 00 08 41 00 6A DA 2B 00 00 21 00 6A"}'
   c64 write_memory '{"addr": "$D40B", "data": "40"}' write_memory '{"addr": "$D412", "data": "20"}'
   ```

   What does the second line do? How long does it take until it's quiet? Which digit decides that? Finish with `c64 quit`.

## Exercise 7 - a question the SID doesn't answer

Night falls: the chime is meant to be a little quieter with every flight. Move the line with `0xD418` from `chime()` to the end of `setup()`, and add this after `chime();` in `main()`:

```c
        POKE(0xD418, PEEK(0xD418) - 1);     /* a little quieter every time */
```

1. What do you expect after three flights? Build, listen, and look at `SIGVOL` in the panel. What happened?
2. The SID's registers `$D400` to `$D418` can only be written. A program that reads one gets the last byte that was written to *any* of them, and only for a short time (the first SID, the 6581, forgets it within milliseconds, the later 8580 in less than a second). Which byte was that here? Work it out: does it fit the panel's value?
3. The bug depends on time: what would the same line do a second later? (Reading gives 0 then. What's 0 - 1 in a byte?)
4. Repair it: the program has to remember the volume itself. Write it, with a stop at 0. Programmers call such a copy a **shadow register**.
5. In exercise 3 you could read `$D010`. Before you write `PEEK(x) | 1` for a chip: what do you look up first?

## Exercise 8 - do they touch?

1. Look at `SPSPCL` in *Sprites* after the firefly has crossed the moon. Which sprites? Does it go back to `none` afterwards? Why not? (Hold the mouse over the line.)
2. Build this in: the firefly is white (colour 1) as long as it touches the moon, and light green (13) otherwise. One line in `main()` after `place(x)` is enough. How often per step may you read `$D01E`?
3. Look closely at when it turns white: at the first dot of the *frame* around the picture or of the *picture*? How would you find out?
4. Open `../solder-bugs`, build it and start its C64 inspector. Which sprites are on? So how do the bugs move, and why did the programmer do without the C64's best feature? (The game runs on nine machines.)
5. `rp_tone` in Solder Bugs' `platforms/c64/platform.c` changes the note without letting go of the key. Why does that work there, and not in our chime? (Compare the sustain.)

## Check questions

1. Which registers do you need to put sprite 5 at x = 300, y = 80? Which values?
2. "I wrote the value and it's correct." Which *other* values in the same register could you have changed?
3. What's the difference between "the gate is 1" and "the gate goes from 0 to 1"? Find an example outside of the computer.
4. Why does a program need a shadow register, and what goes wrong when two parts of a program each have their own?
5. How can the panel show registers that no C64 program can read? What would you do on a real C64 without an emulator?
6. Find something today that you can set but not read back. (Think of passwords, or a TV's infrared remote.) How do people deal with that?

## If you get stuck

`../retro-workbench/extension/README.md` (search for `Chips`), the C64 kit's README (`chips`, `set_register`), and the *Commodore 64 Programmer's Reference Guide*: sprite positions PDF p. 157-164, sound p. 206-222, the SID's registers p. 484-490.
