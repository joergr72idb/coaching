# S4: Der Apple IIe - offene Slots, wenige Chips, schlaue Software

Wo Atari und C64 Spezialchips haben, hat der Apple II eine geschickte Verdrahtung und Software. Kein
Videochip, kein Soundchip, keine Sprites - aber sieben Steckplätze für Karten und ein Handbuch mit dem
vollständigen Schaltplan und dem ROM-Listing. Der IIe wurde zehn Jahre lang gebaut.

Antworten in `notes/S4.md`, Lösungen in `systems/answers.md`, Abschnitt S4.

## 1. Der Rechner

- **Apple**, USA. Steve Wozniak entwarf den Apple II **1977**; der **IIe** ("enhanced") folgte **1983**
  und wurde bis 1993 verkauft - der am längsten gebaute Apple II.
- **Offen**: sieben Erweiterungssteckplätze innen, bis zur letzten Leitung dokumentiert. Karten
  brachten 80 Spalten, mehr Speicher, Drucker, Diskettencontroller, einen Z80 für CP/M.
- **VisiCalc** (1979), das erste Tabellenkalkulationsprogramm, machte den Apple II zum Bürocomputer. In
  amerikanischen Schulen stand er überall.
- Applesoft BASIC (von Microsoft) ist eingebaut. Der Diskettencontroller des Apple II, die **Disk II**,
  ist berühmt: Wozniak ersetzte die meisten der üblichen Chips durch Software.

## 2. Innen

| Teil | Apple IIe |
|---|---|
| CPU | 6502 (der Enhanced IIe: 65C02), 1,02 MHz |
| RAM | 64 KB; 128 KB mit der erweiterten 80-Spalten-Karte im Hilfssteckplatz (Auxiliary Slot) |
| ROM | 16 KB: Applesoft BASIC + der Monitor (ein kleiner Debugger) |
| Video | kein Videochip: gewöhnliche Logik plus zwei Apple-Chips (MMU, IOU). Text 40 x 24 (80 mit der Karte), Lo-Res 40 x 48 in 16 Farben, Hi-Res 280 x 192 in 6 Farben, Double Hi-Res mit 128 KB |
| Sound | ein Lautsprecher. Jeder Zugriff auf `$C030` bewegt ihn einmal - das Programm macht den Ton |
| I/O | "Soft Switches": Adressen bei `$C000`-`$C0FF` |
| Speicher | Disk II, 5,25", 140 KB; DOS 3.3 oder ProDOS |
| Anschlüsse | 7 Steckplätze + Hilfssteckplatz, Game-Port (Paddles, Joystick), Kassette, Video |

Die Farben von Hi-Res sind ein Trick der amerikanischen Fernsehnorm (NTSC): Ein Muster aus schwarzen und
weißen Pixeln sieht auf einem Farbfernseher farbig aus.

## 3. Die Speicheraufteilung

```
$0000-$00FF   Zero Page
$0100-$01FF   der Stapel
$0400-$07FF   Textbildschirm (und Lo-Res) - Zeilen NICHT der Reihe nach: Zeile 1 beginnt bei $0480, Zeile 8 bei $0428
$0800-...     Applesoft-Programm (ab 2049 = $0801)
$2000-$3FFF   Hi-Res-Seite 1
$4000-$5FFF   Hi-Res-Seite 2
$9600-$BFFF   DOS 3.3 (ProDOS benutzt ebenfalls den oberen Teil dieses Bereichs)
$C000-$C0FF   Soft Switches: Tastatur $C000, Tastatur löschen $C010, Lautsprecher $C030, Text/Grafik $C050-$C057
$C100-$C7FF   die ROMs der Karten: Steckplatz n bei $Cn00
$D000-$F7FF   Applesoft-BASIC-ROM
$F800-$FFFF   das Monitor-ROM
```

## 4. Was ihn besonders macht

**Soft Switches.** Beim Apple reicht es, eine Adresse zu *berühren*: Ein Lesen von `$C050` schaltet auf
Grafik, `$C051` zurück auf Text. Der gelesene Wert ist egal. Weniger Chips, mehr Adressen.

**Steckplätze.** Jeder Steckplatz hat seine eigenen 256 Bytes ROM-Bereich (`$Cn00`), und das System
sucht dort nach Karten. Ein Diskettencontroller in Steckplatz 6 hat seinen Startcode bei `$C600` - das
heißt "von Steckplatz 6 booten".

**Der verschachtelte Bildschirm.** Die Textzeilen liegen nicht der Reihe nach im Speicher, damit die
Hardware sie mit weniger Logik holen kann. Programme benutzen eine Tabelle oder die Routinen des ROMs,
um eine Zeile zu finden.

## 5. Im Netz

**FujiNet** spricht **SmartPort**, Apples Protokoll für hintereinandergeschaltete Laufwerke. Der IIc und
der IIGS haben es eingebaut; ein **IIe braucht eine SmartPort-fähige Controllerkarte**. FujiNet sieht
dann aus wie acht SmartPort-Laufwerke plus Uhr, Drucker, Modem und Netzwerk. Der Emulator des Kits,
FujiNet Go, hat die FujiNet-Firmware eingebaut und startet in ihrem CONFIG-Programm (Einheit 15). In
diesem Kurs: das Apple-II-Kit und seine Demo, der Apple-Client von Retro Game Battle und von Quest of
the Four.

## 6. Ausprobieren

```sh
tools/machine.sh apple2
```

Der Emulator startet im CONFIG von FujiNet. Benutzen Sie das Menü **Machine -> Reset**: Der Monitor
antwortet mit `*`. Drücken Sie **Strg-B** und RETURN: Applesoft antwortet mit `]`. Tippen Sie:

```
PRINT FRE(0)
PRINT PEEK(-16384)
POKE -16336,0
PRINT PEEK(103)+PEEK(104)*256
HOME
POKE 1024,193: POKE 1152,194
CALL -151
300: A9 C4 8D 01 04 60
300G
```

`CALL -151` geht in den Monitor: `300: ...` schreibt Bytes ab `$0300`, `300G` führt sie aus. Strg-C und
RETURN geht zurück ins BASIC.

## Übungen

1. **Negative Adressen.** Applesofts `PEEK` nimmt -16384. Addieren Sie 65536 und schreiben Sie das
   Ergebnis in Hex. Welche Adresse ist das? Warum kann eine negative Zahl eine Adresse bedeuten? (B4:
   Zweierkomplement.)
2. **Die Tastatur.** `PRINT PEEK(-16384)` zeigt die letzte Taste. Welche Taste hat den Code 13? Bit 7
   ist gesetzt, solange eine Taste darauf wartet, gelesen zu werden. Welche Adresse löscht es
   (Speicheraufteilung)?
3. **Der Lautsprecher.** `POKE -16336,0` klickt einmal. Welche Adresse ist -16336? Der Wert 0 ist egal:
   warum? (Abschnitt 4.) Schreiben Sie eine Schleife, die 100-mal klickt. Klingt das wie ein Ton?
4. **Der Bildschirm.** `POKE 1024,193` setzt ein `A` oben links, `POKE 1152,194` ein `B` - in welche
   Zeile? Vorhersage: Wohin setzt `POKE 1064,195` ein `C`?
5. **Ihr erstes Monitorprogramm.** `A9 C4 8D 01 04 60`: Entschlüsseln Sie es mit der 6502-Tabelle aus
   B10. Was macht es, und wo sehen Sie das?
6. **2049.** `PEEK(103)+PEEK(104)*256` ergibt 2049. Welcher andere Computer in diesem Kurs startet
   BASIC-Programme bei derselben Adresse?

## Fragen

- Wie kann der Apple II ohne Sound- oder Videochip Klang und Bilder machen?
- Was ist ein Soft Switch?
- Was ist ein Steckplatz, und wie findet der Computer den Code einer Karte?
- Was braucht ein IIe für FujiNet, und warum braucht ein IIc das nicht?
