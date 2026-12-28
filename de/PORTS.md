# Ports: wer wo lauscht

Jedes Projekt auf dem PC des Kursleiters mit den Netzwerkports, die es benutzt: Weboberflächen,
Spielserver, Emulator-Verbindungen, Debugger, Testserver. Zusammengetragen aus den Makefiles,
Skripten und Dokumenten der Projekte am 2026-12-10. Einheit 4 erklärt, warum das wichtig ist; diese
Seite ist die ganze Liste.

**Prüfen, was gerade läuft** (nur lesend, Einheit 4):

```sh
ss -ltnup 2>/dev/null | grep -E ':(1541|1564|1985|1986|1987|6502|6503|6540|6541|6800|8000|8001|8002|8010|8012|8080|8464|8541|8765|9996|9997|9998|16384)\b'
```

## Von echten Rechnern erreicht (LAN oder Internet)

Mit diesen Ports verbinden sich echte Retro-Rechner, Handys oder Browser. Alles andere auf dieser
Seite lauscht nur auf 127.0.0.1, oder sollte es.

| Port | Protokoll | Wer | Hinweis |
|---|---|---|---|
| 6502 | TCP | **Blues-BBS** (Telnet) | bis Dezember 2026 ins Internet weitergeleitet |
| 6502 | TCP | Server von Retro Tron Battle und Retro Game Battle: TCP-Clients (Atari, CPC) | derselbe Standard wie die BBS: nie beide zugleich |
| 8080 | TCP | Retro Tron Battle und Retro Game Battle: HTTP-Polling (C64 über Meatloaf) | |
| 6540 | TCP | **Quest of the Four**: die Retro-Clients | alle Client-Builds auf der TNFS-Freigabe benutzen ihn |
| 8541 | TCP | Quest of the Four: Browser-Ansichten `/map`, `/chronicle` | 8540 (WebSocket) reserviert, noch nicht benutzt |
| 8765 | TCP | **NEON GRID** (Browserspiel) | |
| 16384 | TCP + UDP | **TNFS-Server** (`tnfs-server/`): die Freigabe mit allen Clients | nur LAN, nie weiterleiten |
| 1883 | TCP | der MQTT-Broker (Home Assistant, nicht auf diesem PC) | Atari XL MQTT spricht mit ihm; die Übungen nie |

## Emulator-Verbindungen und Webseiten von FujiNet-PC (127.0.0.1)

Der emulierte Rechner spricht mit seinem FujiNet-PC über eine Bus-über-IP-Verbindung; FujiNet-PC
hat außerdem eine eigene Webseite (Disketten-Slots, Hosts).

| Projekt | Bus-Verbindung | Web von FujiNet-PC | Sonstiges |
|---|---|---|---|
| Blues-BBS, echt | NetSIO UDP 9997 | 8000 | |
| Blues-BBS, Testinstanz | NetSIO UDP 9998 | 8001 | Telnet 6503 |
| Atari-XL-Kit | NetSIO UDP 9997 | 8000 | neben der BBS: `NETSIO_PORT=9996 WEB_PORT=8002` |
| C64-Kit | NetIEC TCP 1541 | 8001 | VICE-Monitor 6520 (`make shot`), 6530/6531 (`make mcp`); Einheit 13 benutzt 1542/8003 |
| CPC-Kit | - (M4 im Emulator nachgebildet) | - | Emulator-API 6128 (`make shot`), 6129 (`make mcp`); Test-Webserver 8765 (`make www`) |
| Apple-II-Kit (FujiNet Go) | 1985 und 64001, beide fest | - | |
| PC-Kit (86Box) | BoIP TCP 1987 | 8012 | GDB-Stub 12345 (`make mcp`); Echo-Server 6800 |
| ZX-Spectrum-Kit | - (Spectranet auf den Sockets des Host) | - | Echo-Server 6800 |
| Sinclair-QL-Kit | - | - | MCP über einen Unix-Socket |
| Atari-ST-Kit | - (STinG spricht SLIP über ein serielles pty mit `slipbridge`) | - | Echo-Server 7777 (`make sting-test`) |
| Projekte des Trainers, die noch nicht öffentlich sind (neue FujiNet-Platinen, Emulator-Player) | BoIP TCP 1985 und 1986, NetIEC TCP 1564, serielle ptys | 8010, 8011, 8012, 8064, 8464 | Testserver 6510, 6801/6802, 6811/6812, 7777-7779; VICE-Monitor 6521 |

Die MCP-Server der Kits für Atari, C64, Apple II, QL, ST und ZX sprechen mit ihrem Emulator über
einen **Unix-Socket** im Ordner `build/` des Kits, nicht über einen TCP-Port (der des C64 benutzt
zusätzlich die Monitor-Ports oben, der des PC den GDB-Stub, der des CPC die Emulator-API).

## Tests und Übungen

| Port | Wer |
|---|---|
| 6549 | Quest of the Four: Ihr eigener kleiner Testserver (READMEs der Clients) |
| 6541 | der Kurs: eine Übungskopie des Quest-Servers (Einheit 7) |
| 6612 / 8092 | der Kurs: eine Übungskopie des Servers von Retro Tron Battle, TCP / HTTP (Einheit 9) |
| 18080, 18081, ... | der Kurs: B6 (Netze), einer pro Person |
| 18830 | der Kurs: `tools/fake_broker.py`, der Pseudo-MQTT-Broker (Einheit 11) |
| 8080 | **die Web-App des Kurses** (`web/serve.py`, mit `--port` änderbar) |

## Überschneidungen: ein Port, zwei Besitzer

Keine Fehler, solange die beiden nie gleichzeitig laufen. Wenn das doch passieren kann, einen von
beiden über seine Einstellung umstellen.

| Port | Besitzer | Was tun |
|---|---|---|
| 6502 | Blues-BBS / Server von RTB und RGB | die Spielserver auf einem anderen Port starten, solange die BBS läuft |
| 9997, 8000 | echte BBS / Atari-Kit | `check-ports` des Kits verweigert; 9996/8002 benutzen (Einheit 1, 2) |
| 8001 | Testinstanz der BBS / C64-Kit | `WEB_PORT=8003` für das Kit (Einheit 13) |
| 1985 | FujiNet für den CPC / Apple-II-Kit (fest) | nicht beide zugleich |
| 8765 | NEON GRID / `make www` des CPC-Kits | `WWW_PORT=` für das Kit |
| **8080** | **die Web-App des Kurses / HTTP-Polling von RTB und RGB** | `web/serve.py --port 8090` während eines Spieleabends |
| **8012** | **PC-Kit / FujiNet für den ST** (beides Webseiten von FujiNet-PC) | nicht beide zugleich |
| 6800 | Echo-Server von PC-Kit / ZX-Kit | dieselbe Aufgabe; nur ein Problem, wenn beide Tests zugleich laufen |
| 6510 | Testserver der Spectranet-Schicht (fujinet-network-zx-spectrum) / Standard des Remote-Monitors von VICE (C64-Kit, von Hand) | `PORT=` für den ZX-Test |

Noch eine Falle, die keine Überschneidung ist: `make shot` im C64-Kit lässt FujiNet-PC laufen. Um
danach den Port zu wechseln, zuerst `make stop`; seit 2026-12-10 sagt `check-ports` des Kits das,
statt still den alten weiterzubenutzen (Trainerblatt zu Einheit 13).

## Einen Port für etwas Neues wählen

1. Hier nachschlagen und die `ss`-Zeile oben ausführen.
2. Auf 127.0.0.1 lassen, außer echte Rechner müssen ihn erreichen.
3. Zur Einstellung machen (`PORT ?=` im Makefile, `--port` bei einem Server), nie eine feste Zahl
   im Code.
4. Auf dieser Seite eintragen (in beiden Sprachen).
