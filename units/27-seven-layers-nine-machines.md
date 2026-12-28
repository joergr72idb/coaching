# Unit 27: Seven layers, nine machines - where our projects sit in the OSI model

"The network is broken" can mean a loose plug, a wrong address, a server that isn't running, or two programs that don't
understand each other. The **OSI model** (1984) sorts these into seven layers, and people who work with networks talk in
its numbers: "looks like a layer 1 problem". This unit fills the seven layers with things you know from this course. Then it
asks a question the model doesn't answer: **which computer does each layer?** Answers go into `notes/27.md`.

**When:** after unit 26 (SLIP), B6 and unit 7 (Quest's protocol). You need the Atari ST kit set up (only its bridge program) and
`../quest-of-the-four`. Stay in the course folder for all commands.

## The seven layers

| Layer | Its question | When it fails |
|---|---|---|
| 7 Application | What does the program want? | everything connects, the answer makes no sense |
| 6 Presentation | How is it written down? | the right text in the wrong letters |
| 5 Session | Who is this, and are they still there? | thrown out, although the line is fine |
| 4 Transport | Which program, and did everything arrive in order? | "connection refused" |
| 3 Network | Which computer, and which way leads there? | no answer to a ping |
| 2 Data link | Where does a frame begin and end on *this* line? | garbage, or nothing |
| 1 Physical | Which plug, which voltage, which speed? | nothing at all |

Each layer uses the one below and doesn't care how it works. When a program sends something, every layer packs it into its own
envelope; the receiver unpacks them in reverse. Learners make up sentences to remember the first letters: **P**hysical, **D**ata link,
**N**etwork, **T**ransport, **S**ession, **P**resentation, **A**pplication. Make up your own; the silly ones last.

## Exercise 1 - sort the cards

Write each of these on a card (or a line) and put it on a layer. **On paper, before you read on.** Some fit in two places: say why.

- the null-modem cable; RS-232 at 19200 baud, 8N1; a logic analyser's probe
- SLIP; Ethernet; WLAN
- the address `192.168.1.201`; a router; `ping`
- TCP; UDP; port 6540
- Quest's token, with which a player gets the old seat back; MQTT's keep-alive of 60 seconds (unit 11)
- ATASCII's line end `$9B`; the C64's swapped letters (unit 6)
- `MOVE D`; an MQTT `PUBLISH`; `GET /hello.txt`; a name lookup (DNS)

## Exercise 2 - one packet, all envelopes

This packet came from Quest of the Four's server, through the ST kit's SLIP bridge, to a program that plays an ST with its own
TCP/IP. It is one step of the game:

```
  0  c0 45 00 00 c7 00 03 00 00 40 06 62 1e 0a 00 02
 16  02 0a 00 02 0f 19 8d 10 6e 00 00 fb b7 00 00 03
 32  fd 50 18 ff ff 5b 15 00 00 10 14 08 04 0a 0a 01
 48  01 0a 05 05 02 0e 0e 06 05 07 02 07 06 09 08 11
 64  0c 00 48 45 52 4f 3a 20 41 54 41 52 49 11 0a 01
 80  48 50 3a 20 32 30 2f 32 30 11 08 02 52 55 4e 45
 96  3a 20 2d 11 0c 03 43 4f 52 45 3a 20 53 20 28 35
112  29 11 0f 04 4d 4f 4f 4e 53 3a 20 4e 45 57 2f 4e
128  45 57 11 0e 05 53 49 47 49 4c 53 3a 20 2d 20 2d
144  20 2d 11 08 06 57 49 4e 53 3a 20 30 11 09 07 58
160  20 31 30 20 59 20 35 12 1c 4d 45 20 49 53 20 50
176  4c 41 59 45 52 20 31 20 28 48 4f 55 53 45 20 41
192  54 41 52 49 29 01 01 04 c0
```

Take a coloured pencil for each layer. After the first byte come 20 bytes of IP header, then 20 bytes of TCP header, then the game.

1. **Layer 2:** which two bytes?
2. **Layer 3:** the length (bytes 3 and 4 of the IP header, high byte first), the sender's address (bytes 13 to 16) and the receiver's (17 to 20). In
   decimal, please.
3. **Layer 4:** the first two pairs of bytes in the TCP header are the ports, sender first. Which one is the server's?
4. **Layer 7:** the game sends frames `[type][length][payload]` (unit 7). Mark where each one starts. What is the last one, and what does
   it tell the client to do?
5. **Layer 6:** which bytes are text, and in which code? Which are numbers?
6. How many of the bytes on the line are game, how many are envelope? And in a quiet step that only sends the first and the last
   frame?

Now get a packet of your own. The practice server runs in the background, on its own port:

```sh
mkdir -p sandbox/u27
python3 -u ../quest-of-the-four/server/quest_server.py --port 6541 --web 0 --size 20 --no-view --silence 5 --data sandbox/u27 > sandbox/u27/server.log 2>&1 &
sleep 2
make -s -C ../development-kit-atari-st-and-sting slip
cat > sandbox/u27/onion.py <<'END'
"""Plays an ST with its own TCP/IP: joins Quest of the Four through the kit's SLIP bridge and
shows one real packet of the running game. With an argument: the same packet, layer by layer."""
import os, socket, subprocess, sys, time
KIT = "../development-kit-atari-st-and-sting/"
sys.path.insert(0, KIT + "tools")
from slip_test import Line, tcp, tcp_fields, payload, ST, GW, SYN, PSH, ACK, RST

link = os.path.abspath("sandbox/u27/serial")
bridge = subprocess.Popen([KIT + "build/slipbridge", "--pty", link], stderr=subprocess.DEVNULL)
while not os.path.exists(link):
    time.sleep(0.1)
line = Line(link, False)
me, server, seq = 4200 + os.getpid() % 1000, 6541, 1000

def send(flags, ack=0, data=b""):
    line.send(tcp(ST, me, GW, server, seq, ack, flags, data, mss=flags == SYN))

send(SYN)
packet = line.wait_for(lambda p: p[9] == 6 and tcp_fields(p)[4] & SYN)
if not packet:
    bridge.terminate()
    sys.exit("no answer: is the practice server running on port 6541?")
seq += 1
ack = tcp_fields(packet)[2] + 1
send(PSH | ACK, ack, b"HELLO TEST ME TEST\r\n")
seq += 20
found = started = None
while not found:
    packet = line.wait_for(lambda p: p[9] == 6)
    if not packet:
        break
    data = tcp_fields(packet)[5]
    if data and tcp_fields(packet)[2] == ack:
        ack += len(data)
        send(ACK, ack)
        if started and data[0] == 0x10:
            found = packet
        started = started or b"START" in data
send(PSH | ACK, ack, b"BYE\r\n")          # gives the seat back
seq += 5
send(RST | ACK, ack)
time.sleep(0.2)
bridge.terminate()
if not found:
    sys.exit("the game sent nothing: start the practice server again")

def show(name, data):
    print("%-10s %s" % (name, data.hex(" ")))

if len(sys.argv) == 1:
    raw = bytes([0xC0]) + found.replace(b"\xDB", b"\xDB\xDD").replace(b"\xC0", b"\xDB\xDC") + bytes([0xC0])
    for i in range(0, len(raw), 16):
        print("%3d  %s" % (i, raw[i:i + 16].hex(" ")))
else:
    show("SLIP", b"\xC0")
    show("IP", found[:20])
    show("TCP", payload(found)[:20])
    data = tcp_fields(found)[5]
    while data:
        show("Quest", data[:2 + data[1]])
        data = data[2 + data[1]:]
    show("SLIP", b"\xC0")
END
python3 sandbox/u27/onion.py
```

Mark the borders in it, then check:

```sh
python3 sandbox/u27/onion.py layers
```

(That is a new packet: another port, checksum and tick, perhaps a monster that has moved, the same envelopes.) Where is layer 1 in all this? And layer 5?

## Exercise 3 - who does which layer?

Every C client of Quest opens its connection with the same line:

```sh
grep -n 'N:TCP' ../quest-of-the-four/clients/common/quest_core.c
```

What happens behind it differs from machine to machine. Fill in the table: for each layer write **R** for the retro computer itself
or **B** for the box, board or program next to it. The sources are the "On the network" parts of S1, S3, S6 and S8, unit 14 for the M4, and the first comment in
`network_sting.c` and `network.c` in `../quest-of-the-four/clients/atarist/`.

| | 7 game | 4 TCP | 3 IP | what travels between the two |
|---|---|---|---|---|
| Atari XL with FujiNet | | | | |
| CPC with M4 | | | | |
| ZX Spectrum with Spectranet | | | | |
| ST with STinG and SLIP | | | | |
| ST with `st_bridge.py` | | | | |

1. Which machine has its *own* IP address, so that it could answer a ping itself?
2. On which one could the ST's case from unit 26 (the same port after every restart) happen? Why not on the others?
3. TCP/IP needs memory and time. What does a 6502 with 64 KB gain when a box does it? What does it lose?
4. The game's core is the same everywhere. Which idea of the layer model makes that possible?

## Exercise 4 - test from the bottom up

Four faults, for real this time. The practice server is still running. Run each block, **name the layer**, and say which sentence in the output (or
which silence) told you:

```sh
ping -c 1 -W 2 192.0.2.1
```

```sh
ping -c 1 127.0.0.1 | tail -2; nc -v -w 2 127.0.0.1 6549 < /dev/null
```

```sh
printf 'HALLO TEST ME TEST\r\n' | timeout 2 nc 127.0.0.1 6541
```

```sh
(printf 'HELLO TEST ME TEST\r\n'; sleep 8) | timeout 9 nc 127.0.0.1 6541 > /dev/null; tail -2 sandbox/u27/server.log
```

In the last one TCP was fine the whole time. Who hung up, after how many seconds, and why doesn't the game simply trust TCP here
(decision 14 in `../quest-of-the-four/docs/protocol.md`)? Then stop the server:

```sh
pkill -f 'quest_server.py --port 6541'
```

## Exercise 5 - which layer is it?

On paper: the layer, and the **first test** you would make.

1. The ST gets no byte at all. The cable is new, and it's a straight one, not a null-modem cable.
2. `ping 192.168.1.10` works, `ping server.example` doesn't.
3. The mailbox greets a C64 with `hELLO`.
4. A server is restarted and says `Address already in use`.
5. Small packets arrive, but now and then one is broken: Xon/Xoff is on (unit 26).
6. Every computer in the LAN answers, nothing on the internet does.
7. The game's server answers `ERR FULL`.
8. An ST full of home-made extensions shows four bombs at power-on, with every network cable unplugged.

## Exercise 6 - where the model doesn't fit

The OSI model is a map, not the land. The internet was built with a simpler one:

| TCP/IP model | OSI layers | Examples |
|---|---|---|
| Application | 5, 6, 7 | Quest, MQTT, HTTP, DNS |
| Transport | 4 | TCP, UDP |
| Internet | 3 | IP |
| Link | 1, 2 | Ethernet, WLAN, SLIP over RS-232 |

1. Look at Quest's `HELLO` line and its token: which of the layers 5, 6 and 7 does what there? Why did the internet's builders make one
   layer out of the three?
2. Atari's SIO bus has its own plugs, voltages, frames and checksums, and inside it travels the text `N:TCP://...`. Draw it: which layers does the
   *bus* have, and where does the *network* begin?
3. FujiNet's own packets (FujiBus) are framed with SLIP too. Is that an IP network over the cable? What can you tell from the byte `C0` alone,
   and what not?
4. A home router replaces addresses *and* ports. Which layers does it touch, and which would the model allow it to?

## Check questions

1. Name the seven layers from the bottom up.
2. What does "each layer packs the one above" mean? Use the packet from exercise 2.
3. `ping` works, the game doesn't. Which layers are cleared, which aren't?
4. Who does TCP on an Atari with FujiNet, and who on an ST with STinG?
5. Why do you test from the bottom up? When would you start at the top instead?
6. Name one thing from this course that fits no layer, or two.

## If you get stuck

Unit 26 for SLIP, B6 for addresses and ports, unit 7 for Quest's frames; `../quest-of-the-four/docs/protocol.md` for every byte of the
game. The packet's headers are described in RFC 791 (IP) and RFC 9293 (TCP); each has a drawing of the header near the start.
