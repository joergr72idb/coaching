# Unit 16: Three ways to code with an AI

## Why this unit

Most projects in this course were written together with an AI assistant, in three stages. Each stage
changed **who does what**: who writes the code, who runs it, who looks at the result, and who keeps
the versions. This unit explains the three stages and how each one works inside. You will do the
third stage by hand, with no AI at all, to see that there is no magic in it: just programs passing
text to each other.

The course goal stays the same: understand the projects well enough to change, debug and explain
them, also **without** an AI assistant. An AI does not take this work off your hands. It only
changes where the work happens.

## Stage 1: the chat window (copy and paste)

The first attempts used a free chat assistant in the browser (such as Gemini). It works like this:

```
   you  --- question + pasted code --->  chat AI (in the browser)
   you  <-- an answer with code -------
    |
    | you copy the code into a file, you compile it, you start the emulator,
    | you load the program, you look at the screen, you type the error back into the chat
    v
  editor -> compiler -> disk image -> emulator -> your eyes
```

- **The AI only knows what you paste.** It does not see your files, your compiler's messages or the
  screen. If you forget a file, it guesses what is in it.
- **You are the test harness.** Every round trip (copy, compile, load, look, describe, paste back)
  goes through your hands. One round takes minutes, and something gets lost on the way: "it
  doesn't work" tells the AI much less than the exact error line.
- **Invented details.** A chat model writes what is *likely*, not what is *true* for your library
  version: a function name that sounds right but doesn't exist in fujinet-lib, an option of an old
  compiler version, a memory address from the wrong machine. Only the compiler or the emulator
  finds out, and you have to carry the message back.
- **Versions by hand.** `game_v3.c`, `game_v3_fixed.c`, `game_v4_final.c`... When a "fix" breaks
  something that worked yesterday, there is no exact record of what changed.

Still good for: explaining a concept, a short snippet, a second opinion. And nothing runs on your
computer unless you run it.

## Stage 2: the agent in the terminal, with the kits and the loop

The next step was an **agent**: an AI (here Claude Code) that runs in a terminal **on the
computer** and may use tools: read a file, change a file, run a command. It works in a loop:

```
  goal ("make the C64 client show the score")
    |
    v
  read files -> change a file -> run a command -> read the output -> decide -> (again)
                                  make            compiler errors
                                  make shot       build/shot.png (unit 1)
                                  a test script   PASS/FAIL + logs
```

Three things around the agent made this work:

- **The development kits.** `tools/setup-linux.sh` builds every tool from source at a *pinned*
  version, into the kit's `opt/`. The same commands give the same tools on every computer, so
  the AI's knowledge doesn't have to match "whatever is installed".
- **`make shot`** (unit 1): the emulator runs without a window, the key presses are scripted, and the
  last picture becomes a PNG the agent can read. The agent checks its own work.
- **git**: every version is a commit with a message; `git diff` shows exactly what changed, and
  `git revert` takes a change back. The kits' and projects' `CLAUDE.md` files are the long-term
  notes: rules that come from mistakes (for example "never `pkill -x fujinet`", unit 4). The agent
  reads them at the start of each session.

The limit: the agent sees the **start** (the program) and the **end** (a picture, a log), but not
what happens in between. It is like finding a fault in a car from a photo taken at the finish line.
"The screen stays black": is the program stuck in a loop? Did the network call fail? Did it never
start? The agent has to guess, add `printf`s, and run again.

## Stage 3: MCP, the agent at the controls of the running machine

**MCP** (Model Context Protocol) is an open standard for connecting an AI application to tools.
An **MCP server** is a small program that offers *tools*: each has a name, a description in plain
words, and a schema for its arguments. The AI application (the *client*) starts the server and
talks to it in **JSON-RPC 2.0**: one JSON object per line, on the server's stdin and stdout.

Since December 2026 every kit has `make mcp` and an MCP server. For the Atari:

```
  Claude Code  <- JSON lines, stdin/stdout ->  tools/xl_mcp.py        (the MCP server, .mcp.json)
                                                    |  Unix socket build/mcp/ctl.sock
                                                    v
                                               tools/xl_ctl.py        (keeps atari800 running)
                                                    |  pipes: commands in, answers out
                                                    v
                                               atari800's monitor     (the same monitor as in B10)
```

A conversation always starts the same way (real lines from the Atari kit, shortened):

```
-> {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18",...}}
<- {"jsonrpc":"2.0","id":1,"result":{"serverInfo":{"name":"atari-xl"},"capabilities":{"tools":{}},...}}
-> {"jsonrpc":"2.0","method":"notifications/initialized"}
-> {"jsonrpc":"2.0","id":2,"method":"tools/list"}
<- ... status, screen_text, screenshot, type_text, press_key, joystick, registers, read_memory,
       breakpoint, step, disassemble, start_program, monitor, quit ...
-> {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"read_memory","arguments":{"addr":"$0300","length":12}}}
<- {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"0300  70 01 e8 40 fe 2d ..."}]}}
```

- `id` pairs each answer with its question; a line without `id` is a *notification* (no answer).
- The AI reads the **descriptions** from `tools/list` to decide which tool fits. A vague
  description gives a confused agent, the same as a vague datasheet gives a confused engineer.
- The server translates: `read_memory` becomes the monitor's own command, and its answer goes back
  as text.

Each kit connects its server to its emulator in its own way, but to the AI they all look alike:

| Kit | The MCP server talks to |
|---|---|
| Atari XL | atari800's monitor through pipes (a small kit patch adds keys and screenshots) |
| C64 | VICE's binary and remote monitors (TCP ports 6530, 6531) |
| CPC | the emulator's *own* MCP server (CPCSyntaxError has one built in, over HTTP) |
| Apple II | FujiNet Go's debugger engine, through a small C program (`tools/a2ctl.c`) |
| ZX Spectrum | a control socket that the kit's Fuse patch adds |
| Sinclair QL | `tools/qlmcp.c`, compiled into sQLux, on a Unix socket |
| Atari ST | Hatari's debugger, through pipes |
| PC | 86Box's GDB stub (the protocol of the GNU debugger) |

What changes: the agent no longer has to guess what happened between start and picture. It can
**stop the machine where it wants and look inside**: set a breakpoint, read the registers and
memory, step through instructions, then let it run on. That's what you did by hand in B10, but now
it's the agent asking the questions, as many as it needs.

## The three stages side by side

| | 1: chat | 2: agent + loop | 3: agent + MCP |
|---|---|---|---|
| Who writes the code | AI, you paste it | AI, in the files | AI, in the files |
| Who builds and runs it | you | the agent (`make`, `make shot`) | the agent |
| What the AI sees | what you paste | errors, logs, the last picture | plus registers, memory, breakpoints - while it runs |
| Versions | file names | git commits | git commits |
| One round trip | minutes, by hand | seconds to a minute | a single question: milliseconds |
| Typical failure | invented details nobody checks | the black box between start and picture | too much trust in "PASS" (see below) |

## What stays your job

- **Deciding** what to build, and saying "no" to a change you don't understand.
- **Checking.** A summary is not proof. A real example from 2026-12-09: the RGB test printed "PASS"
  for all four clients and still ended with exit status 1. The line and the exit status came
  from two different checks, and one of them was wrong. Look at the evidence (the log, the picture,
  the bytes), not only at the verdict, whether it comes from a script or from an AI.
- **The real hardware.** Emulators prove logic; timing, voltages and loose cables only show up on the
  table (B9, B11).
- **Limits.** An agent runs commands on *your* computer. Give it rules: which folders it may touch,
  no `sudo`, ask before anything leaves the computer (a `git push`, a message). These rules are
  written down for every project in this course.
- **Understanding.** If the AI disappears tomorrow, the code must still be yours. That's this
  course.

## Exercise 1: be the stage-1 loop (15 min)

**Predict first** (`notes/16.md`): how many separate steps does a person need for *one* round trip in
stage 1: from "the chat gave me code" to "the chat knows what went wrong"? Count every copy, every
command, every window.

Then do one, without any AI:

```sh
cd ../development-kit-atari-xl-and-fujinet
# in samples/hello.c, delete the ; at the end of the first printf(...) line
make                            # read the error: file, line, message
git checkout samples/hello.c    # undo it
make                            # and build the good version again
```

Write down the exact error line. Which line number does it name, and on which line did you make
the mistake? (The compiler only notices the missing `;` when the next line starts.) In stage 1 you
would copy this into the chat. In stage 2 the agent reads it itself. Which part of it would a person
most likely leave out when describing it, and what would the AI then guess?

## Exercise 2: rules from mistakes (15 min)

Open `../development-kit-atari-xl-and-fujinet/CLAUDE.md`. Find three rules that clearly exist because
something went wrong once (look for dates and "happened"). For each: what went wrong, and what
would an agent without this note have done?

## Exercise 3: MCP by hand (30 min)

You are the AI client now. `tools/mcp_talk.py` starts an MCP server, sends the handshake and your
tool calls, and prints every line in both directions.

In a **second terminal**, start the Atari without a window (ports 9996/8002, unit 4) and leave it
running:

```sh
cd ../development-kit-atari-xl-and-fujinet
make mcp MCP_HIDDEN=1 NETSIO_PORT=9996 WEB_PORT=8002
```

In the first terminal, in this folder:

```sh
T="tools/mcp_talk.py ../development-kit-atari-xl-and-fujinet/tools/xl_mcp.py"
$T                              # the handshake and the list of tools
$T status screen_text           # what is on the screen? (read from the Atari's memory, not a picture)
```

Now catch the program in the act. The Atari talks to all its devices through one OS routine, SIOV
at `$E459`. Before each call, the program fills the **device control block** (DCB) at `$0300`. The
FujiNet is device `$70`.

**Predict:** `hello.c` prints the FujiNet's version and IP address. What kind of command does it send
to the FujiNet (read or write)? Roughly how many bytes do you expect back?

```sh
K=../development-kit-atari-xl-and-fujinet
$T start_program "{\"labels\": \"$K/build/hello-c.lbl\"}" \
   breakpoint '{"action": "add", "addr": "$E459", "condition": "MEM:300=70"}' \
   continue wait_for_stop '{"timeout_ms": 8000}' \
   read_memory '{"addr": "$0300", "length": 12}'
```

Decode the 12 bytes (`$0300` onwards: device, unit, command, direction `$40` = read / `$80` =
write, buffer address (2 bytes), timeout, (unused), length (2 bytes), two parameter bytes).
Careful: the 6502 stores 16-bit numbers little-endian (B3). Then close everything:

```sh
$T quit
make -C ../development-kit-atari-xl-and-fujinet stop
```

## Exercise 4: the same by hand (optional, after B10)

`start_program` printed a line starting with `LABELS ADD`, and `breakpoint` showed "the monitor's
table". These are atari800 monitor commands, the same ones you used in B10. Set the same breakpoint
yourself in the monitor (`tools/a8.sh`, `B` commands) and compare. What does the MCP server do
for the agent that you had to do yourself?

## Check questions

1. In stage 1, where is the truth about the current version of your program? In stage 2?
2. Name one question about a running program that `make shot` cannot answer but MCP can.
3. Why do the tool *descriptions* in `tools/list` matter so much?
4. The test printed PASS four times and exited with 1. What should you trust, and what do you
   check next?
5. What is stage 1 still good for, even with an agent available?

## If you get stuck

Unit 1 (the loop), B10 (the monitor), B3 (byte order), B6 (protocols: JSON-RPC is "a protocol by
hand" like HTTP). The kit's `CLAUDE.md`, section "MCP". The MCP standard itself:
modelcontextprotocol.io.
