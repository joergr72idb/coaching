# Unit 11: Atari XL MQTT - speaking a protocol by hand, one byte at a time

Press RETURN on the Atari, and Home Assistant sees a sensor switch between `ON` and `OFF`. The
FujiNet can do HTTP, TCP and more, but **not MQTT**. So the Atari BASIC program opens a plain TCP
connection to the broker and writes the MQTT packets itself, with `PUT #1,<byte>`. This unit
reads those bytes like a broker would, then builds your own packet. Answers go into `notes/11.md`.

Code: `../atari-xl-mqtt/atari/mqtt_toggle.bas` (40 lines), `docs/protocol.md` (every byte
explained), `homeassistant/configuration.yaml`.

**Safety:** the exercises send to a *pretend* broker on this PC (`tools/fake_broker.py`, port
18830). It only prints. The real broker (port 1883) feeds Home Assistant - a packet there could
switch something real in a house.

## The idea: a protocol is just agreed bytes

```
RETURN pressed  ->  OPEN #1,12,0,"N:TCP://<broker>:1883/"     FujiNet opens a TCP connection
                    PUT #1,16  PUT #1,29 ... (31 bytes)        CONNECT: "I'm testuser, password atari"
                    PUT #1,49  PUT #1,11 ... (13 bytes)        PUBLISH: topic "AtariXL" = "ON", keep it
                    CLOSE #1                                   hang up
```

Every MQTT packet starts the same way:

```
byte 1: packet type (upper 4 bits) + flags (lower 4)     16 = 0x10 = CONNECT, 49 = 0x31 = PUBLISH + RETAIN
byte 2: remaining length - how many bytes follow
then:   the packet's fields; strings as [length high][length low][the characters]
```

## Exercise 1 - be the broker (paper)

Take lines 140-149 of `mqtt_toggle.bas` (the CONNECT) and decode them without looking at
`protocol.md`:

1. Bytes 1 and 2: which packet, and how many bytes follow? Count them in the listing - does it
   match?
2. Bytes 3-8: a string. How long, and what does it say? (77 = `M` - an ASCII table helps.)
3. Byte 10 is 194. Write it in binary. MQTT says: bit 7 = username follows, bit 6 = password
   follows, bit 1 = clean session. Which are set?
4. Find the username and the password, with their length bytes.

Now check with `protocol.md`. Then do the same for the PUBLISH "ON" (lines 220-223).

## Exercise 2 - watch the bytes arrive

Start the pretend broker:

```sh
cd ~/retro/coaching
python3 tools/fake_broker.py                  # terminal 1, Ctrl+C to stop
```

Send exactly what the Atari sends, from Python (terminal 2):

```sh
python3 - <<'EOF'
import socket
connect = [16,29,0,4,77,81,84,84,4,194,0,60,0,0,0,8,116,101,115,116,117,115,101,114,0,5,97,116,97,114,105]
on      = [49,11,0,7,65,116,97,114,105,88,76,79,78]
s = socket.create_connection(("127.0.0.1", 18830))
s.sendall(bytes(connect + on))
print("broker answered:", list(s.recv(4)))
s.close()
EOF
```

1. **Predict first:** what will the pretend broker print for each packet?
2. The broker answered `[32, 2, 0, 0]` (CONNACK, "accepted"). Does the Atari program ever read
   that answer? What would it miss if the password were wrong?
3. Change the `on` list to the "OFF" packet from the listing (lines 190-193) and send it. Which
   byte is different, besides the payload - and why?

## Exercise 3 - build your own packet

Make a PUBLISH for topic `Coaching` with the payload `HELLO`, with RETAIN, QoS 0.

1. Work out every byte on paper first: type byte, remaining length, topic length (two bytes),
   topic, payload.
2. Send it (CONNECT first, as above) and let the pretend broker check your work. If it prints
   "left over (incomplete packet)", your remaining length is wrong - by how much?
3. Now a different user: `cpcfan` with password `6128`. Which **three** numbers in the CONNECT
   change? (`protocol.md` has the formula for byte 2.)

## Part 2: the BASIC around it

```
50 TASTE=PEEK(764)                  the OS keeps the last key code at 764
60 IF TASTE<>12 THEN GOTO 50        12 = RETURN
75 POKE 764,255                     "no key" - else the same press counts again
270 FOR I=1 TO 200:NEXT I           a short pause against double triggers
```

## Exercise 4 - read the rest

1. Why does the program open and close the TCP connection for **every** press, instead of
   keeping it open? Give one advantage and one disadvantage.
2. `RETAIN` is set on every PUBLISH. What does Home Assistant see when it restarts after the
   Atari sent `ON`?
3. Open `homeassistant/configuration.yaml`. How does Home Assistant know that `ON` means "on"?

## Check questions

1. In one sentence: why could the Atari do MQTT although FujiNet doesn't support it?
2. What does "remaining length" protect against, and what happens if it's one too small?
3. Name two things the program leaves out (`protocol.md`, "What's not implemented"), and when
   each would start to matter.
4. Which other protocol in these units was also spoken "by hand" in bytes? (Units 6, 7.)

## If you get stuck

`docs/protocol.md` (every byte), and the MQTT 3.1.1 standard, sections 2 and 3 (CONNECT,
PUBLISH), if you want the original. Write down the byte you couldn't place.
