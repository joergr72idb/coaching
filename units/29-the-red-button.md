# Unit 29: The red button - inside a program without its source

In 1987 there was a small board for the back of the Atari XL: Bernhard Engl's **Turbo-Freezer XL**. You were playing, you
pressed its red button, and the game stood still. You could save it at exactly this point and go on from there tomorrow. Or you
opened its debugger, looked around in the frozen game, changed it, and played on: with more lives, or without the collision that
kills you. The Retro Workbench has had such a tool since version 0.1.11: the **Investigator**. In unit 25 you had the source and
the names. Here you have neither: only a finished program, and what you see on the screen. Answers go into `notes/29.md`.

**When:** after B4 (bytes, two's complement), B10 (registers, single step) and unit 25. You need the Atari XL kit (v1.13 or newer)
set up, `../solder-bugs`, `../retro-workbench`, and VS Code with the workbench 0.1.13 or newer
(`tools/prepare.sh --workbench` fetches all of them). Stay in the course folder and in **one** terminal: later exercises use `U`, `xl` and
`dump`.

| | Turbo-Freezer XL, 1987 | Investigator |
|---|---|---|
| stop the program | the red button | **Pause**, or a breakpoint |
| save this moment and come back | `S` (disk, tape), `R` (RAM disk) | **Freeze**, **Restore** |
| look at the code | `L` and an address | the code in **Program** |
| change memory | `C100<0A` puts `$0A` into `$0100` | **Change** |
| go on at another place | `G` and an address | **Go here** |
| find where a value is kept | - | **New search**, **Search on** |
| who writes there? | - | **Who writes?**, or a breakpoint `write:$3A87` |

(Left column: the manual of the *Turbo-Freezer XL*, © 1987 Bernhard Engl, ABBUC reprint of 2004, pages 6 and 11. According to page 10 its
debugger can't look into the OS ROM.)

## Exercise 1 - the patient

The patient is our own shooter, **Solder Bugs**: bugs fall onto the workbench, and each one that gets through costs a life. Its source is
public. For this unit you **don't look at it** until the end.

```sh
U=$PWD/sandbox/u29
mkdir -p $U
make -s -C ../solder-bugs/platforms/atari-xl SCORES=
cp ../solder-bugs/platforms/atari-xl/bugs.xex $U/PATIENT.XEX
ls -l $U
```

One file, about 7000 bytes, no names in it. The top line of the game says `SCORE 00000   LEVEL 1  LIVES 3`. Before you search: how
would *you* keep these three values in memory? For each one write down how many bytes you'd take, and which number is in there
at the start. Keep the page. Two of the three will surprise you.

## Exercise 2 - as in 1987

The Freezer had no search. If you wanted the lives, you compared: a picture of the memory with three lives, one with two, and then you
looked for places that had fitted both times. That's what you do now. First a few helpers:

```sh
cat > $U/find.py <<'END'
# python3 find.py DUMP=VALUE DUMP=VALUE ...    the places that had each value at its time
import re, sys
places = None
for arg in sys.argv[1:]:
    name, value = arg.split('=')
    now = set()
    for addr, row in re.findall(r'([0-9A-F]{4})  ((?:[0-9a-f]{2} ){15}[0-9a-f]{2})', open(name).read()):
        for i, byte in enumerate(row.split()):
            if int(byte, 16) == int(value):
                now.add(int(addr, 16) + i)
    places = now if places is None else places & now
    print(arg.split('/')[-1], '->', len(places), 'places')
print(' '.join('$%04X' % a for a in sorted(places)[:20]))
END
xl() { python3 tools/mcp_talk.py ../development-kit-atari-xl-and-fujinet/tools/xl_mcp.py "$@" | sed -n '/^   /p'; }
dump() { set -- $(for a in 0 1 2 3 4 5 6 7 8 9 A B; do echo read_memory "{\"addr\":\"\$${a}000\",\"length\":4096}"; done); xl screen_text "$@"; }
```

Read `find.py`: which line throws places out, and why does it need at least two pictures? Then start the patient in a **second
terminal**, in the course folder:

```sh
make -s -C ../development-kit-atari-xl-and-fujinet mcp MCP_HIDDEN=1 PROGRAM=$PWD/sandbox/u29/PATIENT.XEX
```

Wait ten seconds, then start the game from the first terminal and take the first picture. Nobody plays: a bug gets through all by itself
after about twelve seconds.

```sh
xl type_text '{"text": " "}' > /dev/null
dump > $U/three.txt; grep -m1 LIVES $U/three.txt
until xl screen_text | grep -q 'LIVES 2'; do sleep 1; done
dump > $U/two.txt; grep -m1 LIVES $U/two.txt
python3 $U/find.py $U/three.txt=3 $U/two.txt=2
xl quit
make -s -C ../development-kit-atari-xl-and-fujinet stop
```

(If the first `grep` doesn't say `LIVES 3`, you were too slow: `quit`, start again.) How many places had a 3? How many are left? Each
picture holds 48 KB: about how many places would hold a 3 if the memory were pure chance? What would you do to choose between the
places that are left?

## Exercise 3 - the same with the Investigator

```sh
cat > $U/retroworkbench.json <<'END'
{ "retroworkbench": "0.1", "name": "The patient", "machines": { "atari-xl": { "program": "PATIENT.XEX" } } }
END
mkdir -p $U/.vscode
echo '{ "retroWorkbench.kitFolders": ["../../.."] }' > $U/.vscode/settings.json
```

Open `sandbox/u29` in VS Code with the workbench, trust the folder, and open the Atari XL's **inspector**. **Start emulator**. The
Investigator is at the bottom. One rule for this whole unit: **first Pause, then look at the screen, then search.** Between
looking and pausing the game goes on.

1. Click into the emulator's window and press the space bar: the game begins. **Pause**. Give the freeze a name, *three lives*, and
   press **Freeze**.
2. The value *is* `3`, 1 byte, **New search**. **Continue**, lose a life, **Pause**, value `2`, **Search on**. Is one of the places
   from exercise 2 there?
3. **Change** beside a place, write `=9` and press **Change**. Look at the screen: what does it say? **Continue**, and wait until the next bug
   gets through. What does it say now, and why not `9`? What have you learned about "the number on the screen" and "the
   variable"?
4. Several places left? If the screen doesn't follow at the next life, it was the wrong one: **Undo**, and try the next.
5. Press **Pause**, then **Restore** beside *three lives*. What does the screen say, and what has happened to your list of changes?

## Exercise 4 - numbers that aren't there

Now the score. You'll have to shoot. Play in the emulator's window with the keys: `A` left, `D` right, space bar fires. Leave the joystick
buttons of the inspector alone until exercise 6. Hit one bug, **Pause**.

1. The screen says `SCORE 00010`. Search for `10`, **2 bytes**. Perhaps only one place is
   left at once. Is that the score? Hit another bug, **Pause**, search on for the new number. What's left?
2. Look at the scores you've seen. Which digit never changes? What would a thrifty programmer store instead? Begin again with that number,
   and search on after each hit. How many hits until one place is left?
3. **Pause**, and change that place to `=9000`. Say what the screen will show after the next hit, then hit a bug. Why two bytes: which is the highest score with one byte, and
   which with two?
4. The level: the screen says `1`. What could be in the memory if it isn't a 1? (You count from 1. A 6502 programmer's tables begin at ...?)
   The level rises after eight hits. If that takes too long, do it in exercise 6: then the game nearly plays itself.
5. Compare with your page from exercise 1. When you don't know at all how a value is stored: how do you search with *unknown*, *went up* and
   *stayed the same*? Write down the steps for an energy bar.

## Exercise 5 - who takes it away?

Nine lives are nice, but they run out. Better: nobody takes any.

1. **Who writes?** beside the lives' place, **Continue**, and let a bug through. The machine stops at one instruction. Which one, and at which
   address? Take the breakpoint away (**Clear**) and **Freeze**: *before the loss*.
2. **First cure.** **Disarm** in front of this instruction. The list of changes shows what was there and what is there now: which instruction is `EA`, and why
   three of them and not one? **Continue** and let some bugs through.
3. **Second cure.** **Pause**, **Restore** *before the loss* (the disarmed instruction is back as well). The instruction is inside a subroutine. Where was it called from? **Step out** stops *behind* the
   call. A `JSR` is three bytes long: which address does it have? Type it into **Program**, **Show**, and **Disarm** the `JSR`.
   But you're already behind the call, and this life is lost. **Continue**.
4. **Third cure: just once.** **Pause**, **Restore** *before the loss*: the machine stands in front of the instruction again. Press **Go here** on the line *below* it, then
   **Continue**. How many lives does this bug cost, and how many the next one? Nothing is in the list of changes. Why not?
5. Compare the cures, with several bugs on the screen. What does the game still do with the first one, and what doesn't it do any more with the second? One of these
   two makes the game *easier* than you wanted. Which, and why? When would you take the third?
6. Step 3 needed the address behind the call. Why not simply press **Go here** there, straight from the middle of the subroutine? (Think of what the `JSR` has put on the
   stack.)
7. The inspector offers no **Disarm** for `RTS`, `JMP` and `PHA`. Choose one and explain what would happen.

## Exercise 6 - fire that never ends

The Atari reports the fire button of joystick 1 at `$D010` (`TRIG0`): `0` means pressed, `1` means not pressed (*Das ATARI
Profibuch*).

1. **Pause**. In **Breakpoints**: `read:$D010`, **Add**. Press **Continue** six times and write down each address where the machine stops. How many
   different places read the button? The Atari's operating system is a ROM from `$C000` up: which of them belong to the game?
2. Two are left. Before you press **Disarm**: a load brings `0` afterwards. What does `0` mean here? Say what will happen. Then **Clear**, **Disarm** the first one,
   **Continue**. Nothing? **Pause**, **Undo**, and try the other one. (One of the two only looks for the *moment* in which the button goes down. Why does it
   never see one now?)
3. Lose all three lives now. The screen says `FIRE OR SPACE: AGAIN`. Try both. What's the program waiting for? What does this tell you about
   side effects of a cheat?
4. **Restore** a freeze with lives in it and put in both changes: permanent fire, and a cure from exercise 5. Now the game nearly plays itself. Try to steer with
   `A` and `D` in the emulator's window, then with the arrow buttons of the inspector (**Keys and joystick**). One of them doesn't work any more,
   although your three bytes have nothing to do with the keyboard. What might the program think?
5. Now is the time for the level from exercise 4. Found it? Set it to `=6` and look at the bugs.
6. In step 1 you could have disarmed the ROM instruction as well: the emulator lets you. On a real Atari with a Turbo-Freezer it's
   impossible. Why?

## Exercise 7 - into the file

All changes were in the emulator's memory. After the next start everything is as before. Close the emulator. For a lasting change the *file* has to change:

```sh
cat > $U/carve.py <<'END'
# python3 carve.py OLD.XEX NEW.XEX "bytes before" "bytes after"
import sys
old, new, was, now = sys.argv[1:]
data, was, now = open(old, 'rb').read(), bytes.fromhex(was), bytes.fromhex(now)
found = data.count(was)
print('found', found, 'time(s), first at', data.find(was))
if found == 1 and len(was) == len(now):
    open(new, 'wb').write(data.replace(was, now))
END
python3 $U/carve.py $U/PATIENT.XEX $U/CURED.XEX "CE 87 3A" "EA EA EA"
cmp -l $U/PATIENT.XEX $U/CURED.XEX
```

(If your instruction from exercise 5 had other bytes, take those.) Why does the script insist that the bytes are there exactly *once*? What
would happen if the new bytes were one shorter? Now the proof. Both versions run for 29 seconds without a player:

```sh
for f in PATIENT CURED; do
  make -s -C ../development-kit-atari-xl-and-fujinet shot PROGRAM=$U/$f.XEX SHOT_MS=38000 KEYS='wait 9000ms; key SPACE' > /dev/null 2>&1
  echo "== $f"; grep LIVES ../development-kit-atari-xl-and-fujinet/build/shot.txt
done
```

Three bytes of 7036. This is how the "trainers" of the 1980s were made, the intros that asked "unlimited lives (Y/N)?".

## Exercise 8 - what you may do, and whom you may believe

1. Solder Bugs is under a free licence, and you had it from us. Which of these is all right, which isn't, and where would you have to ask:
   changing your own bought game at home; giving a changed copy to a friend; putting a **freeze** of a bought game on the web (what's *in* a
   freeze?); looking for a bug in a program your company wrote, whose source is lost?
2. Solder Bugs can send its score to a server on your network, and everybody sees the list. You've just set the score to 90000 with four mouse
   clicks. Can the server notice? Whom can it believe at all? Name something it *could* check. (Unit 10 has a server that doesn't
   leave the counting to the players.)
3. Now open `../solder-bugs/core/main.c`. Find `lives`, `score` and `level`, the function that you disarmed, and the reasons for steps 3 and
   4 of exercise 6. Which of your guesses were right?
4. In the patient, try the breakpoint `write:lives`: the inspector doesn't know the name. Close the emulator, open the folder `../solder-bugs` in VS Code, start its Atari XL inspector and try the same there. Where does the
   machine stop at the start of the game, where when a bug gets through, and what does the code list show now that it couldn't show before? It's the same program, byte for byte. Where do the names come from?
   Compare the time: how long did exercises 2 and 3 take you, and how long this?

## Check questions

1. Why is one picture of the memory not enough to find a value?
2. You search for the number on the screen and find nothing. Name three ways the program could store it.
3. One place is left, you change it, and the screen doesn't follow. Name two explanations.
4. "Who writes?" and `read:$D010`: which question does each of them answer?
5. Why does Disarm turn a load into "load 0", but a `DEC` into `NOP`s?
6. What does a freeze contain, and what doesn't it (think of a disk and of a game over the network)?
7. In unit 25 the breakpoint on a write found a bug. Here it found the lives. What's the same?

## If you get stuck

`../retro-workbench/extension/README.md` (search for `Investigator`), the comments in `../retro-workbench/extension/src/investigate.js` (how searching and
disarming work), and B10 for registers and single steps. A freeze from another build of the game doesn't match your addresses: make a new
one.
