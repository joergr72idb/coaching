# Einheit 4: Ports und Instanzen - warum der laufenden BBS nie etwas passiert ist

Die Blues BBS läuft rund um die Uhr auf diesem PC, mit echten Anrufern und ihren Daten. Auf demselben PC
werden die Entwicklungskits, die Testinstanz der BBS, Retro Game Battle, Quest of the Four, NEON GRID
und der FujiNet-CPC-Emulator ständig gestartet, gestoppt und neu gestartet. Nichts davon hat die BBS
lahmgelegt. In dieser Einheit geht es um die Regeln, die das möglich machen. Antworten kommen nach
`notes/04.md`.

> **Seit Dezember 2026** läuft die BBS nicht mehr dauerhaft: Der geplante Start wurde
> abgesagt. Wenn sie gestartet wird, benutzt sie dieselben Ports wie vorher, also gilt hier alles
> weiter - lesen Sie "läuft rund um die Uhr" als "lief rund um die Uhr".

## Die Idee: Alles, was läuft, hat eine Adresse

Programme, die über das Netzwerk reden, sitzen auf einem **Port**: einer Zahl von 1 bis 65535 auf dem
PC. Auf einem bestimmten Port (und Protokoll, TCP oder UDP) kann immer nur ein Programm lauschen.
Daraus folgen zwei Regeln:

1. **Jedes Projekt bekommt eigene Ports.** Wollen zwei denselben, scheitert der zweite - oder schlimmer,
   er verbindet sich mit dem falschen Partner.
2. **Stoppen Sie genau Ihre eigene Instanz**, nie "alle Programme namens fujinet".

## Die Port-Tabelle (aus der Dokumentation der Projekte)

Die Karte, wie sie beim Schreiben dieser Einheit war (05.12.2026), für die Übungen. Alle Projekte und
Ports seitdem: [PORTS.md](../PORTS.md).

| Port | Protokoll | Wer | Hinweis |
|---|---|---|---|
| 6502 | TCP | **laufende BBS** (Telnet), außerdem standardmäßig RGB und Retro Tron Battle | die BBS ist ins Internet weitergeleitet |
| 6503 | TCP | Testinstanz der BBS | `make test` baut mit `-DBBS_PORT=6503` |
| 9997 | UDP | **laufende BBS**: NetSIO zwischen atari800 und ihrem FujiNet-PC | auch der Standard des Atari-Kits! |
| 9998 | UDP | NetSIO der BBS-Testinstanz | |
| 9996 | UDP | das Atari-Kit, wenn die BBS läuft (`NETSIO_PORT=9996`) | |
| 8000 / 8001 | TCP | Weboberfläche von FujiNet-PC: laufende BBS / BBS-Test | der Standard des Atari-Kits ist ebenfalls 8000 |
| 8002 | TCP | die Weboberfläche des Atari-Kits neben der BBS | |
| 1541 | TCP | das C64-Kit (VICE zu FujiNet-PC) | seine Weboberfläche: 8001, wie die BBS-Testinstanz! |
| 6520 | TCP | der VICE-Monitor des C64-Kits während `make shot` | |
| 6128 | TCP | die Emulator-API des CPC-Kits während `make shot` | |
| 1985 / 8010 | TCP | FujiNet CPC: BoIP / Weboberfläche | `tools/fujinet-pc.sh` |
| 1985 / 64001 | TCP | das Apple-II-Kit (FujiNet Go), fest | **dieselbe 1985** wie beim FujiNet CPC |
| 6540 / 8540 / 8541 | TCP | Quest of the Four: Retro-Clients / WebSocket (reserviert, noch unbenutzt) / Web | gewählt, weil nichts anderes sie benutzte |
| 8765 | TCP | NEON GRID, und der Test-Webserver des CPC-Kits (`make www`) | **beide nehmen sie standardmäßig** |
| 8080 | TCP | HTTP-Polling von RGB ("Protocol 2") | **seit 2026-12 auch die Web-App dieses Kurses** |

## Die Geschichte hinter `check-ports` (2026-11-15)

Das Atari-Kit und die laufende BBS benutzten beide den NetSIO-Port 9997. Neben der BBS gestartet,
**verband sich der FujiNet-PC des Kits mit dem atari800 der BBS**. Dann, als nur der atari800 der BBS
gestoppt war, startete die `run-fujinet`-Schleife der BBS ihren eigenen FujiNet-PC neu - der sich mit
**dem atari800 des Kits** verband. Ein schwarzer Bildschirm, und zwei Systeme verheddert.

Die Lösung ist `../development-kit-atari-xl-and-fujinet/tools/check-ports`: Bevor das Kit startet,
verweigert es den Start, wenn

- ein anderes Programm auf seinem Webport lauscht,
- schon etwas seinen NetSIO-UDP-Port belegt (ein anderer atari800),
- ein anderer FujiNet-PC für diesen Port *eingestellt* ist (er würde sich nach einem Neustart
  verbinden).

Deshalb steht in Einheit 1 `NETSIO_PORT=9996 WEB_PORT=8002`.

## Übung 1 - wer lauscht gerade? (nur lesen)

```sh
ss -ltnup 2>/dev/null | grep -E ':(6502|6503|9996|9997|9998|8000|8001|8002|1541|1985|8010|6540|8765|8080)\b'
```

(`-l` lauschend, `-t` TCP, `-u` UDP, `-n` Zahlen, `-p` das Programm, wo Sie es sehen dürfen.)

1. Welche der Ports aus der Tabelle sind gerade belegt? Ordnen Sie jede Zeile einem Projekt zu.
2. Ist die laufende BBS dabei? Welche ihrer Ports sehen Sie?
3. **Vorhersage:** Sie tippen im Atari-Kit `make run` ohne die Port-Einstellungen. Was sagt
   `check-ports`, und warum ist das gut?

## Übung 2 - `check-ports` lesen

Öffnen Sie `../development-kit-atari-xl-and-fujinet/tools/check-ports`. Finden Sie:

1. Die Funktion, die herausfindet, wer einen Port belegt. Welche zwei Werkzeuge probiert sie, und
   warum zwei?
2. Wo sie den *eigenen* FujiNet-PC des Kits zulässt. Wie unterscheidet sie "unseren" von "einem
   fremden"?

## Teil 2: den Richtigen stoppen

Der verlockende Befehl ist `pkill fujinet` oder `pkill atari800`. Auf diesem PC würde das auch die
laufende BBS stoppen. Die BBS hat stattdessen `tools/inst.sh`:

```sh
tools/inst.sh live|test fujinet|atari800|stop
```

Es findet Prozesse daran, **wo sie gestartet wurden** (`/proc/<pid>/cwd`), und bei atari800 an ihrem
NetSIO-Port in der Befehlszeile. Erst dann stoppt es sie.

Eine Falle mit derselben Wurzel: `pgrep -f muster` durchsucht die Befehlszeile jedes Prozesses,
**einschließlich seiner eigenen Shell**. `pkill -f fujinet`, aus einem Skript heraus aufgerufen, dessen
Befehlszeile "fujinet" enthält, beendet dieses Skript. Das ist der KI in diesem Projekt am 2026-12-05
passiert: Der Befehl hat ihre eigene Shell beendet. Der Trick in `inst.sh`: `pgrep -f '[r]un-fujinet'` -
das Muster `[r]un` passt auf "run", aber der Text `[r]un` in der Befehlszeile selbst passt nicht darauf.

## Übung 3 - sicher stoppen (nur lesen)

1. Lesen Sie `../atari-fujinet-berlin-blues-bbs/tools/inst.sh`. Was findet `loop()`, und warum muss es
   **vor** FujiNet-PC gestoppt werden? (Tipp: `run-fujinet` startet FujiNet-PC neu, wann immer es sich
   beendet.)
2. Erklären Sie den Trick mit `[r]un-fujinet` mit eigenen Worten. Probieren Sie es harmlos aus:

   ```sh
   pgrep -af 'sleep 600'                           # start nothing first: what does it find?
   bash -c "pgrep -af 'sleep 600'; true"           # and from inside a shell started with that text?
   bash -c "pgrep -af '[s]leep 600'; true"         # and now?
   ```

   (Die Kommentare: Starten Sie vorher nichts - was findet es? Und aus einer Shell heraus, die mit
   diesem Text gestartet wurde? Und jetzt?) pgrep listet sich nie selbst. Die Falle ist die **Shell
   drumherum**: ein Skript oder ein `bash -c`, dessen eigene Befehlszeile das Muster enthält.

## Übung 4 - Ihren eigenen planen

Sie beginnen ein neues Projekt, das einen Telnet-Port und einen Webport braucht. Wählen Sie zwei Zahlen
aus den Lücken der Tabelle und schreiben Sie auf, wie Sie prüfen würden, dass sie frei sind, bevor Ihr
Programm startet.

## Kontrollfragen

1. Warum kann sich ein FujiNet-PC überhaupt "mit dem falschen Atari verbinden"? Was entscheidet die
   Portnummer von NetSIO?
2. Die Tabelle hat vier Überschneidungen: 8001, 1985, 8765 und 8080. Wählen Sie eine: Was passiert, wenn
   beide gleichzeitig laufen? Wie würden Sie es herausfinden, ohne es auszuprobieren, und wie würden
   Sie es dauerhaft beheben?
3. Warum schaut `inst.sh` auf das Arbeitsverzeichnis eines Prozesses und nicht nur auf seinen Namen?
4. Welchen einen Befehl werden Sie auf diesem PC nie tippen, und warum?

## Wenn Sie nicht weiterkommen

`../atari-fujinet-berlin-blues-bbs/CLAUDE.md` (die Regeln der laufenden BBS) und die `CLAUDE.md` des
Atari-Kits ("Ports"). Schreiben Sie auf, welchen Port oder Prozess Sie nicht zuordnen konnten.
