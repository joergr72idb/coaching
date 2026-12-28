# Ports: who listens where

Every project on the trainer's PC, with the network ports it uses: web interfaces, game servers,
emulator links, debuggers, test servers. Collected from the projects' Makefiles, scripts and docs on
2026-12-10. Unit 4 explains why this matters; this page is the full list.

**Check what's running right now** (read only, unit 4):

```sh
ss -ltnup 2>/dev/null | grep -E ':(1541|1564|1985|1986|1987|6502|6503|6540|6541|6800|8000|8001|8002|8010|8012|8080|8464|8541|8765|9996|9997|9998|16384)\b'
```

## Reached from real machines (LAN, or the internet)

These are the ports real retro computers, phones or browsers connect to. Everything else on this
page listens on 127.0.0.1 only, or should.

| Port | Proto | Who | Note |
|---|---|---|---|
| 6502 | TCP | **Blues BBS** (telnet) | was forwarded to the internet until December 2026 |
| 6502 | TCP | Retro Tron Battle and Retro Game Battle servers: raw TCP clients (Atari, CPC) | the same default as the BBS: never both at once |
| 8080 | TCP | Retro Tron Battle and Retro Game Battle: HTTP polling (C64 via Meatloaf) | |
| 6540 | TCP | **Quest of the Four**: the retro clients | all client builds on the TNFS share use it |
| 8541 | TCP | Quest of the Four: browser screens `/map`, `/chronicle` | 8540 (WebSocket) reserved, not used yet |
| 8765 | TCP | **NEON GRID** (browser game) | |
| 16384 | TCP + UDP | **TNFS server** (`tnfs-server/`): the share with all clients | LAN only, never forward it |
| 1883 | TCP | the MQTT broker (Home Assistant, not on this PC) | Atari XL MQTT talks to it; exercises never do |

## Emulator links and FujiNet-PC web pages (127.0.0.1)

The emulated machine talks to its FujiNet-PC over a bus-over-IP link; FujiNet-PC also serves its own
web page (disk slots, hosts).

| Project | Bus link | FujiNet-PC web | Other |
|---|---|---|---|
| Blues BBS, live | NetSIO UDP 9997 | 8000 | |
| Blues BBS, test instance | NetSIO UDP 9998 | 8001 | telnet 6503 |
| Atari XL kit | NetSIO UDP 9997 | 8000 | next to the BBS: `NETSIO_PORT=9996 WEB_PORT=8002` |
| C64 kit | NetIEC TCP 1541 | 8001 | VICE monitor 6520 (`make shot`), 6530/6531 (`make mcp`); unit 13 uses 1542/8003 |
| CPC kit | - (M4 emulated in the emulator) | - | emulator API 6128 (`make shot`), 6129 (`make mcp`); test web server 8765 (`make www`) |
| Apple II kit (FujiNet Go) | 1985 and 64001, both fixed | - | |
| PC kit (86Box) | BoIP TCP 1987 | 8012 | GDB stub 12345 (`make mcp`); echo server 6800 |
| ZX Spectrum kit | - (Spectranet on the host's sockets) | - | echo server 6800 |
| Sinclair QL kit | - | - | MCP over a Unix socket |
| Atari ST kit | - (STinG speaks SLIP over a serial pty to `slipbridge`) | - | echo server 7777 (`make sting-test`) |
| The trainer's projects that aren't public yet (new FujiNet boards, emulator players) | BoIP TCP 1985 and 1986, NetIEC TCP 1564, serial ptys | 8010, 8011, 8012, 8064, 8464 | test servers 6510, 6801/6802, 6811/6812, 7777-7779; VICE monitor 6521 |

The MCP servers of the Atari, C64, Apple II, QL, ST and ZX kits talk to their emulator over a
**Unix socket** in the kit's `build/` folder, not a TCP port (the C64 one also uses the monitor
ports above, the PC one the GDB stub, the CPC one the emulator API).

## Tests and exercises

| Port | Who |
|---|---|
| 6549 | Quest of the Four: your own small test server (client READMEs) |
| 6541 | the course: a practice copy of the Quest server (unit 7) |
| 6612 / 8092 | the course: a practice copy of the Retro Tron Battle server, TCP / HTTP (unit 9) |
| 18080, 18081, ... | the course: B6 (networks), one per person |
| 18830 | the course: `tools/fake_broker.py`, the pretend MQTT broker (unit 11) |
| 8080 | **the course's web app** (`web/serve.py`, `--port` to change) |

## Clashes: the same port, two owners

Not bugs as long as the two never run at the same time. When they might, change one with its
setting.

| Port | Owners | What to do |
|---|---|---|
| 6502 | Blues BBS / RTB and RGB servers | start the game servers on another port while the BBS runs |
| 9997, 8000 | live BBS / Atari kit | the kit's `check-ports` refuses; use 9996/8002 (unit 1, 2) |
| 8001 | BBS test instance / C64 kit | `WEB_PORT=8003` for the kit (unit 13) |
| 1985 | FujiNet for the CPC / Apple II kit (fixed) | not both at once |
| 8765 | NEON GRID / CPC kit's `make www` | `WWW_PORT=` for the kit |
| **8080** | **the course's web app / RTB and RGB HTTP polling** | `web/serve.py --port 8090` during a game night |
| **8012** | **PC kit / FujiNet for the ST** (both FujiNet-PC web pages) | not both at once |
| 6800 | PC kit / ZX kit echo servers | the same job; only a problem if both tests run at once |
| 6510 | the Spectranet layer's test server (fujinet-network-zx-spectrum) / VICE's remote monitor default (C64 kit, by hand) | `PORT=` for the ZX test |

One more trap that isn't a clash: `make shot` in the C64 kit leaves FujiNet-PC running. To switch
ports after that, `make stop` first; since 2026-12-10 the kit's `check-ports` says so instead of
silently reusing the old one (unit 13's trainer sheet).

## Choosing a port for something new

1. Look it up here, and run the `ss` line above.
2. Keep it on 127.0.0.1 unless real machines must reach it.
3. Make it a setting (`PORT ?=` in the Makefile, `--port` for a server), never a fixed number in
   the code.
4. Add it to this page (and to de/PORTS.md).
