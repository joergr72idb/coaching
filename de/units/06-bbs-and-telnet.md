# Einheit 6: Die Blues BBS und CPC TELNET - ein Gespräch in Bytes

Ein Atari XL nimmt den Anruf entgegen, und ein Schneider CPC ruft ihn an - beide über FujiNet bzw. das
M4-Board, beide über TCP. Diese Einheit verfolgt einen Anruf von beiden Enden: was die BBS sendet, was
der Telnet-Client des CPC damit macht, und die kleinen Fallen auf dem Weg (Zeilenenden, Telnet-Befehle,
eine Uhr, die überläuft). Antworten kommen nach `notes/06.md`.

Code: `../atari-fujinet-berlin-blues-bbs/src/` (`net.c` die Leitung, `term.c` die Terminaltypen,
`ticks.h` die Uhr), `../atari-fujinet-berlin-blues-bbs/docs/TECHNICAL.md`; `../cpc-telnet/telnet.c`.

**Regel für jede Übung:** nur die **Testinstanz** auf Port **6503**. Port 6502 ist der eigene Port der BBS
(dort lief sie bis Dezember 2026 rund um die Uhr mit echten Anrufern) - benutzen Sie ihn nie zum Üben (Einheit 4).

## Teil 1: wie der Atari einen Anruf annimmt

```c
network_open("N1:TCP://:6502/", OPEN_MODE_RW, 0);   /* FujiNet listens for the Atari */
... poll network_status() until connected == 1
network_accept();                                   /* take the caller */
... the session ...
network_close_client();                             /* hang up, keep listening */
```

(Die Kommentare: FujiNet lauscht für den Atari; `network_status()` abfragen, bis `connected == 1`; den
Anrufer annehmen; die Sitzung; auflegen, weiter lauschen.)

Der Atari selbst sieht TCP nie. Er fragt FujiNet über SIO mehrmals pro Sekunde "ist da jemand?"
(`POLL_TICKS` in `net.c`). FujiNet macht das Netzwerk; der Atari macht die BBS.

Dann fragt die BBS, welcher Rechner anruft, denn jeder spricht eine andere "Sprache":

| Anrufer | Zeilenende | Besonderheit |
|---|---|---|
| Atari | `$9B` (ATASCII EOL) | keine |
| PC/Mac | CR LF | Telnet-Befehle (`IAC`), Echo durch die BBS |
| CPC | CR LF | keine Telnet-Befehle |
| C64 | CR | PETSCII: Groß- und Kleinbuchstaben vertauscht |

## Die Falle: `"\n"` ist nicht, was Sie denken

In cc65 für den Atari wird `"\n"` in einer Zeichenkette zu **`$9B`**, dem Zeilenende des Atari. Um CR LF
an einen PC zu senden, schreibt die BBS `"\015\012"` (oktal). Und `"\x0d\x0aBitte"` wäre auch falsch:
Hex-Escapes fressen die folgenden Buchstaben ("`\x0aB`" ist ein einziges Escape). `CLAUDE.md` macht
daraus eine Regel.

## Übung 1 - eine Telnet-Begrüßung entschlüsseln (Papier)

Wenn ein PC/Mac-Anrufer "1" gewählt hat, sendet die BBS:

```
ff fb 01 ff fb 03
```

`IAC` = `$FF` (255) beginnt einen Telnet-Befehl. `$FB` = WILL, `$FD` = DO, `$FE` = DONT, `$FC` = WONT.
Option 1 = ECHO, Option 3 = SUPPRESS-GO-AHEAD.

1. Schreiben Sie die zwei Befehle in Worten: "Ich, der Server, WILL ...".
2. Öffnen Sie jetzt `../cpc-telnet/telnet.c` und finden Sie die Funktion, die antwortet (suchen Sie nach
   `r[0] = IAC`). Was sendet CPC TELNET auf jeden der beiden zurück? Schreiben Sie die sechs Bytes auf.
3. Was würde es auf `ff fb 18` antworten (Option 24, Terminaltyp)? Warum ist das sicher?
4. Die BBS sendet diese Befehle **nur an PC/Mac-Anrufer**. Warum wären sie für ein Terminalprogramm auf
   Atari oder C64 ein Problem? (`TECHNICAL.md`, "Terminal layer".)

## Übung 2 - der Test-BBS selbst zuhören

Starten Sie die Testinstanz (sie berührt die laufende nicht: Port 6503, NetSIO 9998, eigene SD):

```sh
cd ~/retro/atari-fujinet-berlin-blues-bbs
make test
tools/emu.sh build/test/bbs.xex          # returns when it says "BBS listening on 6503"
```

(Der Kommentar: kehrt zurück, wenn es "BBS listening on 6503" sagt.) Dann zeigt in einem zweiten
Terminal dieses kleine Python-Skript jedes Byte als Zahl:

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

1. **Erst vorhersagen:** In welcher der drei Antworten werden Sie `\xff\xfb\x01` sehen?
2. Starten Sie es. Finden Sie die Zeilenenden `\r\n`. Wo würde ein Atari-Anrufer stattdessen `\x9b`
   bekommen?
3. Stoppen Sie die Testinstanz: `tools/inst.sh test stop`. (Nie `pkill`.)

## Teil 2: die Uhr, die überläuft

Der Atari zählt Bilder in RTCLOK, einem 3-Byte-Zähler (50 pro Sekunde bei PAL). Nach 2^24 Takten - 3,9
Tagen - springt er auf 0 zurück. "Wie lange ist dieser Anrufer schon untätig?" als `now - start` geht
über diesen Moment hinweg schief. Die BBS benutzt (`src/ticks.h`):

```c
#define ELAPSED(t)  ((clock() - (t)) & 0xFFFFFFUL)
```

## Übung 3 - den Überlauf von Hand rechnen

1. Die letzte Taste eines Anrufers war bei Takt 16.777.000. Jetzt ist Takt 200 (der Zähler ist
   übergelaufen). Was ist `200 - 16.777.000` als normale Zahl? Und nach `& 0xFFFFFF`? (`TECHNICAL.md` hat
   die Antwort - erst versuchen.) Wie viele Sekunden sind das?
2. Warum benutzt die BBS für ihre Zeitüberschreitungen nicht die echte Uhr von FujiNet? Nennen Sie zwei
   Gründe.
3. Wie hat das Projekt das getestet, ohne 3,9 Tage zu warten? (Suchen Sie nach `TESTWRAP`.)

## Teil 3: die Seite des CPC - ein Zustandsautomat

`telnet.c` liest ein Byte nach dem anderen und merkt sich einen **Zustand**: normaler Text, mitten in
einer ANSI-Escape-Sequenz (`ESC [ ...`), oder mitten in einem Telnet-Befehl (`IAC ...`):

```
S_TEXT --ESC--> S_ESC --'['--> S_CSI --Buchstabe--> S_TEXT     (Cursor, Bildschirm löschen)
S_TEXT --IAC--> S_IAC --WILL/DO/..--> S_OPT --Option--> S_TEXT  (beantworten)
                      --SB--> S_SB ... IAC SE --> S_TEXT    (Unterverhandlung: übersprungen)
```

## Übung 4 - den Zuständen folgen

Schicken Sie diesen Bytestrom auf Papier durch den Zustandsautomaten, wie `telnet.c` es tut
(`enum { S_TEXT, ...` und das `switch` darunter):

```
48 49 ff fb 01 1b 5b 32 4a 21
```

Schreiben Sie nach jedem Byte den Zustand auf, und was auf dem Bildschirm des CPC erscheint.
(`1b 5b 32 4a` ist `ESC [ 2 J`.)

## Kontrollfragen

1. Warum "blockiert" ein sequenzielles Lesen in `store.c` der BBS das Gerät N2 - was sind N1 und N2?
2. Die Firmware nimmt keinen zweiten Anrufer an, solange einer verbunden ist. Was erlebt der zweite
   Anrufer? (`TECHNICAL.md`, "Findings (Phase 0)".)
3. In je einem Satz: Was macht `IAC`, und was macht `ESC [`?
4. Warum muss die Testinstanz ihren eigenen SD-Ordner benutzen und nicht `sd/`?

## Wenn Sie nicht weiterkommen

`../atari-fujinet-berlin-blues-bbs/docs/TECHNICAL.md` (Erkenntnisse pro Phase), `../cpc-telnet/README.md`.
Die Telnet-Befehle stehen in RFC 854/857/858, wenn Sie die Originale wollen. Schreiben Sie das Byte auf,
das Sie nicht zuordnen konnten.
