# Unit 6: The Blues BBS and CPC TELNET - a conversation in bytes

An Atari XL answers the phone, and a Schneider CPC calls it - both through FujiNet or the M4
board, both over TCP. This unit follows one call from both ends: what the BBS sends, what the
CPC's telnet client does with it, and the small traps on the way (line ends, telnet commands,
a clock that wraps). Answers go into `notes/06.md`.

Code: `../atari-fujinet-berlin-blues-bbs/src/` (`net.c` the line, `term.c` the terminal types, `ticks.h` the clock),
`../atari-fujinet-berlin-blues-bbs/docs/TECHNICAL.md`; `../cpc-telnet/telnet.c`.

**Rule for every exercise:** only the **test instance** on port **6503**. Port 6502 is the BBS's own
port (it ran there 24/7 with real callers until December 2026) - never use it for practice (unit 4).

## Part 1: how the Atari answers a call

```c
network_open("N1:TCP://:6502/", OPEN_MODE_RW, 0);   /* FujiNet listens for the Atari */
... poll network_status() until connected == 1
network_accept();                                   /* take the caller */
... the session ...
network_close_client();                             /* hang up, keep listening */
```

The Atari itself never sees TCP. It asks FujiNet over SIO, "anyone there?", several times a
second (`POLL_TICKS` in `net.c`). FujiNet does the network; the Atari does the BBS.

Then the BBS asks which machine is calling, because each speaks a different "language":

| Caller | Line end | Special |
|---|---|---|
| Atari | `$9B` (ATASCII EOL) | none |
| PC/Mac | CR LF | telnet commands (`IAC`), echo by the BBS |
| CPC | CR LF | no telnet commands |
| C64 | CR | PETSCII: upper/lower case swapped |

## The trap: `"\n"` is not what you think

In cc65 for the Atari, `"\n"` in a string becomes **`$9B`**, the Atari's line end. To send CR LF
to a PC, the BBS writes `"\015\012"` (octal). And `"\x0d\x0aBitte"` would be wrong too: hex
escapes eat the following letters ("`\x0aB`" is one escape). `CLAUDE.md` turns that into a rule.

## Exercise 1 - decode a telnet greeting (paper)

When a PC/Mac caller has picked "1", the BBS sends:

```
ff fb 01 ff fb 03
```

`IAC` = `$FF` (255) starts a telnet command. `$FB` = WILL, `$FD` = DO, `$FE` = DONT, `$FC` = WONT.
Option 1 = ECHO, option 3 = SUPPRESS-GO-AHEAD.

1. Write the two commands in words: "I, the server, WILL ...".
2. Now open `../cpc-telnet/telnet.c` and find the function that answers (search `r[0] = IAC`).
   What does CPC TELNET send back for each of the two? Write the six bytes.
3. What would it answer to `ff fb 18` (option 24, terminal type)? Why is that safe?
4. The BBS sends these commands **only to PC/Mac callers**. Why would they be a problem for an
   Atari or C64 terminal program? (`TECHNICAL.md`, "Terminal layer".)

## Exercise 2 - listen to the test BBS yourself

Start the test instance (it does not touch the live one: port 6503, NetSIO 9998, its own SD):

```sh
cd ~/retro/atari-fujinet-berlin-blues-bbs
make test
tools/emu.sh build/test/bbs.xex          # returns when it says "BBS listening on 6503"
```

Then, in a second terminal, this little Python script shows every byte as a number:

```sh
python3 - <<'EOF'
import socket, time
s = socket.create_connection(("127.0.0.1", 6503)); s.settimeout(3)
def show(label):
    time.sleep(2)
    try: data = s.recv(4096)
    except socket.timeout: data = b""
    print(label, data[:120])
show("greeting:")
s.sendall(b"\r\n");  show("after RETURN:")
s.sendall(b"1\r\n"); show("after 1 (PC):")
s.close()
EOF
```

1. **Predict first:** in which of the three answers will you see `\xff\xfb\x01`?
2. Run it. Find the `\r\n` line ends. Where would an Atari caller get `\x9b` instead?
3. Stop the test instance: `tools/inst.sh test stop`. (Never `pkill`.)

## Part 2: the clock that wraps

The Atari counts frames in RTCLOK, a 3-byte counter (50 per second on PAL). After 2^24 ticks
- 3.9 days - it rolls over to 0. "How long has this caller been idle?" as `now - start` goes
wrong across that moment. The BBS uses (`src/ticks.h`):

```c
#define ELAPSED(t)  ((clock() - (t)) & 0xFFFFFFUL)
```

## Exercise 3 - do the wrap by hand

1. A caller's last key was at tick 16,777,000. Now it's tick 200 (the counter wrapped). What is
   `200 - 16,777,000` as a normal number? And after `& 0xFFFFFF`? (`TECHNICAL.md` has the
   answer - try first.) How many seconds is that?
2. Why does the BBS not use the FujiNet's real clock for its timeouts? Give two reasons.
3. How did the project test this without waiting 3.9 days? (Search `TESTWRAP`.)

## Part 3: the CPC's side - a state machine

`telnet.c` reads one byte at a time and keeps a **state**: plain text, inside an ANSI escape
(`ESC [ ...`), or inside a telnet command (`IAC ...`):

```
S_TEXT --ESC--> S_ESC --'['--> S_CSI --letter--> S_TEXT     (cursor, clear screen)
S_TEXT --IAC--> S_IAC --WILL/DO/..--> S_OPT --option--> S_TEXT  (answer it)
                      --SB--> S_SB ... IAC SE --> S_TEXT    (sub-negotiation: skipped)
```

## Exercise 4 - follow the states

Feed this byte stream through the state machine on paper, as `telnet.c` does (`enum { S_TEXT, ...`
and the `switch` below it):

```
48 49 ff fb 01 1b 5b 32 4a 21
```

Write down the state after each byte, and what appears on the CPC's screen. (`1b 5b 32 4a` is
`ESC [ 2 J`.)

## Check questions

1. Why does a sequential read in the BBS's `store.c` "block N2" - what are N1 and N2?
2. The firmware won't accept a second caller while one is connected. What does the second caller
   experience? (`TECHNICAL.md`, "Findings (Phase 0)".)
3. In one sentence each: what does `IAC` do, and what does `ESC [` do?
4. Why must the test instance use its own SD folder, and not `sd/`?

## If you get stuck

`../atari-fujinet-berlin-blues-bbs/docs/TECHNICAL.md` (findings per phase), `../cpc-telnet/README.md`. The telnet
commands are in RFC 854/857/858 if you want the originals. Write down the byte you couldn't place.
