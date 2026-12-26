# B6: Networks - addresses, ports, TCP and UDP, protocols

Every project in this course talks over a network: a game server with retro clients, a mailbox,
a smart-home sensor. This lesson gives you the words and the tools to look at a network
connection yourself: which address, which port, which protocol, which bytes.

Answers in `notes/B6.md`, solutions in `answers.md`, section B6.

## 1. Addresses and ports

- An **IP address** names a computer in a network: `192.168.1.20` (four bytes, B1, each 0-255).
  `127.0.0.1` ("localhost") always means *this* computer itself.
- A **port** (a 16-bit number, 1-65535) names a program on that computer. A web server usually
  listens on port 80 (HTTP) or 443 (HTTPS), the Blues BBS on 6502.

```
  client                                     server 192.168.1.20
  (any free port, e.g. 51234)  ---------->   port 6502: the BBS
                                             port 8080: a web server
```

Only one program can listen on a port at a time (unit 4 is about what happens when two want the
same).

## 2. TCP and UDP

| | TCP | UDP |
|---|---|---|
| connection | yes: connect, talk, close | no: single packets ("datagrams") |
| arrives? | yes, or you get an error | maybe |
| order | always in order | maybe not |
| boundaries | **none**: a stream of bytes | each packet stays one packet |
| used here for | BBS, games, MQTT, HTTP | NetSIO (Atari emulator to FujiNet-PC) |

"No boundaries" is important: if a server sends 10 bytes and then 5, the client may receive 15
at once, or 3 + 12. A program must find its messages in the stream itself (unit 7, "TCP has no
frame boundaries").

## 3. Protocols: agreed bytes

A **protocol** says what the bytes in a connection mean. Two styles:

**Text protocols**: lines you could type yourself. HTTP, the start of a request:

```
GET /hello.txt HTTP/1.0\r\n          the request line: method, path, version
Host: cpc\r\n                        a header
\r\n                                 an empty line: end of the request
```

**Binary protocols**: bytes with fixed meanings, compact but not readable. MQTT (unit 11):
`10 1D 00 04 4D 51 54 54 ...` = "CONNECT, 29 bytes follow, a 4-byte string MQTT, ...".

Many protocols mix both: Quest of the Four starts in text and then switches to binary (unit 7).

## 4. Tools to look at it

| Tool | What for |
|---|---|
| `ss -ltn` | which TCP ports are listening on this computer (`-u` for UDP) |
| `nc host port` | open a TCP connection and type into it ("netcat") |
| `curl URL` | make an HTTP request |
| `xxd` | show bytes in hex |
| `python3 -m http.server` | a tiny web server for a folder |

## Exercises

All on your own computer, on ports nobody else uses (18080 here).

**1. A web server, by hand**

```sh
mkdir -p ~/retro/coaching/sandbox/web && cd ~/retro/coaching/sandbox/web
echo "Hello from the sandbox" > hello.txt
python3 -m http.server 18080 --bind 127.0.0.1        # terminal 1, Ctrl+C to stop
```

In terminal 2:

```sh
curl -s http://127.0.0.1:18080/hello.txt
printf 'GET /hello.txt HTTP/1.0\r\nHost: test\r\n\r\n' | nc 127.0.0.1 18080
```

a) **Predict:** what's different between the two outputs? Why?
b) Find the status line in the `nc` output. What does `200` mean? Request `/nothing.txt`: what
   comes back?
c) Look at terminal 1. What does the server log for each request?
d) This is exactly what the CPC kit's `hello.c` does twice - once via the M4's HTTP function, once
   over a raw socket (unit 14). Which of your two commands is which?

**2. See the bytes**

```sh
printf 'GET /hello.txt HTTP/1.0\r\n\r\n' | nc 127.0.0.1 18080 | xxd | head -5
```

a) Find the `0d 0a` pairs. What are they (B3)?
b) Where does the header end and the content start?

**3. Who is listening?**

```sh
ss -ltn
```

a) Is your web server on 18080 in the list? With which address - `127.0.0.1` or `0.0.0.0`? What
   is the difference? (Hint: who could connect from another computer?)
b) Stop the server and look again.

**4. Thinking questions**

a) The C64 and CPC clients of Retro Tron Battle "poll" over HTTP instead of keeping a TCP
   connection (unit 9). What does that cost, and why was it done anyway?
b) Why would a game use UDP rather than TCP? Why did the projects here use TCP for games anyway?
c) An IP address is four bytes. How many different addresses exist? Why is that a problem today?
