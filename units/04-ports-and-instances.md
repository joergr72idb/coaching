# Unit 4: Ports and instances - why the live BBS was never hurt

The Blues BBS runs 24/7 on this PC, with real callers and their data. On the same PC, the
development kits, the BBS's test instance, Retro Game Battle, Quest of the Four, NEON GRID and
the FujiNet CPC emulator are started, stopped and restarted all the time. None of that has
taken the BBS down. This unit is about the rules that make it possible. Answers go into
`notes/04.md`.

> **Since December 2026** the BBS no longer runs all the time: the planned go-live was
> cancelled. When it is started, it uses the same ports as before, so everything here still
> applies - read "runs 24/7" as "ran 24/7".

## The idea: every running thing has an address

Programs that talk over the network sit on a **port**: a number from 1 to 65535 on the PC. Only
one program can listen on a given port (and protocol, TCP or UDP) at a time. Two rules follow:

1. **Each project gets its own ports.** If two want the same one, the second fails - or worse,
   joins the wrong partner.
2. **Stop exactly your own instance**, never "all programs called fujinet".

## The port map (from the projects' docs)

The map as it was when this unit was written (2026-12-05), for the exercises. Every project and
port since then: [PORTS.md](../PORTS.md).

| Port | Protocol | Who | Note |
|---|---|---|---|
| 6502 | TCP | **live BBS** (telnet), also RGB and Retro Tron Battle by default | the BBS is forwarded to the internet |
| 6503 | TCP | BBS test instance | `make test` builds with `-DBBS_PORT=6503` |
| 9997 | UDP | **live BBS**: NetSIO between atari800 and its FujiNet-PC | also the Atari kit's default! |
| 9998 | UDP | BBS test instance's NetSIO | |
| 9996 | UDP | the Atari kit when the BBS runs (`NETSIO_PORT=9996`) | |
| 8000 / 8001 | TCP | FujiNet-PC web UI: live BBS / BBS test | the Atari kit's default is 8000 too |
| 8002 | TCP | the Atari kit's web UI next to the BBS | |
| 1541 | TCP | the C64 kit (VICE to FujiNet-PC) | its web UI: 8001, like the BBS test instance! |
| 6520 | TCP | the C64 kit's VICE monitor during `make shot` | |
| 6128 | TCP | the CPC kit's emulator API during `make shot` | |
| 1985 / 8010 | TCP | FujiNet CPC: BoIP / web UI | `tools/fujinet-pc.sh` |
| 1985 / 64001 | TCP | the Apple II kit (FujiNet Go), fixed | **the same 1985** as the FujiNet CPC |
| 6540 / 8540 / 8541 | TCP | Quest of the Four: retro clients / WebSocket (reserved, not used yet) / web | chosen because nothing else used them |
| 8765 | TCP | NEON GRID, and the CPC kit's test web server (`make www`) | **both default to it** |
| 8080 | TCP | RGB's HTTP polling ("Protocol 2") | **since 2026-12 also this course's web app** |

## The story behind `check-ports` (2026-11-15)

The Atari kit and the live BBS both used NetSIO port 9997. Started next to the BBS, the kit's
FujiNet-PC **joined the BBS's atari800**. Then, with only the BBS's atari800 stopped, the BBS's
`run-fujinet` loop restarted its own FujiNet-PC - which joined **the kit's** atari800. A black
screen, and two systems tangled.

The fix is `../development-kit-atari-xl-and-fujinet/tools/check-ports`: before the kit starts,
it refuses if

- another program listens on its web port,
- something already holds its NetSIO UDP port (another atari800),
- another FujiNet-PC is *configured* for that port (it would join after a restart).

That's why unit 1 says `NETSIO_PORT=9996 WEB_PORT=8002`.

## Exercise 1 - who is listening right now? (read only)

```sh
ss -ltnup 2>/dev/null | grep -E ':(6502|6503|9996|9997|9998|8000|8001|8002|1541|1985|8010|6540|8765|8080)\b'
```

(`-l` listening, `-t` TCP, `-u` UDP, `-n` numbers, `-p` the program, where you're allowed to see it.)

1. Which of the ports in the table are in use right now? Match each line to a project.
2. Is the live BBS there? Which of its ports do you see?
3. **Predict:** you type `make run` in the Atari kit without the port settings. What does
   `check-ports` say, and why is that a good thing?

## Exercise 2 - read `check-ports`

Open `../development-kit-atari-xl-and-fujinet/tools/check-ports`. Find:

1. The function that finds who holds a port. Which two tools does it try, and why two?
2. Where it allows the kit's *own* FujiNet-PC. How does it tell "ours" from "someone else's"?

## Part 2: stopping the right one

The tempting command is `pkill fujinet` or `pkill atari800`. On this PC that would also stop the
live BBS. The BBS has `tools/inst.sh` instead:

```sh
tools/inst.sh live|test fujinet|atari800|stop
```

It finds processes by **where they were started** (`/proc/<pid>/cwd`) and, for atari800, by
their NetSIO port in the command line. Only then does it stop them.

A trap with the same root: `pgrep -f pattern` searches every process's command line, **its own
shell included**. `pkill -f fujinet` run from a script whose command line contains "fujinet"
kills that script. It happened to the AI in this project on 2026-12-05: the command killed its
own shell. The trick used in `inst.sh`: `pgrep -f '[r]un-fujinet'` - the pattern `[r]un` matches
"run", but the text `[r]un` in the command line itself doesn't match it.

## Exercise 3 - safe stopping (read only)

1. Read `../atari-fujinet-berlin-blues-bbs/tools/inst.sh`. What does `loop()` find, and why must it be stopped
   **before** FujiNet-PC? (Hint: `run-fujinet` restarts FujiNet-PC whenever it exits.)
2. Explain the `[r]un-fujinet` trick in your own words. Try it, harmlessly:

   ```sh
   pgrep -af 'sleep 600'                           # start nothing first: what does it find?
   bash -c "pgrep -af 'sleep 600'; true"           # and from inside a shell started with that text?
   bash -c "pgrep -af '[s]leep 600'; true"         # and now?
   ```

   pgrep never lists itself. The trap is the **shell around it**: a script or a `bash -c` whose own
   command line contains the pattern.

## Exercise 4 - plan your own

You start a new project that needs a telnet port and a web port. Pick two numbers from the
table's gaps, and write down how you would check they are free before your program starts.

## Check questions

1. Why can a FujiNet-PC "join the wrong Atari" at all? What does NetSIO's port number decide?
2. The table has four clashes: 8001, 1985, 8765 and 8080. Pick one: what happens if both run at the
   same time? How would you find out without trying it, and how would you fix it for good?
3. Why does `inst.sh` look at the working directory of a process, and not just its name?
4. What is the one command you will never type on this PC, and why?

## If you get stuck

`../atari-fujinet-berlin-blues-bbs/CLAUDE.md` (the live BBS rules) and the Atari kit's `CLAUDE.md` ("Ports"). Write
down which port or process you couldn't place.
