# Einführung: die Retro-Projekte

Willkommen. Dieser Ordner ist ein Kurs rund um echte Projekte: Programme, Spiele, Werkzeuge und
Hardware für Heimcomputer aus den 1980er-Jahren - den **Atari 800XL**, den **Commodore 64**, den
**Schneider/Amstrad CPC 6128**, den **Apple IIe**, den **Sinclair QL** und den **Atari ST** - und in einigen Projekten einen
**IBM PC/AT** mit DOS und den **ZX Spectrum**. Ihr Trainer bringt einige dieser Rechner mit; die Übungen laufen in Emulatoren auf dem PC, Sie können also auch ohne die
Hardware üben.

Warum alte Computer? Weil darin alles klein genug ist, um es zu sehen. Ein 8-Bit-Computer hat
64 KB Speicher, einen Prozessor mit 1-4 MHz, und jeder Chip ist dokumentiert. Was Sie hier
lernen - Bits und Bytes, Logik, Busse, Protokolle - läuft genauso in einem modernen PC oder Handy,
nur ein paar Millionen Mal größer und unter vielen Schichten versteckt. Mehr dazu in der [WHY.md](WHY.md).

## Wie der Kurs aufgebaut ist

1. **Grundlagen** (`basics/`, B1-B9): Zahlensysteme, boolesche Algebra, Bits und Bytes, Rechnen, wie
   ein Computer arbeitet, Netzwerke - dann Hardware: Spannung und Logikpegel, Schaltpläne und
   Datenblätter, sicheres Arbeiten am Tisch (B9 nur mit dem Trainer); und B10, erste Programme in
   6502-Assembler, Schritt für Schritt im Debugger des Emulators; und B11, der Logikanalysator (mit dem
   Trainer). Beginnen Sie hier. Die Lösungen
   stehen in `basics/answers.md` - erst selbst versuchen.
2. **Programmieren** (`programming/`, P1-P3): ein kleines Programm, dreimal geschrieben - in BASIC, in C
   und in Assembler - und gemessen: was jede Sprache kostet und bringt. P1 nach B5, P3 nach B10.
3. **Praxis** (`hands/`, H1-H4): ein Arduino Uno auf dem Tisch - ein Byte auf 8 LEDs, ein Taster, ein
   Schieberegister, Hex auf zwei 7-Segment-Anzeigen, alles mit dem Logikanalysator beobachtet. Die
   Sketche liegen in `arduino/`. H1 nach B1.
4. **Digitallabor** (`digital/`, D1-D9): Gatter und Chips im Browser verdrahtet, auf dem DigiTrainer -
   einem Simulator eines alten Schul-Trainers für Digitaltechnik. Versorgung, offene Eingänge,
   Kurzschlüsse: was am echten Tisch schiefgeht, gefahrlos ausprobiert; dann jedes Gatter aus den anderen gebaut, ein Addierer, ein Zähler und eine ALU; D7 baut eine Ampel als Zustandsautomat, D8 einen Vergleicher und D9 einen Multiplexer. D1 nach B2.
5. **Die Rechner** (`systems/`, S1-S9): eine Lektion pro Computer - seine Geschichte, seine Chips,
   seine Speicheraufteilung, was ihn besonders macht, und sein BASIC (beim ST: sein Desktop
   und ein Debugger; beim PC/AT: DOS; beim Amiga: eine Shell und sein Debugger-Anschluss) im Emulator (`tools/machine.sh`). Nach B5.
6. **Projekteinheiten** (`units/`, 1-24): je ein Projekt, zerlegt mit echtem Code, echten Bytes und
   Übungen. Jede setzt die Grundlagen voraus.
7. **Notizen** (`notes/`): eine Datei pro Einheit für Ihre Vorhersagen und Antworten. Schreiben Sie
   die Vorhersage auf, **bevor** Sie etwas starten - genau da passiert das Lernen.

Die Reihenfolge und der Stand jeder Einheit stehen in der [README.md](README.md).

## Die Rechner und wie sie ins Netz kommen

Keiner dieser Computer hatte in den 1980ern ein Netzwerk. Moderne Erweiterungen geben ihnen WLAN:

| Computer | Netzwerk-Erweiterung | Wie sie angeschlossen ist |
|---|---|---|
| Atari 800XL | **FujiNet** | am seriellen Bus (SIO), wo das Diskettenlaufwerk sitzt |
| Commodore 64 | **FujiNet** / **Meatloaf** | am seriellen Bus (IEC), als "Diskettenlaufwerk" |
| Apple IIe | **FujiNet** | am SmartPort |
| Schneider CPC 6128 | **M4-Board**; ein FujiNet für den CPC entsteht gerade | am Erweiterungsport |
| Sinclair QL | ein FujiNet für den QL entsteht gerade | am ROM-Modulport |
| Atari ST | ein FujiNet für den ST entsteht gerade; STinG geplant | an der seriellen Schnittstelle (RS-232) |
| IBM PC/AT (DOS) | **FujiNet** mit dem DOS-Treiber `FUJINET.SYS` | an der seriellen Schnittstelle (COM1) |
| ZX Spectrum | **Spectranet** (eine Ethernet-Karte, kein FujiNet); eine Bibliothek bietet ihm die FujiNet-Aufrufe | am Erweiterungsanschluss |

FujiNet ist ein Open-Source-Projekt: ein ESP32-Mikrocontroller, der gleichzeitig Diskettenlaufwerke,
einen Drucker, ein Modem und eine Netzwerkkarte spielt. Auf dem PC gibt es **FujiNet-PC**, dieselbe
Firmware als normales Programm - das benutzen die Emulatoren.

Alle neun im Vergleich (Einzelheiten in S1-S9):

| | Atari 800XL | Commodore 64 | CPC 6128 | Apple IIe | Sinclair QL | Atari ST | IBM PC/AT | ZX Spectrum | Amiga 500 |
|---|---|---|---|---|---|---|---|---|---|
| Jahr | 1983 | 1982 | 1985 | 1983 | 1984 | 1985 | 1984 | 1982 | 1987 (A1000: 1985) |
| CPU | 6502C, 1,77 MHz | 6510, 0,98 MHz | Z80A, 4 MHz | 6502/65C02, 1,02 MHz | 68008, 7,5 MHz | 68000, 8 MHz | 80286, 6/8 MHz | Z80A, 3,5 MHz | 68000, 7,09 MHz |
| Datenbus / Adressen | 8 Bit / 64 KB | 8 Bit / 64 KB | 8 Bit / 64 KB (+ I/O-Bereich) | 8 Bit / 64 KB | 8 Bit / 1 MB (32-Bit-Register) | 16 Bit / 16 MB (32-Bit-Register) | 16 Bit / 1 MB unter DOS (16 MB im Protected Mode, + I/O-Bereich) | 8 Bit / 64 KB (+ I/O-Bereich) | 16 Bit / 16 MB (32-Bit-Register) |
| RAM | 64 KB | 64 KB | 128 KB | 64 KB (128 KB) | 128 KB | 512 KB / 1 MB | 256-512 KB (DOS: bis 640 KB) | 16 / 48 KB | 512 KB Chip-RAM (+ 512 KB) |
| Grafik | ANTIC + GTIA | VIC-II | Gate Array + CRTC | Logikchips | ZX8301 | Shifter | eine Karte (CGA) | ULA | Agnus + Denise (Copper, Blitter) |
| Sound | POKEY, 4 Stimmen | SID, 3 Stimmen | AY, 3 Stimmen | ein Lautsprecher | Pieptöne (8049) | YM2149, 3 Stimmen | ein Lautsprecher | ein Beeper (1 Bit) | Paula, 4 Stimmen (Samples) |
| BASIC | Atari BASIC | BASIC V2 | Locomotive BASIC | Applesoft | SuperBASIC | keins im ROM: der GEM-Desktop | DOS von Diskette (IBMs eigene: ein BASIC im ROM) | Sinclair BASIC (Schlüsselwörter auf den Tasten) | keins im ROM: Kickstart, Workbench von Diskette |
| Speicher | Diskette 1050 (SIO) | Diskette 1541 (IEC) | 3"-Diskette eingebaut | Disk II | 2 Microdrives eingebaut | 3,5"-Diskette | 5,25"-Diskette, 1,2 MB; Festplatte | Kassette | 3,5"-Diskette, 880 KB |

## Die Projekte

### Baukästen - die Werkstatt

**Neun Entwicklungskits** (`development-kit-*`): Atari XL, C64, CPC, Apple II, Atari ST, QL, PC, ZX
Spectrum und Amiga, alle öffentlich auf GitHub. Eins pro Rechner. Jedes baut
einen C-Compiler, einen Assembler, einen Emulator und, wo sie fertig ist, die Netzwerk-Emulation
(FujiNet, M4 oder Spectranet) in einen Ordner, mit Beispielprogrammen. Zwei Besonderheiten: `make shot` startet ein
Programm ohne Fenster und speichert ein Bild des Bildschirms, so lassen sich Programme automatisch
testen; und `make mcp` startet einen MCP-Server, über den ein KI-Agent den Emulator selbst bedienen
kann. → Einheiten 1, 2, 13, 14, 15, 16

### Spiele - gemacht für Computer-Messen

- **Retro Tron Battle** (öffentlich): ein Lichtrenner-Duell für Atari, C64 und CPC, gebaut für die
  Messe *Classic Computing 2026* in Celle. Ein PC zeichnet das Spiel auf einen Beamer; die
  Retro-Computer lenken nur. Auf der Messe wurden etwa 100 Duelle gespielt. → Einheit 9
- **Retro Game Battle** (öffentlich): der Nachfolger - vier Rechner, vier Spiele, und neue Spiele
  lassen sich einstecken, ohne die Clients zu ändern. → Einheit 10
- **Quest of the Four** (öffentlich): ein Spiel für vier Spieler an verschiedenen Computern, mit
  eigenem Netzwerkprotokoll - Clients für Atari, C64, CPC, Apple II, QL, Atari ST, DOS-PC und
  ZX Spectrum. → Einheit 7
- **NEON GRID** (öffentlich): das Lichtrenner-Duell im Webbrowser, auch auf Handys. → Einheit 8

### Miteinander reden

- **Blues BBS** (öffentlich): eine Mailbox ("Bulletin Board System") wie 1987, sie läuft auf einem
  Atari XL mit FujiNet. Man ruft sie mit einem Telnet-Programm an. Bis Dezember 2026 lief sie rund um
  die Uhr; jetzt wird sie bei Bedarf gestartet.
  → Einheit 6
- **CPC TELNET** (öffentlich): ein Telnet-Programm für den CPC mit dem M4-Board - es kann die BBS
  anrufen. → Einheit 6
- **Atari XL MQTT** (öffentlich): ein Atari-BASIC-Programm, das einen Sensor in einem
  Smart-Home-System schaltet, indem es das MQTT-Protokoll Byte für Byte schreibt. → Einheit 11

### Neue Hardware

- **Neue FujiNet-Hardware** (noch nicht öffentlich): Der Trainer baut FujiNet-Schnittstellen für Rechner,
  die keine haben - den Erweiterungsport des CPC, den ROM-Modulport des QL, die serielle Schnittstelle des
  ST - und eine Bibliothek, die die FujiNet-Aufrufe auf das Spectranet setzt. Sie laufen in Emulatoren;
  die ersten Platinen entstehen gerade. Der Trainer kann sie zeigen.
- **fujinet-network-cpc** (öffentlich): die FujiNet-Netzwerkbibliothek für den CPC mit dem M4-Board.

### Zeigen und verteilen

- **Retro-Demos** (privat): kleine Demos, gemacht mit den Kits und ihren MCP-Servern, zum Beispiel
  eine C64-Demo mit einem Porträt aus fliegenden Blöcken, einem Lauftext und SID-Musik. → Einheit 16
- **TNFS-Server** (privat): der Dateiserver, der die Spiel-Clients für jeden Rechner an echte
  Computer im lokalen Netz ausliefert; ein FujiNet lädt sie von dort wie von einer Diskette.

### Geschichte

- **ACC Pokey** (privates Archiv): das Diskettenmagazin eines örtlichen Atari-Clubs, 1987-88 - zwölf
  Disketten-Images, mit Werkzeugen, die Artikel, Programme und Bilder daraus auslesen.

### Werkzeuge und Gewohnheiten

Wie mehrere Projekte nebeneinander auf einem PC laufen, ohne sich zu stören → Einheit 4.
Wie die Kits mit Git zwischen Repositorys geteilt werden → Einheit 3.

## Wie alles zusammenhängt

```
  Menschen         dieser Kurs
  Dinge im Netz    Spiele, BBS, Telnet, MQTT, Demos, die TNFS-Freigabe
  die Verbindung   FujiNet, Meatloaf, M4, Spectranet - und die hier gebauten FujiNets (CPC, QL, ST)
  die Werkbank     9 Entwicklungskits + die Bibliothek
```

Jede Schicht gibt der darüber einen Grund, zu existieren. Das ganze Bild, und warum dieser Kurs
überhaupt Retro-Computer nutzt: [WHY.md](WHY.md).

## Wie diese Projekte entstanden sind

Der meiste Code in diesen Projekten wurde mit einem **KI-Programmierassistenten** (Claude Code)
geschrieben, gelenkt vom Trainer: Der Trainer entscheidet, was gebaut wird, testet es auf echter
Hardware und prüft die Ergebnisse; der Assistent schreibt den größten Teil von Code und
Dokumentation. Jedes Repository sagt das in seiner README. Einheit 16 zeigt, wie diese Arbeitsweise
gewachsen ist.

Das ist ein weiterer Grund für diesen Kurs: Code, den man nicht selbst getippt hat, muss man
trotzdem verstehen - um ihn zu ändern, seine Fehler zu finden und ihn anderen zu erklären. Die
Einheiten sind so gebaut, dass Sie jede Behauptung selbst prüfen können: starten, die Bytes lesen,
vergleichen.

## Regeln für die Übungen

- **Verbinden Sie sich nie mit Port 6502 auf dem PC des Trainers**: Das ist der eigene Port der BBS
  (dort lief sie bis Dezember 2026 rund um die Uhr mit echten Anrufern). Die Übungen benutzen die
  Testinstanz auf Port 6503.
- **Senden Sie nie an den echten MQTT-Broker** (Port 1883): Er steuert Dinge in einem echten Haus.
  Einheit 11 hat einen Schein-Broker.
- **Archiv-Images werden nur gelesen.** Ändern Sie nie ein Original-Disk-Image; arbeiten Sie mit einer Kopie in `sandbox/`.
- **Übungskopien kommen nach `sandbox/`** (nicht in Git); Ergebnisse echter Veranstaltungen
  (`*_results.csv`) werden von Übungen nie geschrieben.
- **Vorhersagen, dann starten, dann vergleichen.** Schreiben Sie es in `notes/` auf.
