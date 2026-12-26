# Unit 7: Quest of the Four - one protocol, four machines

An Atari, a C64, an Apple IIe and a CPC play the same game against one Python server. They
share one C core (`clients/common/quest_core.c`); everything that differs per machine is behind a
small set of functions. And they all speak **Quest Protocol 1**: a text handshake, then compact
binary frames. This unit takes that protocol apart, byte by byte. Answers go into `notes/07.md`.

Read first: `../quest-of-the-four/docs/client-guide.md` up to "Step 5: reading frames" (it has a
real recording). The decisions behind every detail: `docs/protocol.md`, "Decisions".

## The idea: text where it helps, bytes where it counts

```
client                                   server (Python)
  TCP connect 6540  ------------------->
  "HELLO ATARI ATARIXL ATARI\r\n" ----->        text: you can type it with telnet
                    <-------------------  "MAP 64 64 4096\r\n" + 4096 bytes of tile IDs
                    <-------------------  "START 450 1 A8E46FD5\r\n"
  ---- from here on binary frames: [type][length][payload] ----
                    <-------------------  10 14 ...   FIGURES  (who stands where)
                    <-------------------  11 0C ...   STATUS   (one field of the status bar)
                    <-------------------  01 01 04    TICK 4: draw now
  "MOVE D\r\n" ----------------------->   input stays text
```

Why this split (decision 2): the handshake is rare and easy to test by hand; the game state
comes every 450 ms, and at 9600 baud every byte counts. The **map** comes once; after that only
the figures move (decision 3).

## Exercise 1 - watch the handshake (practice server)

A practice server on its own port, with a small map, its own data folder (so the real war
barometer isn't touched), and no browser screens:

```sh
# terminal 1
cd ~/retro/quest-of-the-four
mkdir -p ~/retro/coaching/sandbox/quest
python3 server/quest_server.py --port 6541 --web 0 --size 20 --data ~/retro/coaching/sandbox/quest

# terminal 2
printf 'HELLO TEST ME TEST\r\n' | timeout 2 nc 127.0.0.1 6541 | xxd | head -20
```

1. **Predict first:** what are the first 15 bytes? (Hint: the map line for a 20×20 map.)
2. Find the `0d 0a` (CR LF) that ends the map line. How many map bytes follow? Where does the
   first row end - and why is it all `04`? (Tile table in `protocol.md`.)
3. Find `START` in the dump. What is the tick length, which player number did you get, and what
   is the token for?

## Exercise 2 - decode a FIGURES frame by hand (paper)

From the guide's recording:

```
10 14  08 04 0A 0A  01 01 0A 05  05 02 0E 0E  06 05 07 02  07 06 09 08
```

1. `10` is the type, `14` the length. How many bytes is `14` (hex)? How many figures is that, at
   4 bytes `[id][kind][x][y]` each?
2. Decode each figure: id, kind (`protocol.md`), x, y.
3. The player is at (10,5) and the viewport is 20×17 with the player at cell 10, row 8
   (decisions 10 and 12). Which map cells are visible? Is the dragon at (9,8) on the screen?
4. Why does the server send only the figures inside *your* viewport (decision 13)? What would a
   modified client do with all of them?

## Exercise 3 - move, and check the numbers

The reference client in Python can play without a screen, one step per tick:

```sh
cd ~/retro/quest-of-the-four
python3 tools/mini_client.py --port 6541 --dump 10 --steps DDRR
```

It prints the 40×24 screen after 10 ticks. The status bar shows `X .. Y ..`.

1. **Predict:** you start somewhere in your house's citadel. After `D D R R`, by how much have
   X and Y changed - if nothing is in the way?
2. Run it twice: once with `--steps ""`, once with `--steps DDRR`. Compare the `X Y` field.
   Did it match? If not, look at the map: what blocked you? (Tiles: `#` wall, `^` mountain,
   `~` swamp = 2 ticks per cell.)
   **Wait a minute between the two runs**, and check that both show the same `HERO:`. The client
   leaves without `BYE`, so the server holds its seat for 60 s (decision 15), and a run started
   sooner gets the next free house: another citadel, and the comparison is meaningless.
3. Which house did you get, and why that one? (Decision 21.)

Stop the server with Ctrl+C when you're done; `rm -rf ~/retro/coaching/sandbox/quest` cleans up.

## Part 2: TCP has no frame boundaries

The most important rule in the guide: **one read can return half a frame, or three frames.**
The C core reads byte by byte with a small state machine:

```
state 0: type = byte;                 state = 1
state 1: length = byte; pos = 0;      state = (length == 0) ? done : 2
state 2: payload[pos++] = byte;       if pos == length: done
done:    handle the frame;            state = 0
```

## Exercise 4 - feed it in pieces (paper)

The server sends `11 0A 01 48 50 3A 20 32 30 2F 32 30 01 01 05`. The network delivers it in
three reads: `11 0A 01 48`, then `50 3A 20 32 30 2F 32`, then `30 01 01 05`.

1. Walk the state machine through all three reads. After each read, write down `state`, `pos`
   and what has been handled.
2. Which frames came out, and what do they mean? (STATUS field 1 = ?, then TICK.)
3. What would a client that does "one read = one frame" have done with the first read?

## Part 3: one core, four machines

`clients/common/quest_platform.h` is the contract: what a machine must provide so the shared
core runs on it - the screen, characters, colours, keyboard, joystick and a clock.

## Exercise 5 - read the contract

1. Open `quest_platform.h`. List the functions a new platform must write (`plat_...`).
2. `PLAT_HZ` and `PLAT_POLL_GAP`: what are they for, and why does the Atari need a poll gap?
3. The map holds **tile IDs**, not characters (decision 9). Name one reason, and how the C64,
   the Apple IIe and a terminal each show the same tile `0x02` (swamp).

## Check questions

1. Why is the map sent once, and not every tick?
2. Type `0x00` is never sent. What does a client do when it reads one, and why can't it simply
   skip ahead?
3. A player's WLAN drops for 20 seconds. What happens to their figure, and how do they get it
   back? (Decisions 14-16.)
4. Explain to someone at the Atari-Club, in three sentences, why four different computers can
   play the same game.

## If you get stuck

`docs/client-guide.md` ("Step 5", "The frames one by one"), and `tools/mini_client.py`, which
does everything the C core does, in readable Python. Write down the byte you couldn't place.
