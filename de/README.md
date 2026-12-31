<img src="../web/static/logo-256.png" alt="Coaching - von den Bits an" width="160" align="right">

# Coaching - verstehen, was gebaut wurde

> **Mit KI gemacht:** Der größte Teil dieses Kurses entstand zusammen mit Claude, dem KI-Assistenten von
> Anthropic: viel vom Text, den Übungen und der Web-App. Die Idee, das Testen und die Entscheidungen, was
> hineinkommt, sind meine. Wenn Sie Ihre Zeit lieber nicht mit KI-gestützter Arbeit verbringen, ist das
> völlig in Ordnung - danke fürs Vorbeischauen!

Ein Kurs für Auszubildende, aufgebaut auf echten
Retro-Projekten - und eine Auffrischung für den Trainer. Ziel: die Projekte so gut verstehen, dass
man sie ändern, Fehler darin finden und sie erklären kann, auch ohne KI-Assistenten.

Warum dieser Kurs Retro-Computer nutzt und wie alle Projekte zusammenpassen: [WHY.md](WHY.md).

**Beginnen Sie mit der [INTRO.md](INTRO.md)** (was die Projekte sind, die Regeln), dann die
Grundlagen, dann die Einheiten. Jede Lektion: Erklärung -> etwas selbst tun -> Fragen, um das
Verständnis zu prüfen. Antworten und eigene Notizen kommen nach `notes/` (`notes/B1.md` ... für die
Grundlagen).

## Überblick

| Teil | Lektionen | Worum es geht |
|---|---|---|
| [Grundlagen](#grundlagen-zuerst) | B1-B11 | Zahlen, Logik, Bytes, Rechnen, wie ein Computer funktioniert, Netzwerke; Spannungspegel, Datenblätter, sicheres Arbeiten am Tisch; 6502-Assembler; der Logikanalysator |
| [Programmieren](#programmieren-ein-programm-dreimal-p1-nach-b5-p3-nach-b10) | P1-P3 | ein Programm in BASIC, C und Assembler |
| [Praxis](#praxis-ein-arduino-uno-auf-dem-tisch-h1-nach-b1-h4-nach-h3) | H1-H4 | ein Arduino Uno mit LEDs, einem Taster, einem Schieberegister, einer Hex-Anzeige |
| [Digitallabor](#digitallabor-der-digitrainer-im-browser-d1-nach-b2-dann-der-reihe-nach) | D1-D9 | von Drähten und Gattern zum Addierer, einer ALU, einem Zustandsautomaten, einem Vergleicher und einem Multiplexer |
| [Die Rechner](#die-rechner-nach-b5) | S1-S9 | eine Lektion pro Rechner: Atari 800XL, C64, CPC 6128, Apple IIe, QL, Atari ST, IBM PC/AT, ZX Spectrum, Amiga |
| [Einheiten](#plan) | 1-35 | die echten Projekte (1-16), dann Arbeiten wie ein Projektteam (17-35): sudo, Tags, drei Systeme, Tests, Veröffentlichen, Anleitungen, die Workbench, ein Programm auf neun Maschinen, der Blick in ein laufendes Programm, ein Netzwerk durch ein serielles Kabel, die OSI-Schichten, Tests, die selbst Tasten drücken, ein Programm ohne seinen Quelltext, ein zweiter Prozessor, der Ihr Bild übermalt, ein Chip, dessen Register man nicht lesen kann, ein Fehler, den man durch Messen findet, ein Netzwerkadapter aus zwei Platinen, ein Server und seine Schummler, was „getestet" wirklich heißt |

68 Lektionen, alle auf Englisch und Deutsch (`de/`), jede mit einer Notizvorlage und einem Trainerblatt.

## Im Browser

```sh
python3 web/serve.py                        # öffnet http://127.0.0.1:8080 - Lektionen, Ihre Notizen daneben
python3 web/serve.py --add-user NAME        # ein Konto im Terminal anlegen (--role trainer für einen Trainer)
python3 web/serve.py --list-users
```

Alle melden sich an. Beim ersten Start gibt es noch keine Konten, und die Seite fragt nach dem Konto
des Trainers; der Trainer legt dann auf der Trainerseite die Konten der Auszubildenden an. Die
Trainerseite zeigt außerdem den Fortschritt und die Notizen aller, setzt Passwörter neu und blendet
in jeder Lektion das Trainerblatt ein. Die Notizen und "erledigt"-Haken jeder Person liegen in
`data/coaching.sqlite3` (nicht in Git), so kann man sich abmelden und später dort weitermachen, wo
man aufgehört hat; `notes/*.md` bleiben die leeren Vorlagen. Die Lösungen einer Lektion öffnen sich,
sobald Ihre Notizen dazu etwas enthalten. Die Lektionen S1-S9 und die Übungen von B10 haben Start-Knöpfe: Der Emulator öffnet sich mit den richtigen Einstellungen in einem eigenen Fenster, mit einem Terminal daneben (`web/launch.py` - eine feste Liste, ein Lauf pro Knopf). Die Flaggen schalten zwischen Englisch und Deutsch um
(`de/`); empfohlen ist, die Übungen auf Englisch durchzuführen. Es wird nur Python 3 gebraucht, nichts
zu installieren.

**Ein neues Notebook:** dieses Repository klonen, dann legt `tools/prepare.sh --setup --desktop`
jedes Projekt, das der Kurs benutzt, daneben (`--list` zeigt welche), baut die Kits und legt einen
Menüeintrag "Coaching" an. Die Kits kommen mit `get-kits.sh` aus retro-getting-started, jedes bei
seinem neuesten Tag, so wie für alle anderen auch; `--workbench` fügt VS Code mit der Retro Workbench
hinzu (`get-workbench.sh`). Jederzeit erneut ausführbar, um zu aktualisieren; Ihre Notizen fasst es
nie an.

**Ein Kurs zu einem anderen Thema:** Die Web-App weiß nichts über Retro-Computer - Gruppen,
Menüseiten und Titel kommen aus `course.json`. [framework/](framework/README.md) enthält einen
leeren Kurs als Ausgangspunkt, eine Einrichtungsanleitung, eine Anleitung zum Schreiben von
Lektionen von Hand ([framework/LESSONS.md](framework/LESSONS.md), beide auch auf Deutsch unter `de/framework/`) und
`framework/coursetool.py` (`new`, `lesson`, `check`, `update`, `logo`).

## Grundlagen (zuerst)

| # | Lektion |
|---|---|
| B1 | [Zahlensysteme](basics/B1-number-systems.md) - dezimal, binär, hexadezimal |
| B2 | [Boolesche Algebra](basics/B2-boolean-logic.md) - Gatter, Wahrheitstabellen, De Morgan, low-aktiv, eine echte Schaltung aus dem FujiNet CPC |
| B3 | [Bits und Bytes](basics/B3-bits-and-bytes.md) - Masken, Schieben, Bytereihenfolge, ASCII und seine Verwandten |
| B4 | [Rechnen](basics/B4-arithmetic.md) - binär addieren, Überlauf, Zweierkomplement, BCD |
| B5 | [Wie ein Computer arbeitet](basics/B5-how-a-computer-works.md) - CPU, Bus, Speicheraufteilung, ein 6502-Programm von Hand |
| B6 | [Netzwerke](basics/B6-networks.md) - IP, Ports, TCP/UDP, Protokolle, HTTP von Hand |
| B7 | [Spannung und Logikpegel](basics/B7-voltage-and-logic-levels.md) - ohmsches Gesetz, wann eine 1 eine 1 ist, 5 V gegen 3,3 V, Pegelwandler, Pull-ups |
| B8 | [Schaltpläne und Datenblätter](basics/B8-schematics-and-datasheets.md) - Symbole, Pins zählen, ein Datenblatt lesen (74LVC245A), der CPC-Port |
| B9 | [Praxis](basics/B9-safe-hands-on.md) - Regeln am Tisch, das Multimeter, Reihenfolge beim Einschalten, Inbetriebnahme in Stufen (mit dem Trainer) |
| B10 | [Assembler](basics/B10-assembly.md) - erste 6502-Programme im Debugger des Emulators: Einzelschritt, Flags, Schleifen, der Bildschirm, Unterprogramme (`tools/a8.sh`, `asm/`) |
| B11 | [Der Logikanalysator](basics/B11-logic-analyser.md) - Abtasten, Speicher, Trigger, ein serielles Byte aufgezeichnet und decodiert, den ROM-Zugriff des CPC lesen (mit dem Trainer) |

Lösungen: [basics/answers.md](basics/answers.md) - erst nach dem Versuchen. B10 braucht das
Atari-Entwicklungskit neben diesem Ordner.

## Programmieren: ein Programm dreimal (P1 nach B5, P3 nach B10)

| # | Lektion |
|---|---|
| P1 | [BASIC](programming/P1-basic.md) - Zeilen, die zehn Wörter, `PEEK`/`POKE`; das Beispielprogramm (den Bildschirm 4-mal füllen, mit Zeitmessung), Atari gegen C64 |
| P2 | [C](programming/P2-c.md) - cc65, Typen, Zeiger; das Beispielprogramm übersetzt: 60-mal schneller |
| P3 | [Assembler und C](programming/P3-assembly-and-c.md) - das Beispiel von Hand, Takte zählen, die Ausgabe des Compilers lesen, ein C-Programm mit einer Assembler-Funktion |

Das Beispielprogramm in allen Formen liegt in `prog/`; `tools/a8.sh` baut und startet es (`bas` für das
BASIC-Listing). Lösungen: [programming/answers.md](programming/answers.md).

## Praxis: ein Arduino Uno auf dem Tisch (H1 nach B1, H4 nach H3)

| # | Lektion |
|---|---|
| H1 | [Binär zählen](hands/H1-binary-leds.md) - 8 LEDs zählen 0-255, der serielle Monitor in DEC/HEX/BIN; Widerstände; die Port-Register auf dem Logikanalysator |
| H2 | [Bits und ein Taster](hands/H2-bits-and-button.md) - Pull-up, active low, Flanken; Prellen auf dem Analysator und Entprellen; Bitmasken |
| H3 | [Weniger Leitungen](hands/H3-shift-register.md) - der 74HC595 nach Datenblatt: Schiebe- und Speicherregister, 3 Leitungen statt 8, als SPI dekodiert |
| H4 | [Hex auf zwei 7-Segment-Anzeigen](hands/H4-hex-display.md) - gemeinsame Anode oder Kathode per Test, zwei 595 in einer Kette, die Segmenttabelle; Ausblick aufs MFA |

Die Sketche liegen in `arduino/` (Arduino IDE, Board Arduino Uno). Lösungen: [hands/answers.md](hands/answers.md).

## Digitallabor: der DigiTrainer im Browser (D1 nach B2, dann der Reihe nach)

| # | Lektion |
|---|---|
| D1 | [Erste Kabel](digital/D1-first-wires.md) - Schalter, LEDs, ein Byte; ein versorgter 74LS04, Buchsen- und Pin-Nummer; fehlendes GND, offene TTL- und CMOS-Eingänge, Kurzschlüsse - gefahrlos ausprobiert |
| D2 | [Vier Gatter auf einmal](digital/D2-gates.md) - UND, XOR, NAND, NOR in einem Aufbau; die eigenwillige Belegung des 74LS02; der Schaltplan; kein ODER auf dem Board, also ODER auf drei Arten; XOR aus vier NANDs |
| D3 | [Rechnen mit Gattern](digital/D3-adder.md) - Halbaddierer, Volladdierer mit Übertrag nur aus NANDs, ein 2-Bit-Addierer auf der 7-Segment-Anzeige; Parität, Mehrheit, das Latch; wie langsam ein Ripple-Übertrag ist |
| D4 | [Der Takt und ein Zähler](digital/D4-counter.md) - Takt von Hand und laufend, Flanken, der 74LS293 als 4-Bit-Zähler auf der Anzeige; Einfrieren mit dem Latch; bis 9 zählen mit dem asynchronen Reset, Glitches; ein Lauflicht |
| D5 | [Die ALU](digital/D5-alu.md) - der 74LS382: Addieren, Subtrahieren, XOR/ODER/UND auf 4 Bits; Übertrag hinein und hinaus, Borgen und das `SEC` des 6502; Übertrag gegen Überlauf |
| D7 | [Eine Ampel](digital/D7-traffic-light.md) - (nach D4) ein Zustandsautomat: Zähler = Zustand, Gatter = Lampen; Formeln aus der Zustandstabelle; Fußgänger, längere Phasen, Nachtbetrieb mit jedem Gatter des Boards |
| D8 | [Zahlen vergleichen](digital/D8-comparing.md) - (nach D5) gleich aus XOR + NOR, warum größer beim hohen Bit beginnt, ein Vergleicher aus A − B der ALU; die Hardware hinter `CMP`, `JZ`, `JC`; ein Zahlenschloss = ein Adressdecoder |
| D9 | [Der Multiplexer](digital/D9-multiplexer.md) - (nach D4) zwei Quellen, ein Ausgang; ein Bit aus drei NANDs; vier Bits auf vier Arten (NAND-NAND, NOR-NOR, UND-ODER); abtastende Anzeigen, der Mux als Lookup-Tabelle, Busse und Tri-State |

Der DigiTrainer läuft unter <https://manibecker.github.io/DigiTrainer/> (von Mani Becker, MIT-Lizenz); Beispielschaltungen in `digital/projects/`. Lösungen: [digital/answers.md](digital/answers.md).

## Die Rechner (nach B5)

| # | Lektion |
|---|---|
| S1 | [Atari 800XL](systems/S1-atari-800xl.md) - vier Chips, die Display List, Schattenregister |
| S2 | [Commodore 64](systems/S2-commodore-64.md) - VIC-II, SID, Farb-RAM, ein negatives `FRE(0)` |
| S3 | [CPC 6128](systems/S3-cpc-6128.md) - die zwei Adressräume des Z80, der Bildschirmaufbau, `EVERY` |
| S4 | [Apple IIe](systems/S4-apple-iie.md) - Slots, Soft Switches, der verschachtelte Bildschirm, der Monitor |
| S5 | [Sinclair QL](systems/S5-sinclair-ql.md) - innen 32 Bit, 1 MB, Multitasking, die FujiNet-ROM-Platine |
| S6 | [Atari ST](systems/S6-atari-st.md) - der 68000 mit 16-Bit-Bus, Big-Endian, Bomben, Bitplanes, ein Blick hinein mit dem Debugger |
| S7 | [IBM PC/AT](systems/S7-ibm-pc-at.md) - der offene Entwurf, Segment:Offset, die 640 KB, BIOS und DOS, ein FujiNet mit Treiber |
| S8 | [ZX Spectrum](systems/S8-zx-spectrum.md) - die ULA, Schlüsselwörter auf den Tasten, Attribute und Colour Clash, das Spectranet |
| S9 | [Amiga](systems/S9-amiga.md) - drei eigene Chips und Chip-RAM, der Copper, das Multitasking von Exec, Adresse 4, AROS; ein Blick hinein über den Debugger-Anschluss |

Jeder Rechner startet mit `tools/machine.sh atari|c64|cpc|apple2|ql|zx` direkt in sein BASIC (die
Kits neben diesem Ordner); `tools/machine.sh amiga` startet den Amiga in eine Shell, mit offenem Debugger-Anschluss;
`tools/machine.sh st` startet den Desktop des Atari ST, `tools/machine.sh pc`
startet den PC/AT mit DOS. Lösungen: [systems/answers.md](systems/answers.md).

**Für den Trainer:** [trainer/](trainer/README.md) - ein Blatt pro Lektion: Dauer, was mitzubringen
ist, der Einstieg, typische Fehler, und woran man merkt, dass es angekommen ist.

## Plan

Die Einheiten 1-16 nehmen je ein Projekt auseinander: wie es funktioniert, in Bytes und im Code. Die Einheiten 17-27
handeln von der Arbeit um die Projekte herum - was ein Setup darf, wie Versionen getestet und veröffentlicht werden,
wie man Anleitungen und Tests für andere schreibt, wie ein Programm auf allen neun Maschinen läuft, wie man einen Fehler findet, während es läuft, und wie man eine Verbindung vom Kabel aufwärts testet. Die meisten
von 17-27 benutzen `../retro-workbench` und `../retro-getting-started`.

| # | Einheit | Stand |
|---|---|---|
| 1 | [Die `make shot`-Schleife](units/01-make-shot-loop.md) - wie die KI ein Programm ohne Bildschirm "sieht" | begonnen 2026-11-16 |
| 2 | [Die Atari-Demo](units/02-atari-demo.md) - Display List, DLI, VBI, POKEY; eine Zeile ändern und zusehen | neu 2026-12-05 |
| 3 | [Git: Subtrees und Geschichte umschreiben](units/03-git-subtrees.md) - die Kits in RGB, eine Sandbox zum Ausprobieren | neu 2026-12-05 |
| 4 | [Ports und Instanzen](units/04-ports-and-instances.md) - warum der laufenden BBS nie etwas passiert ist | neu 2026-12-05 |
| 6 | [Die Blues BBS und CPC TELNET](units/06-bbs-and-telnet.md) - ein Anruf in Bytes: Telnet-Befehle, Zeilenenden, die Uhr, die überläuft | neu 2026-12-05 |
| 7 | [Quest of the Four](units/07-quest-protocol.md) - ein Protokoll, vier Rechner: Handshake, binäre Frames, der Plattform-Vertrag | neu 2026-12-05 |
| 8 | [NEON GRID](units/08-neon-grid-server.md) - ein Spielserver: faire Züge, ein gleichmäßiger Takt, sichere Passwörter | neu 2026-12-05 |
| 9 | [Retro Tron Battle](units/09-retro-tron-battle.md) - zwei Eingänge (TCP, HTTP-Polling), der Latenzausgleich, Lehren aus der Messe | neu 2026-12-05 |
| 10 | [Retro Game Battle](units/10-retro-game-battle.md) - Spiele als Plugins: das Münzrennen selbst schreiben | neu 2026-12-05 |
| 11 | [Atari XL MQTT](units/11-atari-mqtt.md) - MQTT von Hand aus BASIC, mit einem Schein-Broker (`tools/fake_broker.py`) | neu 2026-12-05 |
| 13 | [Das C64-Kit](units/13-c64-kit.md) - IEC über TCP, ASCII gegen PETSCII, Raster-IRQs | neu 2026-12-05 |
| 14 | [Das CPC-Kit](units/14-cpc-kit.md) - die Befehle des M4, Little-Endian-Bytes, die Speicheraufteilung | neu 2026-12-05 |
| 15 | [Das Apple-II-Kit](units/15-apple2-kit.md) - FujiNet im Emulator, ProDOS-Disketten, Raster ohne Farbregister | neu 2026-12-05 |
| 16 | [Drei Arten, mit einer KI zu programmieren](units/16-coding-with-ai.md) - Chat und Kopieren, der Agent mit der `make shot`-Schleife, MCP: der Agent an den Reglern des Emulators (`tools/mcp_talk.py`) | neu 2026-12-09 |
| 17 | [Root, sudo und „Permission denied"](units/17-root-and-sudo.md) - Benutzer und Besitzer, was `sudo` tut, warum die Setups nicht als root laufen, die `#`-Eingabeaufforderung in WSL | neu 2026-12-26 |
| 18 | [Tags und Releases](units/18-tags-and-releases.md) - Branch gegen Tag, die getesteten Stände der Kits, wie der neueste Tag gefunden wird (`sort -V`), ein Release mit `sha256sum -c` prüfen | neu 2026-12-26 |
| 19 | [Ein Skript, drei Systeme](units/19-one-script-three-systems.md) - Linux, macOS und WSL: die echten Fehler der Kits (`/private/var`, ein Ordner mit dem Namen eines Ziels, `sed -i`, Leerzeichen in Pfaden, CR LF) unter Linux nachgebaut | neu 2026-12-26 |
| 20 | [Testen in Schichten](units/20-testing-in-layers.md) - Unit, Integration, Ende zu Ende, von Hand: was jede findet; Code absichtlich kaputt machen (Mutationen), eine Lücke mit einem neuen Test schließen, Exit-Code gegen echte Prüfung | neu 2026-12-26 |
| 21 | [Veröffentlichen](units/21-going-public.md) - was ein öffentliches Repository zeigt (die ganze Geschichte), die Checkliste vom echten Umschalten, Lecks in alten Versionen, `.gitignore` zu spät, eine saubere Geschichte vor der Veröffentlichung, Lizenzen | neu 2026-12-26 |
| 22 | [Anleitungen für Fremde schreiben](units/22-docs-for-strangers.md) - was Leser wirklich tun, fünf Regeln aus den Änderungen der Anleitung nach dem WSL-Test, Fehlermeldungen als Dokumentation, eine echte Lücke finden, der schweigende Fremden-Test | neu 2026-12-26 |
| 23 | [Die Workbench als Kursumgebung](units/23-workbench-course-environment.md) - jeder Knopf ist ein Kit-Befehl (`retrokit.json`), ein Projekt mit zwei Maschinen von Hand, eine eingecheckte Referenz als Lösungsschlüssel, Maschinen vergleichen, Ignore-Muster und was sie verstecken | neu 2026-12-26 |
| 24 | [Ein Programm auf neun Maschinen](units/24-one-program-nine-machines.md) - der portable Kern und die Maschinenschicht, ein Projekt auf allen neun gebaut und aufgenommen, welche Regeln ein Compiler wirklich durchsetzt, drei Arten, wie ein Bildschirm kaputtgeht, eine Korrektur, die sich an die Regel hält | neu 2026-12-26 |
| 25 | [Im laufenden Programm](units/25-inside-a-running-program.md) - eine Variable ändert sich, und keine Zeile ändert sie: Label-Dateien, ein Haltepunkt auf ein Schreiben, derselbe Fehler auf dem C64 sichtbar und auf dem ST versteckt, beheben oder nur verschieben, der Inspektor der Workbench von C-Zeile zu C-Zeile, ein Problembericht, der nichts Privates verrät | neu 2026-12-28, überarbeitet 2026-12-29 |
| 26 | [Ein Netzwerk durch ein serielles Kabel](units/26-network-through-a-serial-cable.md) - SLIP von Hand, wer ein beschädigtes Paket bemerkt, ein echter TCP/IP-Stack auf dem emulierten ST, die Rechnung zu einer langsamen Leitung, ein Terminalserver aus den 1990ern und seine Einstellungen, drei echte Fälle mit ihren Irrwegen | neu 2026-12-28 |
| 27 | [Sieben Schichten, neun Maschinen](units/27-seven-layers-nine-machines.md) - das OSI-Modell mit unseren eigenen Projekten: ein echtes Spielpaket, Umschlag für Umschlag zerlegt, welcher Computer welche Schicht macht, vier echte Fehler von unten nach oben getestet, und wo das Modell nicht passt | neu 2026-12-28 |
| 28 | [Schreiben Sie einen Test, sehen Sie ihn scheitern, beheben Sie den Fehler](units/28-write-a-test-see-it-fail.md) - der Test vor dem Programm: eine Regel, drei Maschinen, rot auf zweien; ein Test, der zu früh grün ist, eine halbe Reparatur, die nur der ST glaubt, das Programm kaputt machen, um die Tests zu prüfen, rot ohne Fehler, die Testskripte der Workbench | neu 2026-12-29 |
| 29 | [Der rote Knopf](units/29-the-red-button.md) - in einem fertigen Programm ohne seinen Quelltext, wie mit dem Turbo-Freezer von 1987: die Leben durch Vergleichen finden, Zahlen, die anders gespeichert als angezeigt sind, einen einzigen Befehl abschalten, Nebenwirkungen eines Cheats, drei geänderte Bytes in der Datei, was man darf und wem ein Punkteserver glauben kann | neu 2026-12-29 |
| 30 | [Der zweite Maler](units/30-the-second-painter.md) - das Programm schreibt Rot, und der Amiga bleibt schwarz: wer zuletzt in einen Chip schreibt, der Copper und seine Liste, zwei Bytes, die das Bild dauerhaft ändern, eine Flagge ganz ohne CPU-Zeit, die Reparatur beim Eigentümer des Werts, ein Ton, der eine Oktave zu tief ist | neu 2026-12-30 |
| 31 | [Das neunte Bit](units/31-the-ninth-bit.md) - ein Glühwürmchen, das nie beim Mond ankommt, und ein Glockenton, der nur einmal erklingt: ein Wert in zwei Registern, eine Reparatur, die ein fremdes Sprite verschiebt, Bilder als Bytes, die Taste, die niemand loslässt, zwei Stimmen aus dem Terminal gespielt, ein Soundchip, den man nicht fragen kann, Schattenregister | neu 2026-12-30 |
| 32 | [Müll auf der Leitung](units/32-junk-on-the-line.md) - die Hälfte aller Antworten geht auf einem echten Notebook schief: Wetten vor der Messung, zu viele statt zu wenige Bytes, der Fehler im Programm nachgebaut, eine halbe Reparatur, die den Test besteht und ohne Fehlermeldung falsche Daten liefert, der Test, der sie gefunden hätte | neu 2026-12-31 |
| 33 | [Vier Drähte](units/33-four-wires.md) - ein serielles FujiNet aus einer ESP32-S3-Platine und einem RS232-Modul: Pegel und Drähte auf Papier, was das Flash-Werkzeug überschreibt und was nicht, ein Startprotokoll lesen, ins WLAN, Inbetriebnahme an einem alten PC, die Platine, die ewig startete | neu 2026-12-31 |
| 34 | [Traue nie dem Client](units/34-never-trust-the-client.md) - an der eigenen Kopie eines Bestenlisten-Servers schummeln, dann ihn bewachen: gültig oder wahr, ein Roboter, der alle hinauswirft, eine Regel, die Ehrliche trifft, ein Geheimnis, das keins ist, zwei Mauern gegen fremdes HTML, der Server als Schiedsrichter | neu 2026-12-31 |
| 35 | [Wer sagt das?](units/35-says-who.md) - fünf Arten von Behauptungen in einem README, eine Zahl, die abgeschrieben statt gezählt wurde, ein Test dafür, „keine Fehler gefunden" in einem leeren Protokoll, zwei verwechselte Platinen, Grenzen, die beim Lesen helfen | neu 2026-12-31 |

Empfohlene Reihenfolge: zuerst 4 (sie hält in allen anderen die Instanzen auseinander), dann 17 (bevor Sie selbst ein Setup starten), 1, 16, 2, 13, 14,
15 (die Kits), 11, 6, 9, 10, 7, 8, 3, 18 (nach 3), 19 (nach 17 und 18), 20 (nach 1 und 18), 21 (nach 3 und 18), 22 (nach 17), 23 (nach 1 und 18), 24 (nach 23), 25 (nach 16 und 23), 26 (nach B6 und S6), 27 (nach 7 und 26), 28 (nach 20 und 23), 29 (nach B10 und 25), 30 (nach S9 und 25), 31 (nach S2 und 25), 32 (nach 26), 33 (nach B9 und 26, mit 32), 34 (nach B6 und 7), 35 (nach 20 und 22).

Weitere Einheiten kommen dazu, wenn Fragen auftauchen.

## Wo was liegt

- Ports: [PORTS.md](PORTS.md) - jede Web-Oberfläche, jeder Spielserver, jede Emulator-Verbindung und jeder Testserver, und wo sich zwei einen Port teilen

- Atari-Kit: `../development-kit-atari-xl-and-fujinet` (Demo: `samples/demo.c`, `demo.s`, `demo.cfg`)
- C64- / CPC- / Apple-II-Kits: `../development-kit-*`
- Retro Game Battle: `../retro-game-battle` (Test ohne Hände: `tools/handsfree_test.sh`)
- Blues BBS: `../atari-fujinet-berlin-blues-bbs` (läuft seit Dezember 2026 nicht mehr dauerhaft; die Übungen benutzen die Testinstanz auf Port 6503)
- CPC TELNET: `../cpc-telnet`; Quest of the Four: `../quest-of-the-four`; NEON GRID: `../neon-grid`
- QL-Kit: `../development-kit-ql-and-fujinet` (öffentlich)
- Amiga-Kit: `../development-kit-amiga-and-fujinet` (öffentlich)
- PC-Kit: `../development-kit-pc-and-fujinet`; ZX-Spectrum-Kit: `../development-kit-zx-spectrum-and-spectranet` (beide öffentlich)
- Retro Workbench: `../retro-workbench` (die VS-Code-Erweiterung, ihre Tests und ihr Release; Einheiten 18-24); die Getting-started-Anleitung mit `get-kits.sh` und `get-workbench.sh`: `../retro-getting-started` (Einheiten 17-19, 21, 22); `tools/prepare.sh` benutzt beide
- Atari XL MQTT: `../atari-xl-mqtt`; Retro Tron Battle / Retro Game Battle: `../retro-tron-battle`, `../retro-game-battle`
- `tools/machine.sh`: die neun Rechner in einem Fenster, im BASIC, auf dem Desktop (der ST), in DOS (der PC/AT) oder in einer Shell (der Amiga) (S1-S9)
- `arduino/`: die Uno-Sketche von H1-H4 - `h1_count`, `h1_fast`, `h2_button`, `h2_debounce`, `h3_shift`, `h3_myshift`, `h4_segtest`, `h4_hex`
- `prog/`: das Beispielprogramm von P1-P3 - `fill.bas` (Atari), `fill64.bas` (C64), `fill.c`, `fillasm.s`, `fillmix.c` + `fillfn.s`; `tools/a8.sh` baut und startet Assembler, C und (mit `bas`) ein BASIC-Listing
- Atari-ST-Kit: `../development-kit-atari-st-and-sting`; der ST-Client von Quest of the Four: `../quest-of-the-four/clients/atarist`
- `tools/fake_broker.py`: ein Schein-MQTT-Broker auf 127.0.0.1:18830 für Einheit 11 (gibt aus, leitet nichts weiter)
- `tools/mcp_talk.py`: mit dem MCP-Server eines Kits von Hand sprechen und jede JSON-Zeile sehen (Einheit 16)
- `tools/project_tests.js`: führt die Tests eines Workbench-Projekts im Terminal aus, ohne VS Code (Einheit 28)
- `tools/make_logo.py`: macht das Logo in `web/static/` aus einem Foto (Pixelgrafik in den 16 Farben des C64; der Rahmen buchstabiert COACHING in Bits)
- `sandbox/` (nicht in Git): die Übungs-Repositorys aus Einheit 3, Übungskopien der Server von Quest, RTB und RGB (ihre Ergebnisse erreichen nie die echten Dateien)
- `de/`: die deutschen Übersetzungen, gleiche Pfade und Dateinamen wie das englische Original

## Danke

Dieser Kurs lehrt mit der Arbeit anderer. Danke an alle - viele haben sie verschenkt, manche über
Jahrzehnte:

**Direkt in den Lektionen benutzt**
- [DigiTrainer](https://github.com/ManiBecker/DigiTrainer) von Mani Becker: das Digitallabor D1-D9 im Browser.
- [LogicAnalyzer](https://github.com/gusmanb/logicanalyzer) von Agustín Gimenez Bernad (gusmanb): die
  Analysator-Platine, ihre Firmware und ihr Programm (B11, die Lektionen am Tisch).
- [Arduino](https://www.arduino.cc/) (die IDE, `arduino-cli`, der Uno) und der
  [Raspberry Pi Pico](https://www.raspberrypi.com/products/raspberry-pi-pico-2/) (die Lektionen am Tisch).

**Die Verbindungen**
- [FujiNet](https://fujinet.online/) - Thomas Cherryhomes und die ganze FujiNet-Gemeinschaft.
- [Meatloaf](https://github.com/idolpx/meatloaf), Dukes [M4-Board](https://github.com/M4Duke/M4examples),
  Dylan Smiths [Spectranet](https://github.com/spectrumero/spectranet) und
  [STinG](https://github.com/th-otto/STinG) von Peter Rottengatter und Ronald Andersson.

**Über die Kits**
- Jeder Compiler, Emulator und jedes Werkzeug in den neun Entwicklungskits (cc65, SDCC, z88dk, GCC,
  vbcc, C68, Open Watcom, atari800, VICE, AppleWin, CPCSyntaxError, Fuse, Hatari, sQLux, 86Box, FS-UAE
  und mehr): Die README jedes Kits nennt sie und ihre Autoren unter „Built on the work of others".

**Die Bücher**
- Die Autoren der Handbücher und Bücher, die die Lektionen mit Titel und Seite zitieren - darunter
  *De Re Atari*, der *Commodore 64 Programmer's Reference Guide*, *64 Intern*, die Firmware-Handbücher
  des CPC, der *Technical Guide* des QL und die Apple-IIe-Referenzen. Sie sind nicht in diesem
  Repository: Sie finden sie in Bibliotheken und auf archive.org.

## Lizenz

Der Kurs - Texte, Übungen, die Web-App, das Framework und die Werkzeuge: MIT (siehe [LICENSE](LICENSE)).
Die Kits, Spiele und anderen Projekte, die er benutzt, haben eigene Lizenzen, jeweils in ihrem Repository.
