# Unit 14: The CPC kit - the M4 board, and where a program may live in memory

The CPC kit builds C programs with SDCC for the Z80 and tests them in CPCSyntaxError, an
emulator with an M4 board whose WiFi is the PC's own network. The M4 is not a FujiNet: it has its
own command interface, and the kit has its own small library for it (`lib/m4`). This unit looks at
how a CPC program talks to the M4, how the kit checks it without a screen, and the memory
traps of a CPC with ROMs and firmware. Answers go into `notes/14.md`.

Kit: `../development-kit-cpc-and-m4/` - `CLAUDE.md`, `lib/m4/m4.h`, `samples/hello.c`.

## The idea: commands into a port, answers in a ROM

```
CPC program                         M4 board
  m4_http_get(url, buf, max)
    command bytes  --> OUT &FE00 (one by one)
    "go"           --> OUT &FC00
                        M4 does the work (WiFi, DNS, TCP, HTTP)
    answer         <-- read from a buffer inside the M4's ROM
```

Compare with FujiNet: there the CPC sends FujiBus packets. Here it sends M4 commands.
Same idea - the little computer asks, the board does the network - different language.

## Exercise 1 - a headless run, and the server's log

```sh
cd ~/retro/development-kit-cpc-and-m4
make shot CMD='RUN"HELLOC"' FRAMES=600
make stop
cat build/logs/www.log
```

`make shot` starts the kit's test web server (`make www`, 127.0.0.1:8765) and the emulator with a
hidden window, types `RUN"HELLOC"`, and takes a screenshot after 12 s: `build/shot.png`.

1. **Predict first:** `hello.c` fetches `hello.txt` twice - once with `m4_http_get`, once over a
   raw TCP socket. How many requests will `www.log` show? Which is which?
2. Open `build/shot.png`. The HTTP GET got 21 bytes, the TCP socket 207. Why so many more bytes
   the second time? (Hint: what does `m4_http_get` keep, and what does a raw socket deliver?)
3. Port 8765 is also NEON GRID's default (unit 8). What happens if NEON GRID runs while you do
   this?

## Part 2: little-endian, and an IP back to front

`CLAUDE.md`: "sizes and ports are little-endian, IP addresses last octet first". The library hides
that: you write `{127, 0, 0, 1}`, it sends `1, 0, 0, 127`.

## Exercise 2 - encode by hand (paper)

1. Port 8765 as two little-endian bytes?
2. The IP 192.168.1.20 as the M4 wants it?
3. Port 6502 (the BBS) - both bytes, little-endian. And 1983 (`$07BF`)?
4. Where in `lib/m4/m4.c` do the swaps happen? Find the lines for the port and for the IP.

## Part 3: the memory map

```
&0000-&3FFF   RAM (lower ROM can be switched over it)
&4000         the program starts here: crt0's JP, code from &4010
  ... code, data, then the program's own 1 KB stack ...
&A5F7         HIMEM with the M4 ROM: everything must end below this
&A600-&BFFF   firmware and the ROMs' work areas (the firmware's stack at &BF00-&BFFF)
&C000-&FFFF   screen memory (and the upper ROMs, switched in)
```

The kit learned one of these the hard way (`CLAUDE.md`, "SDCC"): the program used the firmware's
small stack, which grew down into firmware RAM. A test failed or passed depending on where its
data happened to sit. The fix: `crt0.s` sets up its own 1 KB stack inside the program's area.

## Exercise 3 - read the map file

```sh
grep -E 's__STACK|l__STACK|s__CODE |l__CODE ' build/hello.map
```

(The numbers are hex. If there's no `build/hello.map`, run `make` first.)

1. Where does the code start and how long is it? Where does the stack start and how long is it?
2. Does `s__STACK + l__STACK` stay below `&A5F7`? By how much?
3. Why must the stack stay **above** `&4000`? (What can appear at `&0000-&3FFF`?)
4. A bug that "comes and goes depending on where the data is" - what does that teach for
   debugging in general? (Compare unit 9's "create visibility first".)

## Check questions

1. M4 vs FujiNet on the CPC: what's the same idea, what's different?
2. Why does `RUN"X"` of a binary need the program to wait for a key at the end?
3. `make shot` runs in real time, `make fastshot` as fast as it can. Why did the fast one break a
   network game timed in frames?
4. Why is CPCSyntaxError pinned to one version in the setup scripts?

## If you get stuck

The kit's `CLAUDE.md`; Duke's M4 command list (link in `lib/m4/m4.h`); the CPC books in
`../reference/cpc/` for the memory map. Write down the address you couldn't place.
