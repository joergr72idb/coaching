# Einheit 27: Sieben Schichten, neun Maschinen - wo unsere Projekte im OSI-Modell stehen

„Das Netzwerk ist kaputt" kann heißen: ein loser Stecker, eine falsche Adresse, ein Server, der nicht läuft, oder zwei Programme, die sich nicht
verstehen. Das **OSI-Modell** (1984) sortiert das in sieben Schichten, und wer mit Netzwerken arbeitet, redet in seinen Nummern: „sieht nach
Schicht 1 aus". Diese Einheit füllt die sieben Schichten mit Dingen, die Sie aus diesem Kurs kennen. Dann stellt sie eine Frage, die das Modell nicht
beantwortet: **Welcher Computer macht welche Schicht?** Antworten kommen in `notes/27.md`.

**Wann:** nach Einheit 26 (SLIP), B6 und Einheit 7 (das Protokoll von Quest). Sie brauchen das eingerichtete Atari-ST-Kit (nur sein Brückenprogramm)
und `../quest-of-the-four`. Bleiben Sie für alle Befehle im Kursordner.

## Die sieben Schichten

| Schicht | Ihre Frage | Wenn sie versagt |
|---|---|---|
| 7 Anwendung (Application) | Was will das Programm? | alles verbindet sich, die Antwort ergibt keinen Sinn |
| 6 Darstellung (Presentation) | Wie ist es aufgeschrieben? | der richtige Text in falschen Buchstaben |
| 5 Sitzung (Session) | Wer ist das, und ist er noch da? | hinausgeworfen, obwohl die Leitung in Ordnung ist |
| 4 Transport | Welches Programm, und kam alles in der richtigen Reihenfolge an? | „Connection refused" |
| 3 Vermittlung (Network) | Welcher Computer, und welcher Weg führt hin? | keine Antwort auf einen Ping |
| 2 Sicherung (Data link) | Wo beginnt und endet ein Rahmen auf *dieser* Leitung? | Zeichensalat oder nichts |
| 1 Bitübertragung (Physical) | Welcher Stecker, welche Spannung, welches Tempo? | gar nichts |

Jede Schicht benutzt die darunter und kümmert sich nicht darum, wie sie arbeitet. Wenn ein Programm etwas sendet, steckt jede Schicht es in ihren eigenen
Umschlag; der Empfänger packt in umgekehrter Reihenfolge aus. Zum Merken denkt man sich Sätze aus den Anfangsbuchstaben aus, auf Englisch von unten nach oben:
**P**hysical, **D**ata link, **N**etwork, **T**ransport, **S**ession, **P**resentation, **A**pplication. Erfinden Sie Ihren eigenen; die albernen halten am längsten.

## Übung 1 - Karten sortieren

Schreiben Sie jedes davon auf eine Karte (oder in eine Zeile) und legen Sie es auf eine Schicht. **Auf Papier, bevor Sie weiterlesen.** Manche passen an zwei
Stellen: Sagen Sie, warum.

- das Nullmodemkabel; RS-232 mit 19200 Baud, 8N1; der Messfühler eines Logikanalysators
- SLIP; Ethernet; WLAN
- die Adresse `192.168.1.201`; ein Router; `ping`
- TCP; UDP; Port 6540
- das Token von Quest, mit dem ein Spieler seinen alten Platz zurückbekommt; das Keep-alive von MQTT, 60 Sekunden (Einheit 11)
- das Zeilenende `$9B` in ATASCII; die vertauschten Buchstaben des C64 (Einheit 6)
- `MOVE D`; ein `PUBLISH` in MQTT; `GET /hello.txt`; das Nachschlagen eines Namens (DNS)

## Übung 2 - ein Paket, alle Umschläge

Dieses Paket kam vom Server von Quest of the Four, durch die SLIP-Brücke des ST-Kits, zu einem Programm, das einen ST mit eigenem TCP/IP spielt. Es ist ein
Schritt des Spiels:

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

Nehmen Sie für jede Schicht einen Buntstift. Nach dem ersten Byte kommen 20 Bytes IP-Kopf, dann 20 Bytes TCP-Kopf, dann das Spiel.

1. **Schicht 2:** Welche zwei Bytes?
2. **Schicht 3:** die Länge (Bytes 3 und 4 des IP-Kopfs, das hohe Byte zuerst), die Adresse des Absenders (Bytes 13 bis 16) und die des Empfängers (17 bis 20). Bitte
   dezimal.
3. **Schicht 4:** Die ersten zwei Bytepaare im TCP-Kopf sind die Ports, Absender zuerst. Welcher gehört dem Server?
4. **Schicht 7:** Das Spiel sendet Rahmen `[Typ][Länge][Inhalt]` (Einheit 7). Markieren Sie, wo jeder beginnt. Was ist der letzte, und was soll der Client dann
   tun?
5. **Schicht 6:** Welche Bytes sind Text, und in welchem Code? Welche sind Zahlen?
6. Wie viele der Bytes auf der Leitung sind Spiel, wie viele Umschlag? Und in einem ruhigen Schritt, der nur den ersten und den letzten Rahmen
   schickt?

Jetzt holen Sie sich ein eigenes Paket. Der Übungsserver läuft im Hintergrund, auf seinem eigenen Port:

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

Markieren Sie die Grenzen darin, dann vergleichen Sie:

```sh
python3 sandbox/u27/onion.py layers
```

(Das ist ein neues Paket: anderer Port, andere Prüfsumme, anderer Tick, vielleicht ein Monster, das sich bewegt hat, dieselben Umschläge.) Wo steckt in all dem Schicht 1? Und Schicht 5?

## Übung 3 - wer macht welche Schicht?

Jeder C-Client von Quest öffnet seine Verbindung mit derselben Zeile:

```sh
grep -n 'N:TCP' ../quest-of-the-four/clients/common/quest_core.c
```

Was dahinter passiert, ist von Maschine zu Maschine verschieden. Füllen Sie die Tabelle aus: Schreiben Sie für jede Schicht **R** für den Retro-Computer selbst oder
**B** für die Box, die Platine oder das Programm daneben. Die Quellen sind die Abschnitte „Im Netz" in S1, S3, S6 und S8, Einheit 14 für das M4, und der erste Kommentar in
`network_sting.c` und `network.c` in `../quest-of-the-four/clients/atarist/`.

| | 7 Spiel | 4 TCP | 3 IP | was zwischen beiden reist |
|---|---|---|---|---|
| Atari XL mit FujiNet | | | | |
| CPC mit M4 | | | | |
| ZX Spectrum mit Spectranet | | | | |
| ST mit STinG und SLIP | | | | |
| ST mit `st_bridge.py` | | | | |

1. Welche Maschine hat eine *eigene* IP-Adresse, könnte also selbst auf einen Ping antworten?
2. Auf welcher könnte der Fall des ST aus Einheit 26 (derselbe Port nach jedem Neustart) vorkommen? Warum nicht auf den anderen?
3. TCP/IP braucht Speicher und Zeit. Was gewinnt ein 6502 mit 64 KB, wenn eine Box das macht? Was verliert er?
4. Der Kern des Spiels ist überall gleich. Welche Idee des Schichtenmodells macht das möglich?

## Übung 4 - von unten nach oben testen

Vier Fehler, diesmal echt. Der Übungsserver läuft noch. Starten Sie jeden Block, **nennen Sie die Schicht** und sagen Sie, welcher Satz in der Ausgabe (oder
welches Schweigen) es Ihnen verraten hat:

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

Beim letzten war TCP die ganze Zeit in Ordnung. Wer hat aufgelegt, nach wie vielen Sekunden, und warum verlässt sich das Spiel hier nicht einfach auf TCP
(Entscheidung 14 in `../quest-of-the-four/docs/protocol.md`)? Dann halten Sie den Server an:

```sh
pkill -f 'quest_server.py --port 6541'
```

## Übung 5 - welche Schicht ist es?

Auf Papier: die Schicht und der **erste Test**, den Sie machen würden.

1. Beim ST kommt kein einziges Byte an. Das Kabel ist neu, und es ist ein gerades, kein Nullmodemkabel.
2. `ping 192.168.1.10` geht, `ping server.example` nicht.
3. Die Mailbox begrüßt einen C64 mit `hELLO`.
4. Ein Server wird neu gestartet und sagt `Address already in use`.
5. Kleine Pakete kommen an, aber ab und zu ist eins kaputt: Xon/Xoff ist an (Einheit 26).
6. Jeder Computer im LAN antwortet, im Internet keiner.
7. Der Server des Spiels antwortet `ERR FULL`.
8. Ein ST voller selbst gebauter Erweiterungen zeigt beim Einschalten vier Bomben, und alle Netzwerkkabel sind abgezogen.

## Übung 6 - wo das Modell nicht passt

Das OSI-Modell ist eine Landkarte, nicht das Land. Das Internet wurde mit einem einfacheren gebaut:

| TCP/IP-Modell | OSI-Schichten | Beispiele |
|---|---|---|
| Anwendung | 5, 6, 7 | Quest, MQTT, HTTP, DNS |
| Transport | 4 | TCP, UDP |
| Internet | 3 | IP |
| Netzzugang (Link) | 1, 2 | Ethernet, WLAN, SLIP über RS-232 |

1. Sehen Sie sich die `HELLO`-Zeile von Quest und ihr Token an: Welche der Schichten 5, 6 und 7 tut dort was? Warum haben die Erbauer des Internets aus den dreien
   eine gemacht?
2. Der SIO-Bus des Atari hat eigene Stecker, Spannungen, Rahmen und Prüfsummen, und darin reist der Text `N:TCP://...`. Zeichnen Sie es: Welche Schichten hat der
   *Bus*, und wo beginnt das *Netzwerk*?
3. Auch FujiNets eigene Pakete (FujiBus) stecken in SLIP-Rahmen. Ist das ein IP-Netzwerk über das Kabel? Was verrät Ihnen das Byte `C0` allein, und was
   nicht?
4. Ein Router zu Hause ersetzt Adressen *und* Ports. Welche Schichten fasst er an, und welche dürfte er nach dem Modell?

## Kontrollfragen

1. Nennen Sie die sieben Schichten von unten nach oben.
2. Was bedeutet „jede Schicht verpackt die darüber"? Benutzen Sie das Paket aus Übung 2.
3. `ping` geht, das Spiel nicht. Welche Schichten sind entlastet, welche nicht?
4. Wer macht TCP auf einem Atari mit FujiNet, und wer auf einem ST mit STinG?
5. Warum testet man von unten nach oben? Wann würden Sie stattdessen oben anfangen?
6. Nennen Sie etwas aus diesem Kurs, das auf keine Schicht passt oder auf zwei.

## Wenn Sie nicht weiterkommen

Einheit 26 für SLIP, B6 für Adressen und Ports, Einheit 7 für die Rahmen von Quest; `../quest-of-the-four/docs/protocol.md` für jedes Byte des
Spiels. Die Köpfe des Pakets beschreiben RFC 791 (IP) und RFC 9293 (TCP), auf Englisch; beide haben nahe am Anfang eine Zeichnung des Kopfs.
