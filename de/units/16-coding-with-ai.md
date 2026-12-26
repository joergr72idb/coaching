# Einheit 16: Drei Arten, mit einer KI zu programmieren

## Warum diese Einheit

Die meisten Projekte in diesem Kurs sind zusammen mit einem KI-Assistenten entstanden, in drei
Stufen. Jede Stufe hat verändert, **wer was tut**: wer den Code schreibt, wer ihn startet, wer
sich das Ergebnis ansieht und wer die Versionen verwaltet. Diese Einheit erklärt die drei Stufen
und wie jede von innen funktioniert. Die dritte Stufe machen Sie von Hand nach, ganz ohne KI.
So sehen Sie, dass keine Magie darin steckt: nur Programme, die sich gegenseitig Text schicken.

Das Kursziel bleibt dasselbe: die Projekte so gut verstehen, dass Sie sie ändern, Fehler darin
finden und sie erklären können, auch **ohne** KI-Assistenten. Eine KI nimmt Ihnen diese Arbeit
nicht ab. Sie verlegt nur den Ort, an dem sie passiert.

## Stufe 1: das Chatfenster (Kopieren und Einfügen)

Die ersten Versuche liefen mit einem kostenlosen Chat-Assistenten im Browser (zum Beispiel
Gemini). Das funktioniert so:

```
   Sie  --- Frage + eingefügter Code --->  Chat-KI (im Browser)
   Sie  <-- eine Antwort mit Code -------
    |
    | Sie kopieren den Code in eine Datei, Sie übersetzen ihn, Sie starten den Emulator,
    | Sie laden das Programm, Sie sehen auf den Bildschirm, Sie tippen den Fehler zurück in den Chat
    v
  Editor -> Compiler -> Disk-Image -> Emulator -> Ihre Augen
```

- **Die KI weiß nur, was Sie einfügen.** Sie sieht weder Ihre Dateien noch die Meldungen des
  Compilers noch den Bildschirm. Fehlt eine Datei, rät sie, was darin steht.
- **Sie sind das Testgerät.** Jede Runde (kopieren, übersetzen, laden, ansehen, beschreiben,
  zurück einfügen) geht durch Ihre Hände. Eine Runde dauert Minuten, und unterwegs geht etwas
  verloren: "geht nicht" sagt der KI viel weniger als die genaue Fehlerzeile.
- **Erfundene Details.** Ein Chat-Modell schreibt, was *wahrscheinlich* ist, nicht was für Ihre
  Bibliotheksversion *stimmt*: einen Funktionsnamen, der richtig klingt, den es in fujinet-lib
  aber nicht gibt, eine Option einer alten Compilerversion, eine Speicheradresse vom falschen
  Rechner. Erst der Compiler oder der Emulator merkt es, und Sie müssen die Meldung zurücktragen.
- **Versionen von Hand.** `spiel_v3.c`, `spiel_v3_fix.c`, `spiel_v4_final.c`... Wenn ein "Fix"
  etwas kaputt macht, das gestern lief, gibt es keine genaue Aufzeichnung, was sich geändert hat.

Weiterhin gut für: einen Begriff erklären, ein kurzes Stück Code, eine zweite Meinung. Und auf
Ihrem Rechner läuft nichts, was Sie nicht selbst starten.

## Stufe 2: der Agent im Terminal, mit den Kits und der Schleife

Der nächste Schritt war ein **Agent**: eine KI (hier Claude Code), die in einem Terminal **auf dem
Rechner** läuft und Werkzeuge benutzen darf: eine Datei lesen, eine Datei ändern, einen Befehl
ausführen. Sie arbeitet in einer Schleife:

```
  Ziel ("der C64-Client soll den Punktestand zeigen")
    |
    v
  Dateien lesen -> Datei ändern -> Befehl ausführen -> Ausgabe lesen -> entscheiden -> (nochmal)
                                   make                Compilerfehler
                                   make shot           build/shot.png (Einheit 1)
                                   ein Testskript      PASS/FAIL + Logs
```

Drei Dinge rund um den Agenten haben das möglich gemacht:

- **Die Entwicklungskits.** `tools/setup-linux.sh` baut jedes Werkzeug aus dem Quelltext in einer
  *festgelegten* Version, in das `opt/` des Kits. Dieselben Befehle ergeben auf jedem Rechner
  dieselben Werkzeuge. Das Wissen der KI muss also nicht zu "was halt installiert ist" passen.
- **`make shot`** (Einheit 1): Der Emulator läuft ohne Fenster, die Tastendrücke kommen aus einem
  Skript, und das letzte Bild wird ein PNG, das der Agent lesen kann. Der Agent prüft seine Arbeit
  selbst.
- **git**: Jede Version ist ein Commit mit einer Nachricht. `git diff` zeigt genau, was sich
  geändert hat, und `git revert` nimmt eine Änderung zurück. Die `CLAUDE.md`-Dateien der Kits und
  Projekte sind die Langzeitnotizen: Regeln, die aus Fehlern entstanden sind (zum Beispiel "nie
  `pkill -x fujinet`", Einheit 4). Der Agent liest sie zu Beginn jeder Sitzung.

Die Grenze: Der Agent sieht den **Anfang** (das Programm) und das **Ende** (ein Bild, ein Log),
aber nicht, was dazwischen passiert. Das ist, als ob man einen Fehler am Auto anhand eines Fotos
von der Ziellinie finden soll. "Der Bildschirm bleibt schwarz": Hängt das Programm in einer
Schleife? Ist der Netzwerkaufruf fehlgeschlagen? Ist es nie gestartet? Der Agent muss raten,
`printf`s einbauen und es noch einmal laufen lassen.

## Stufe 3: MCP, der Agent an den Reglern der laufenden Maschine

**MCP** (Model Context Protocol) ist ein offener Standard, um eine KI-Anwendung mit Werkzeugen zu
verbinden. Ein **MCP-Server** ist ein kleines Programm, das *Tools* anbietet: jedes hat einen Namen,
eine Beschreibung in normalen Worten und ein Schema für seine Argumente. Die KI-Anwendung (der
*Client*) startet den Server und spricht mit ihm **JSON-RPC 2.0**: ein JSON-Objekt pro Zeile, auf
stdin und stdout des Servers.

Seit Dezember 2026 hat jedes Kit `make mcp` und einen MCP-Server. Für den Atari:

```
  Claude Code  <- JSON-Zeilen, stdin/stdout ->  tools/xl_mcp.py       (der MCP-Server, .mcp.json)
                                                     |  Unix-Socket build/mcp/ctl.sock
                                                     v
                                                tools/xl_ctl.py       (hält atari800 am Laufen)
                                                     |  Pipes: Befehle hinein, Antworten heraus
                                                     v
                                                der Monitor von atari800  (derselbe wie in B10)
```

Ein Gespräch beginnt immer gleich (echte Zeilen aus dem Atari-Kit, gekürzt):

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

- `id` ordnet jede Antwort ihrer Frage zu; eine Zeile ohne `id` ist eine *Benachrichtigung* (ohne
  Antwort).
- Die KI liest die **Beschreibungen** aus `tools/list`, um zu entscheiden, welches Tool passt. Eine
  ungenaue Beschreibung ergibt einen verwirrten Agenten, so wie ein ungenaues Datenblatt einen
  verwirrten Ingenieur.
- Der Server übersetzt: Aus `read_memory` wird der passende Befehl des Monitors, und dessen
  Antwort geht als Text zurück.

Jedes Kit verbindet seinen Server auf eigene Art mit seinem Emulator, aber für die KI sehen alle
gleich aus:

| Kit | Der MCP-Server spricht mit |
|---|---|
| Atari XL | dem Monitor von atari800 über Pipes (ein kleiner Kit-Patch ergänzt Tasten und Bildschirmfotos) |
| C64 | dem Binär- und dem Remote-Monitor von VICE (TCP-Ports 6530, 6531) |
| CPC | dem *eigenen* MCP-Server des Emulators (CPCSyntaxError hat einen eingebaut, über HTTP) |
| Apple II | der Debugger-Engine von FujiNet Go, über ein kleines C-Programm (`tools/a2ctl.c`) |
| ZX Spectrum | einem Steuer-Socket, den der Fuse-Patch des Kits ergänzt |
| Sinclair QL | `tools/qlmcp.c`, in sQLux hineinübersetzt, über einen Unix-Socket |
| Atari ST | dem Debugger von Hatari, über Pipes |
| PC | dem GDB-Stub von 86Box (dem Protokoll des GNU-Debuggers) |

Was sich ändert: Der Agent muss nicht mehr raten, was zwischen Start und Bild passiert ist. Er kann
**die Maschine anhalten, wo er will, und hineinsehen**: einen Haltepunkt setzen, Register und
Speicher lesen, Befehl für Befehl weitergehen und sie dann weiterlaufen lassen. Das haben Sie in
B10 von Hand gemacht, jetzt stellt der Agent die Fragen, so viele er braucht.

## Die drei Stufen nebeneinander

| | 1: Chat | 2: Agent + Schleife | 3: Agent + MCP |
|---|---|---|---|
| Wer schreibt den Code | KI, Sie fügen ihn ein | KI, in den Dateien | KI, in den Dateien |
| Wer übersetzt und startet | Sie | der Agent (`make`, `make shot`) | der Agent |
| Was die KI sieht | was Sie einfügen | Fehler, Logs, das letzte Bild | dazu Register, Speicher, Haltepunkte - während es läuft |
| Versionen | Dateinamen | git-Commits | git-Commits |
| Eine Runde | Minuten, von Hand | Sekunden bis eine Minute | eine einzelne Frage: Millisekunden |
| Typischer Fehler | erfundene Details, die niemand prüft | die Blackbox zwischen Start und Bild | zu viel Vertrauen in "PASS" (siehe unten) |

## Was Ihre Aufgabe bleibt

- **Entscheiden**, was gebaut wird, und "nein" sagen zu einer Änderung, die Sie nicht verstehen.
- **Prüfen.** Eine Zusammenfassung ist kein Beweis. Ein echtes Beispiel vom 2026-12-09: Der
  RGB-Test zeigte für alle vier Clients "PASS" und endete trotzdem mit dem Status 1. Zeile und
  Status kamen aus zwei verschiedenen Prüfungen, und eine davon war falsch. Sehen Sie sich die
  Belege an (das Log, das Bild, die Bytes), nicht nur das Urteil, egal ob es von einem Skript oder
  einer KI kommt.
- **Die echte Hardware.** Emulatoren beweisen die Logik; Timing, Spannungen und Wackelkontakte zeigen
  sich erst am Tisch (B9, B11).
- **Grenzen.** Ein Agent führt Befehle auf *Ihrem* Rechner aus. Geben Sie ihm Regeln: welche Ordner
  er anfassen darf, kein `sudo`, fragen, bevor etwas den Rechner verlässt (ein `git push`, eine
  Nachricht). Für jedes Projekt in diesem Kurs sind diese Regeln aufgeschrieben.
- **Verstehen.** Wenn die KI morgen verschwindet, muss der Code trotzdem Ihrer sein. Dafür ist
  dieser Kurs da.

## Übung 1: Seien Sie die Stufe-1-Schleife (15 min)

**Zuerst die Vorhersage** (`notes/16.md`): Wie viele einzelne Schritte braucht ein Mensch für *eine*
Runde in Stufe 1, von "der Chat hat mir Code gegeben" bis "der Chat weiß, was schiefging"? Zählen
Sie jedes Kopieren, jeden Befehl, jedes Fenster.

Dann machen Sie eine Runde, ohne KI:

```sh
cd ../development-kit-atari-xl-and-fujinet
# in samples/hello.c das ; am Ende der ersten printf(...)-Zeile löschen
make                            # den Fehler lesen: Datei, Zeile, Meldung
git checkout samples/hello.c    # rückgängig machen
make                            # und die gute Version wieder bauen
```

Schreiben Sie die genaue Fehlerzeile auf. Welche Zeilennummer nennt sie, und in welcher Zeile haben
Sie den Fehler gemacht? (Der Compiler merkt das fehlende `;` erst, wenn die nächste Zeile beginnt.)
In Stufe 1 würden Sie das in den Chat kopieren. In Stufe 2 liest der Agent es selbst. Welchen Teil
würde ein Mensch beim Beschreiben am ehesten weglassen, und was würde die KI dann raten?

## Übung 2: Regeln aus Fehlern (15 min)

Öffnen Sie `../development-kit-atari-xl-and-fujinet/CLAUDE.md`. Finden Sie drei Regeln, die es
offensichtlich gibt, weil einmal etwas schiefging (achten Sie auf Daten und "happened"). Zu jeder:
Was ging schief, und was hätte ein Agent ohne diese Notiz getan?

## Übung 3: MCP von Hand (30 min)

Jetzt sind Sie der KI-Client. `tools/mcp_talk.py` startet einen MCP-Server, schickt die Begrüßung
und Ihre Tool-Aufrufe und zeigt jede Zeile in beide Richtungen.

Starten Sie in einem **zweiten Terminal** den Atari ohne Fenster (Ports 9996/8002, Einheit 4) und
lassen Sie ihn laufen:

```sh
cd ../development-kit-atari-xl-and-fujinet
make mcp MCP_HIDDEN=1 NETSIO_PORT=9996 WEB_PORT=8002
```

Im ersten Terminal, in diesem Ordner:

```sh
T="tools/mcp_talk.py ../development-kit-atari-xl-and-fujinet/tools/xl_mcp.py"
$T                              # die Begrüßung und die Liste der Tools
$T status screen_text           # was steht auf dem Bildschirm? (aus dem Speicher des Atari gelesen, kein Bild)
```

Jetzt erwischen Sie das Programm auf frischer Tat. Der Atari spricht mit allen seinen Geräten über
eine einzige Routine des Betriebssystems, SIOV bei `$E459`. Vor jedem Aufruf füllt das Programm den
**Geräte-Steuerblock** (DCB) bei `$0300`. Die FujiNet ist das Gerät `$70`.

**Vorhersage:** `hello.c` zeigt die Version und die IP-Adresse der FujiNet. Welche Art Befehl schickt
es an die FujiNet (lesen oder schreiben)? Wie viele Bytes erwarten Sie ungefähr zurück?

```sh
K=../development-kit-atari-xl-and-fujinet
$T start_program "{\"labels\": \"$K/build/hello-c.lbl\"}" \
   breakpoint '{"action": "add", "addr": "$E459", "condition": "MEM:300=70"}' \
   continue wait_for_stop '{"timeout_ms": 8000}' \
   read_memory '{"addr": "$0300", "length": 12}'
```

Entschlüsseln Sie die 12 Bytes (ab `$0300`: Gerät, Einheit, Befehl, Richtung `$40` = lesen / `$80`
= schreiben, Pufferadresse (2 Bytes), Timeout, (unbenutzt), Länge (2 Bytes), zwei Parameterbytes).
Vorsicht: Der 6502 speichert 16-Bit-Zahlen Little-Endian (B3). Dann alles beenden:

```sh
$T quit
make -C ../development-kit-atari-xl-and-fujinet stop
```

## Übung 4: dasselbe von Hand (freiwillig, nach B10)

`start_program` hat eine Zeile mit `LABELS ADD` ausgegeben, und `breakpoint` zeigte "the monitor's
table". Das sind Befehle des atari800-Monitors, dieselben wie in B10. Setzen Sie denselben
Haltepunkt selbst im Monitor (`tools/a8.sh`, `B`-Befehle) und vergleichen Sie. Was nimmt der
MCP-Server dem Agenten ab, das Sie selbst tun mussten?

## Kontrollfragen

1. Wo steht in Stufe 1 die Wahrheit über die aktuelle Version Ihres Programms? Wo in Stufe 2?
2. Nennen Sie eine Frage zu einem laufenden Programm, die `make shot` nicht beantworten kann, MCP
   aber schon.
3. Warum sind die *Beschreibungen* der Tools in `tools/list` so wichtig?
4. Der Test zeigte viermal PASS und endete mit 1. Worauf verlassen Sie sich, und was prüfen Sie als
   Nächstes?
5. Wofür ist Stufe 1 auch mit einem Agenten noch gut?

## Wenn Sie nicht weiterkommen

Einheit 1 (die Schleife), B10 (der Monitor), B3 (Byte-Reihenfolge), B6 (Protokolle: JSON-RPC ist
"ein Protokoll von Hand" wie HTTP). Die `CLAUDE.md` des Kits, Abschnitt "MCP". Der MCP-Standard
selbst: modelcontextprotocol.io.
