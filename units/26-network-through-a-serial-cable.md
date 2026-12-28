# Unit 26: A network through a serial cable - SLIP, terminal servers and the PortMaster

An Atari ST has no network socket. It has a serial port, made for a modem. This unit puts whole IP packets through that
port: first by hand, byte by byte, then with a real TCP/IP stack in the emulator, then on paper with a **Livingston
PortMaster**, a box from the 1990s that still does this job today. At the end you solve three cases from a real evening of
testing, wrong turns included. Answers go into `notes/26.md`.

**When:** after B6 (addresses, ports, TCP), B3 (hex) and S6 (the ST). You need the Atari ST kit (v1.5 or newer) set up.
Nobody needs a PortMaster; exercise 7 is for those who have one. Stay in the course folder for all commands.

## What a terminal server was for

In the 1980s and 90s a company had one big computer and many **terminals**: a screen, a keyboard and a serial cable. A
**terminal server** had serial ports on one side and Ethernet on the other, so the cables could end in a box
nearby, and the box brought every terminal to every computer in the network. Then came the internet providers: they put modems on the
same serial ports, and the callers were no longer terminals but computers with an IP address of their own. The PortMaster was
built for that.

```
 Atari ST                      PortMaster                       LAN
 192.168.1.201   ==========    port s1     ------------------   server 192.168.1.10
                 serial cable  answers for .201   Ethernet
```

For the ST, the box is the next hop to the network. For the LAN, it answers when somebody asks for the ST's address
(**proxy ARP**), so no other computer needs to know that there is a serial cable. In the emulator a program on the PC does
the same job: the kit's `slipbridge`.

## SLIP: where does a packet end?

A serial line carries bytes, one after the other. It knows no packets. **SLIP** (Serial Line IP, RFC 1055, 1988) adds only
what is missing:

| Byte | Name | Meaning |
|---|---|---|
| `C0` | END | a packet ends here (most programs also send one *before* the packet) |
| `DB` | ESC | the next byte is a stand-in |
| `DB DC` | | a `C0` that belongs to the packet |
| `DB DD` | | a `DB` that belongs to the packet |

That is the whole protocol.

## Exercise 1 - SLIP by hand

Turn this packet into a SLIP frame **on paper**, with an END before and after it: `45 C0 00 DB 01`. How many bytes go over the
line? Then let the computer do it:

```sh
mkdir -p sandbox/u26
cat > sandbox/u26/slip.py <<'END'
"""SLIP, RFC 1055: a packet becomes a frame, a stream of bytes becomes packets again."""
END, ESC, ESC_END, ESC_ESC = 0xC0, 0xDB, 0xDC, 0xDD

def encode(packet):
    out = bytearray([END])
    for b in packet:
        if b == END:
            out += bytes([ESC, ESC_END])
        elif b == ESC:
            out += bytes([ESC, ESC_ESC])
        else:
            out.append(b)
    out.append(END)
    return bytes(out)

def decode(stream):
    packets, now, escaped = [], bytearray(), False
    for b in stream:
        if b == END:
            if now:
                packets.append(bytes(now))
            now, escaped = bytearray(), False
        elif b == ESC:
            escaped = True
        else:
            if escaped:
                b = {ESC_END: END, ESC_ESC: ESC}.get(b, b)
                escaped = False
            now.append(b)
    return packets

if __name__ == "__main__":
    packet = bytes.fromhex("45 C0 00 DB 01")
    frame = encode(packet)
    print("packet ", packet.hex(" "))
    print("frame  ", frame.hex(" "))
    print("back   ", decode(frame)[0].hex(" "), decode(frame) == [packet])
    for name, data in ("1000 x 41", b"A" * 1000), ("1000 x C0", b"\xC0" * 1000):
        print(name, "->", len(encode(data)), "bytes on the line")
END
python3 sandbox/u26/slip.py
```

The last two lines: 1000 letters and 1000 bytes `C0`. What is the worst case for SLIP, and why does it hardly matter for normal
data? What would happen to your packet without the stand-ins?

## Exercise 2 - who notices the damage?

SLIP has no checksum, no length, no address, no login. So who notices when the line makes a mistake? The kit's test program
can build a real ping packet; damage it in five ways. **Predict first**: for each accident, will SLIP notice, will the
sum over the IP header notice, will the sum over the ping (ICMP) notice?

```sh
cat > sandbox/u26/damage.py <<'END'
"""Five accidents on a serial line. Who notices?"""
import sys
sys.path.insert(0, "../development-kit-atari-st-and-sting/tools")
from slip import encode, decode
from slip_test import icmp_echo, csum

def look(name, stream):
    print(name)
    for p in decode(stream) or [b""]:
        size = int.from_bytes(p[2:4], "big")
        print("   SLIP hands over %2d bytes | IP says %2d | IP header sum %s | ICMP sum %s" % (
            len(p), size, "ok " if csum(p[:20]) == 0 else "BAD", "ok" if csum(p[20:]) == 0 else "BAD"))

ping = icmp_echo()
good = encode(ping)
flip = lambda s, i: s[:i] + bytes([s[i] ^ 1]) + s[i + 1:]
look("0. nothing broken", good)
look("1. one bit wrong in the text", flip(good, 40))
look("2. one bit wrong in the IP header", flip(good, 9))
look("3. one byte lost", good[:40] + good[41:])
look("4. two packets, one END lost between them", good[:-1] + good)
look("5. two packets, both ENDs lost between them", good[:-1] + good[1:])
END
python3 sandbox/u26/damage.py
```

1. How often did SLIP itself notice something?
2. Accident 4 did no harm at all. Which byte from exercise 1 saved the second packet?
3. Accident 5 is the nasty one: both sums say `ok`. Which number gives it away? Which of the two packets can still be saved?

SLIP's successor **PPP** adds what is missing here: a checksum for every frame, a field that says what is inside, and a talk at the start in which both
ends agree on addresses, options and a password. SLIP has to be set up by hand, the same on both ends. That is exercise 5.

## Exercise 3 - watch real packets

The kit's test plays the ST itself and sends packets it built by hand. `-v` shows what the bridge sees, `ST>` from the ST, `ST<` to it:

```sh
make -s -C ../development-kit-atari-st-and-sting slip
python3 ../development-kit-atari-st-and-sting/tools/slip_test.py -v
```

Find the ping, the UDP question and its answer, and a TCP connection being opened. Now the real thing: Hatari boots an ST with the TCP/IP
stack **STinG**, looks up a name and talks to a small server on your PC (about 25 seconds):

```sh
make -s -C ../development-kit-atari-st-and-sting sting-test
sed '/^$/d' ../development-kit-atari-st-and-sting/build/sting-test.txt
cat ../development-kit-atari-st-and-sting/build/slipbridge.log
```

1. Which two lines are the DNS question and its answer? Is that TCP or UDP?
2. `HELLO FROM STING` and the line end are 18 bytes. How long is the packet that carries them? What are the other bytes?
3. Which port does the ST use on its own side? Run the test again and look again. Write it down, you need it in exercise 6.

## Exercise 4 - do the maths

The line runs at 19200 baud. Every byte costs 10 bits (start bit, 8 data bits, stop bit). Every TCP packet carries 40 bytes of
headers. The largest IP packet on this line (**MTU**) is 1006 bytes. Calculate by hand, ignoring stand-ins:

1. How many bytes per second?
2. How many bytes of *data* fit into one TCP packet (**MSS**)?
3. How long does one full packet take, with its two ENDs?
4. A game sends its map: 4096 bytes. How many packets, how many bytes on the line, how many seconds at least?
5. You press a key while a full packet is being sent. How long does your key wait at most? And with an MTU of 296?

So why isn't the smallest MTU always the best? And what might a modern server think that hears nothing for two
seconds?

## Exercise 5 - the PortMaster's settings, and what breaks

These lines set up port s1 for one ST (example addresses):

```
set s1 network hardwired
set s1 protocol slip
set s1 destination 192.168.1.201 255.255.255.255
set s1 mtu 1006
set s1 speed 19200
set s1 xon/xoff off
set s1 compression off
save all
reset s1
```

`compression` means Van Jacobson header compression: it shrinks the headers of TCP packets, and only those. `xon/xoff` is flow control
from the terminal days: the byte `13` means "stop sending", `11` means "go on". For a person at a terminal that was fine.
Try what it does to a packet; no cable needed, Linux has the same mechanism built in:

```sh
cat > sandbox/u26/xonxoff.py <<'END'
"""The same bytes through a serial line, without and with Xon/Xoff (a pseudo terminal, no cable needed)."""
import os, pty, select, termios, tty
from slip import encode, decode

def through(data, xonxoff):
    master, line = pty.openpty()
    tty.setraw(line)
    mode = termios.tcgetattr(line)
    if xonxoff:
        mode[0] |= termios.IXON
    termios.tcsetattr(line, termios.TCSANOW, mode)
    os.write(master, data)
    got = b""
    while select.select([line], [], [], 0.3)[0]:
        got += os.read(line, 4096)
    os.close(master); os.close(line)
    return got

packet = bytes(range(0x0C, 0x18))
for on in False, True:
    print("Xon/Xoff", "on " if on else "off", decode(through(encode(packet), on))[0].hex(" "))
END
python3 sandbox/u26/xonxoff.py
```

Which bytes are missing? Now predict for each mistake: what still works, what doesn't? Choose from *nothing at all*, *ping works, TCP
doesn't*, *small packets work, large ones don't*, *works most of the time*.

| Mistake | My prediction |
|---|---|
| a) the ST runs at 9600, the port at 19200 | |
| b) Xon/Xoff on | |
| c) compression on, but the ST can't do it | |
| d) the ST sends packets up to 1500 bytes, the port takes 1006 | |
| e) the port still offers a login prompt instead of SLIP | |

Which one would you find last, and why? Put these tests in the order in which you'd run them, and say what each one proves: *the
game joins the server*, *ping the server*, *look up a name*, *ping the PortMaster*, *open a TCP connection*.

## Exercise 6 - three cases

All three happened on one day in December 2026, when this setup was tested.

**Case 1: one test in four fails.** The ST in the emulator is restarted for every test and connects to the same server through the PortMaster. Mostly it
works. When the next test follows quickly, it sometimes doesn't; a few minutes later everything is fine again. Look at your
note from exercise 3: which port does the ST start with after every boot? Then see what a server remembers after hanging up:

```sh
cat > sandbox/u26/server.py <<'END'
"""Answers one caller, hangs up first, ends."""
import socket
s = socket.socket()
s.bind(("127.0.0.1", 18026))
s.listen(1)
c, caller = s.accept()
print("caller", caller)
c.sendall(b"HELLO\n")
c.close()
END
python3 sandbox/u26/server.py & sleep 1
nc 127.0.0.1 18026 < /dev/null; wait
ss -tan state time-wait '( sport = :18026 )'
python3 sandbox/u26/server.py 2>&1 | tail -1
```

The program has ended, and the connection is still in the list. Wait a minute and run the `ss` line again. What makes two connections
different for the server (four numbers)? Explain the failing test, and find two ways around it. Why does the test
from exercise 3 not have this problem, although the ST uses the same port every time? (Who opens the connection to the server there?)

**Case 2: a good explanation.** When the ST joined the game, the server often sent parts of the map twice. The idea: the ST offers
too large a window (it says "send me 8000 bytes at once"), the slow line can't keep up, and the server loses patience. With 1932 the
first runs looked good, and "1932 cures it" was written down. Then somebody measured again:

| Window | Bytes sent twice, per run |
|---|---|
| 8000 | between 243 and 4580 (4 runs) |
| 1932 | 0, 0, 3864, 4530 |
| 966 | between 0 and 966 (5 runs) |

1. Somebody picks two of the four runs with 1932 at random. How likely is it that both show 0?
2. How many packets of 966 bytes are 3864?
3. Was the *idea* wrong, or only the conclusion? What may you say about 966 after five runs, and what not?

**Case 3: bombs.** On a real ST, full of home-made extensions, the network test crashes. The observations, in order:

| | Observation |
|---|---|
| 1 | Started from the new floppy, `PING.PRG` shows two bombs at once. The floppy drive seeks strangely. |
| 2 | The same program from the same floppy image starts in the emulator, with STinG and without. |
| 3 | Later: four bombs right after switching on. |
| 4 | The floppy is out: still four bombs. |
| 5 | Graphics card out, then the SCSI board out: still four bombs. |
| 6 | A photo shows a loose wire at a small hand-soldered chip next to the TOS chips. |
| 7 | Back at the PC: every file on the floppy is identical to the original. |

The suspects: `PING.PRG`, the floppy, the network stack with an original TOS, the graphics card, the SCSI board, the
wire. For each observation: whom does it clear, whom does it only make less likely? Look up two and four bombs in [S6](../systems/S6-atari-st.md). Which single test would *prove* the
wire guilty? What is still open, even then?

## Exercise 7 - with a real PortMaster (optional)

You need a PortMaster, a USB-serial adapter or a real ST, a null-modem cable and **your trainer's OK**: the box belongs to somebody, and
its password goes into no note and no chat. The guide is
[special/portmaster in the ST kit](https://github.com/joergr72idb/development-kit-atari-st-and-sting/tree/main/special/portmaster).

1. Before you change anything: `show s1`, and write down every value. Why?
2. Choose an address for the ST that is free, and prove that it is free.
3. Make the settings from exercise 5 with your addresses, then run your tests in your order.
4. Pick **one** mistake from the table in exercise 5, make it on purpose, and compare with your prediction. Then put it back.

## Check questions

1. What did a terminal server do, and why can it still help an ST today?
2. Why does SLIP need an ESC byte?
3. Name three things that SLIP doesn't do. Who does them instead?
4. A ping works, the game doesn't. Name two possible reasons on a serial line.
5. MTU 1006: how large is the MSS, and why?
6. Why may the same client port be a problem after a restart?
7. "I changed it, and now it works." What do you ask?

## If you get stuck

B6 for ports and TCP, B3 for hex, S6 for the bombs. In the kit: `docs/sting.md` and the comments at the top of
`tools/slipbridge.c`. RFC 1055 is six pages long and easy to read: <https://www.rfc-editor.org/rfc/rfc1055>.
