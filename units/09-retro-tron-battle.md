# Unit 9: Retro Tron Battle - two front doors, one game, a fair fight

The lightcycle duel for Classic Computing 2026: an Atari XL, a C64 and a CPC play against each
other, and a Python server draws everything on a projector. The retro machines only send
joystick directions. Around 100 battles were played at the show. This unit is about the design
choices that made that work: two ways in for machines with different network hardware, a
server that evens out their reaction times, and the debugging habits learned on the way.
Answers go into `notes/09.md`.

Code: `../retro-tron-battle/server/tron_server.py` (its long docstring at the top *is* the
protocol), `clients/*/` (BASIC), `bots/tron_bot.sh`, and `CLAUDE.md` (the lessons, 1000+ lines).

## The idea: the server draws, the machines steer

```
Atari + FujiNet ---- raw TCP 6502 ---------- "MOVE U" ------->  \
                                                                  run_game()  -> pygame window
C64 + Meatloaf  ---- HTTP 8080: GET /tick/<session>/U  ------>   (one game,      (projector)
CPC + M4        ---- HTTP 8080: GET /tick/<session>/N  ------>  /  two doors)
```

- **Why two doors?** FujiNet can keep a TCP socket open from Atari BASIC. Meatloaf and the M4
  can't do that reliably from BASIC, but they can make one HTTP request after another. So they
  **poll**: every request delivers a direction (or `N` for no change) and picks up whatever the
  server has waiting - nothing, `START`, or `END`.
- **Why the server draws:** a C64 couldn't draw a 50×30 grid fast enough over a slow link, and
  the same picture for everyone on a projector is better for a show anyway.

## Exercise 1 - play through both doors (practice copy)

The server writes the show's results into `tron_results.csv`. To keep those untouched, run a
**copy** of the server in the sandbox, on ports nobody else uses:

```sh
mkdir -p ~/retro/coaching/sandbox/rtb/server
cp ~/retro/retro-tron-battle/server/tron_server.py ~/retro/coaching/sandbox/rtb/server/
ln -sfn ~/retro/retro-tron-battle/assets ~/retro/coaching/sandbox/rtb/assets
cd ~/retro/coaching/sandbox/rtb
python3 server/tron_server.py 127.0.0.1 6612 8092        # terminal 1: a window opens
```

(Its results file now appears in `sandbox/rtb/`, not in the project. Port 6502 is the live
BBS's - never start the server with its defaults on this PC.)

Player 1 comes through the **TCP door**, as the Atari would:

```sh
~/retro/retro-tron-battle/bots/tron_bot.sh 127.0.0.1 6612 ATARI Bot     # terminal 2
```

Player 2 is **you, through the HTTP door**, as the CPC would - with `curl`:

```sh
curl -s http://127.0.0.1:8092/join/CPC/ME/NONE           # terminal 3: note the SESSION id
curl -s http://127.0.0.1:8092/tick/<id>/U                # steer up; repeat with U D L R or N
```

1. **Predict first:** what does `/join` answer, given the bot is already waiting?
2. Poll a few times with `N`, then steer. What do you get back while the game runs? (The
   docstring: "whatever is pending".) Why so little?
3. Keep polling after the game ends. When do you get `ERR UNKNOWN SESSION`, and why is there a
   grace period at all?

Close the window to stop the server.

## Part 2: a fair fight - the latency equalizer

The Atari's `MOVE` arrives at once over its open socket. A polling client only gets its
direction through with the next request: Meatloaf polls about every 300 ms, the CPC (build 10+)
about every 70 ms. In a reflex game that's a real advantage for the Atari.

The fix is entirely on the server (`setup_equalizer()`): during the countdown, when nobody moves
yet, it measures each HTTP player's poll interval. Then:

- effective delay of a poller = `EQ_POLL_FACTOR` (0.75) × its poll interval;
  a TCP player = 0
- **only the faster player** is held back, by the difference, at most `EQ_MAX_DELAY` (0.45 s),
  and not at all under `EQ_MIN_DELAY` (20 ms)

## Exercise 2 - do the equalizer's sums (paper)

Work out who is held back, and by how much:

1. Atari (TCP) vs C64/Meatloaf polling every 300 ms
2. Atari vs CPC polling every 70 ms
3. CPC (70 ms) vs C64/Meatloaf (300 ms)
4. Atari vs C64/WiC64 polling every 1.3 s
5. Why 0.75 and not 1.0? (A stick move lands at a random point in the poll cycle - on average
   where?)

Then compare with the examples in `CLAUDE.md`, section "Dynamic pairwise latency equalizer".
Who is held back is always the *faster* one - why not speed up the slower one instead?

## Part 3: what the machines taught

`CLAUDE.md`, "General, cross-platform patterns", collects the lessons. Three of them:

- **Never trust the case of network text.** Meatloaf turns `START` into `start` on the way in -
  a real byte change. The server compares with `.upper()`, the C64 client checks both.
- **Reserved short variable names:** `PI` on the CPC, `TI` on the C64 - a "syntax error at an
  unremarkable spot".
- **Create visibility first, then guess.** Print the error code, the raw answer, the byte count
  - that found the cause faster than a second or third guess.

## Exercise 3 - read a client

Open `../retro-tron-battle/clients/cpc/tron_cpc_client.bas`.

1. Find the poll loop. How does it read the joystick (`JOY(0)`), and how does it turn the bits
   into `U D L R` or `N`?
2. Find where it compares the server's answer with `START`/`END`. Does it allow for lower case?
3. Now the C64 client (`clients/c64/`): find a doubled check like `="start" OR ="START"`.

## Check questions

1. Why couldn't the C64 and the CPC simply use the TCP door?
2. What is a "session" in the HTTP door, and how is it like a mailbox?
3. The equalizer measures during the countdown only. Why is that enough? (The section in
   `CLAUDE.md` has the measurement from real hardware.)
4. Which of the three lessons in Part 3 would have helped you most in your own past projects?

## If you get stuck

The docstring at the top of `tron_server.py`, then `CLAUDE.md` (search for the machine's
name). Write down the message or line you couldn't place.
