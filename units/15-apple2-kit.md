# Unit 15: The Apple II kit - no colour registers, a ProDOS disk, and a licence

The Apple II kit builds C programs with cc65 for the enhanced //e and tests them in FujiNet Go,
an Apple II emulator with the FujiNet firmware built in (SmartPort). Three things make it
different from the other kits: the Apple II has **no colour registers**, so its demo redraws
everything each frame; programs live on **ProDOS disk images**; and ProDOS itself may **never be
committed**. Answers go into `notes/15.md`.

Kit: `../development-kit-apple2-and-fujinet/` - `CLAUDE.md`, `Makefile`, `samples/demo.c`,
`samples/demo_fx.s`.

## The idea: one emulator with the FujiNet inside

```
Atari kit:  atari800  --- NetSIO --->  FujiNet-PC           two programs
C64 kit:    VICE + bridge --- NetIEC ---> FujiNet-PC        two programs
Apple kit:  FujiNet Go = AppleWin core + FujiNet firmware   one app; SmartPort over SLIP on 127.0.0.1:1985
```

`make shot` here is a small C program (`tools/a2shot.c`) built on FujiNet Go's own library: no
window, it boots a disk straight away, types keys, and saves the screen as text and picture.

## Exercise 1 - build a disk, boot it headless

```sh
cd ~/retro/development-kit-apple2-and-fujinet
make build/demo.po
make shot DISK=build/demo.po FRAMES=900
tail -6 build/shot.txt
```

(Port 1985 is fixed here - the FujiNet CPC's FujiNet-PC uses it too. Don't run both at once.)

1. **Predict first:** the demo fetches the temperature in Celle. Where on the text screen will it
   appear?
2. 900 frames is 15 s at **60** frames per second - not 50 as on the European Atari, C64 and CPC.
   Why? (Where were these machines sold, and what TV standard is that?)
3. `build/shot.fujinet.log` is FujiNet's side. Find the HTTPS request to open-meteo.com in it.

## Part 2: a ProDOS disk, by hand

The Makefile builds the boot disk with `cadius`:

```
cadius CREATEVOLUME build/demo.po DEMO 140KB
cadius ADDFILE build/demo.po /DEMO build/disk/PRODOS#FF0000
cadius ADDFILE build/demo.po /DEMO build/disk/DEMO.SYSTEM#FF2000
(then the two boot blocks are copied into block 0-1 with dd)
```

The name suffix carries the ProDOS file type and load address: `#FF2000` = type `$FF` (SYS),
loaded at `$2000`.

## Exercise 2 - look inside the disk

```sh
opt/cadius/cadius CATALOG build/demo.po
```

1. Which files are on it, with which types? The boot blocks load the file called `PRODOS`;
   ProDOS then starts the first file whose name ends in `.SYSTEM`. Which one is that here, and
   what would happen with a second `.SYSTEM` file before it?
2. 140 KB: how many 512-byte blocks is that? (A 5.25" Apple disk.)
3. Why does `cadius` not write the boot blocks itself, and what would happen without them?
   (`CLAUDE.md`, "cadius".)
4. **The licence:** ProDOS has no licence statement, so `build/demo.po` (which contains it) must
   never go into git. Check the kit's `.gitignore`: what protects you from committing it by
   accident? Compare with the Atari ROMs in the Atari kit.

## Part 3: raster effects without colour registers

On the Atari and the C64 a raster effect is "change a colour register while the beam runs"
(units 2 and 13). The Apple II has no colour registers: the colour of a lo-res block *is* the
byte in memory. So `demo_fx.s` (header comment) does it the other way:

```
every frame:
  compute a foreground and background colour for each of the 40 block rows
  draw all 20 text rows into the HIDDEN page
  wait for the vertical blank ($C019 bit 7 = 0)
  show the page just drawn  (page flip)
  play one step of music on the Mockingboard
```

## Exercise 3 - compare the four demos

Fill this table from units 2, 13, 14 and this one (the CPC part from the CPC kit's `CLAUDE.md`,
"samples/demo"):

| | Atari | C64 | CPC | Apple II |
|---|---|---|---|---|
| what changes per line | | | | (nothing - why?) |
| who says "now" | DLI | | generated code timed in NOPs | |
| frames per second | 50 | 50 | 50 | |
| sound chip | POKEY | | | |

1. Which machine has to do the most work per frame for the same effect, and why?
2. Why draw into the *hidden* page and flip, instead of drawing into the visible one?

## Check questions

1. FujiNet Go is one app; the Atari and C64 kits use two programs. One advantage, one
   disadvantage?
2. What do the `#FF2000` suffixes tell `cadius`?
3. Why is `build/` the only place a ProDOS disk may live in this kit?
4. In one sentence: why can't the Apple II "change a colour register mid-screen"?

## If you get stuck

The kit's `CLAUDE.md`; "Apple IIe Technical Reference" and "Inside the //e" in
`../reference/apple2/`. Write down the address or file type you couldn't place.
