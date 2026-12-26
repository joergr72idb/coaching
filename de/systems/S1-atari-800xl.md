# S1: Der Atari 800XL - ein Computer, der die Arbeit an seine Chips abgibt

Der Atari 800XL ist der Rechner der Blues BBS, des MQTT-Sensors, des Retro-Game-Battle-Clients
und der Assembler-Lektion B10. Seine Idee: Der Prozessor soll nicht alles selbst machen. Spezialchips
zeichnen den Bildschirm, machen den Sound und lesen die Tastatur, und die CPU sagt ihnen nur, was zu
tun ist.

Antworten in `notes/S1.md`, Lösungen in `systems/answers.md`, Abschnitt S1.

## 1. Der Rechner

- **Atari Inc.**, USA, **1983**. Der 800XL löste den Atari 400 und 800 von 1979 ab. Diese wurden von
  Ingenieuren entworfen, die Ataris Spielkonsole VCS gebaut hatten; einer von ihnen, Jay Miner,
  entwarf später die Chips des Amiga.
- **Atari BASIC ist eingebaut**: einschalten, und BASIC antwortet mit `READY`. (Hält man beim
  Einschalten OPTION gedrückt, wird BASIC abgeschaltet, für Spiele und das CONFIG von FujiNet.)
- Alles andere hängt an einem Kabel, dem **SIO-Bus**: Diskettenlaufwerke, Kassette, Drucker, Modem -
  eins am nächsten eingesteckt ("Daisy Chain"). Einer seiner Ingenieure, Joe Decuir, arbeitete später
  an USB mit.
- Nachfolger: 65XE und 130XE (1985) - derselbe Computer in neuem Gehäuse, der 130XE mit 128 KB.

## 2. Innen

| Teil | Atari 800XL |
|---|---|
| CPU | 6502C ("SALLY"), 1,77 MHz (PAL) / 1,79 MHz (NTSC) |
| RAM | 64 KB |
| ROM | 16 KB Betriebssystem + 8 KB Atari BASIC |
| Video | **ANTIC** (holt den Bildschirm, hat ein eigenes Programm) + **GTIA** (Farben, Sprites): 40 x 24 Text, bis zu 320 x 192 Pixel, 128 Farben (16 Farbtöne x 8 Helligkeitsstufen), 4 Sprites ("Players") + 4 "Missiles" |
| Sound und mehr | **POKEY**: 4 Stimmen; außerdem die Tastatur, der serielle Bus, Timer, Zufallszahlen |
| Port-Chip | PIA 6520: die Joystick-Anschlüsse und das Ein- und Ausblenden der ROMs |
| Speicher | Diskettenlaufwerk 1050 (5,25", 88 KB, 127 KB in "Enhanced Density"), Kassette 1010 |
| Anschlüsse | 2 Joystick, SIO, Modulschacht, Parallelbus (PBI) hinten, Fernseher und Monitor |

## 3. Die Speicheraufteilung

```
$0000-$00FF   Zero Page: Variablen von Betriebssystem und BASIC
$0100-$01FF   der Stapel des 6502
$0200-$05FF   Variablen und Puffer des Betriebssystems
$0600-$06FF   "Page 6": frei für kleine Maschinenprogramme (B10 benutzt sie)
$0700-...     DOS (falls geladen), dann Ihr BASIC-Programm
   ...        Bildschirmspeicher und Display List, oben im RAM (unter RAMTOP)
$A000-$BFFF   Atari BASIC (ROM, wenn eingeschaltet)
$C000-$CFFF   Betriebssystem-ROM
$D000-$D7FF   die Chips: GTIA $D000, POKEY $D200, PIA $D300, ANTIC $D400
$D800-$FFFF   Betriebssystem-ROM (die Gleitkomma-Routinen beginnen bei $D800)
```

Unter den ROMs liegt ebenfalls RAM - zusammen 64 KB. Ein Programm kann die ROMs über die PIA abschalten
und es benutzen.

## 4. Was ihn besonders macht

**Die Display List.** ANTIC ist ein kleiner Prozessor für sich. Sein Programm, die *Display List*, ist
eine Liste von Anweisungen für den Bildschirm: "8 leere Zeilen, eine Textzeile ab Adresse X, 23 weitere
Textzeilen, zurück zum Anfang springen". Jede Zeile kann ihren eigenen Modus haben: Text, große
Buchstaben und Grafik auf einem Bildschirm. Eine Anweisung kann auch einen Interrupt bei dieser Zeile
anfordern (einen **DLI**): Die CPU ändert dann mitten im Bild eine Farbe. So funktioniert der
Regenbogen in der Demo des Kits (Einheit 2).

**Schattenregister.** Die Farben liegen im GTIA (`$D016`-`$D01A`). Aber BASIC-Programme poken **710**
oder **712** - Adressen im RAM. Fünfzigmal pro Sekunde, in der Pause zwischen zwei Bildern (der
*vertikalen Austastlücke*, engl. vertical blank), kopiert das Betriebssystem diese "Schatten" in die
Chips. Poken Sie den Chip direkt, überschreibt das Betriebssystem Ihren Wert beim nächsten Bild.

## 5. Im Netz

**FujiNet** hat auf dem Atari angefangen: Es wird an den SIO-Bus gesteckt und spielt gleichzeitig acht
Diskettenlaufwerke, einen Drucker, ein Modem und ein Netzwerkgerät `N:`. Der Emulator redet über
NetSIO mit FujiNet-PC. In diesem Kurs: das Atari-Kit (Einheiten 1, 2), die Blues BBS (Einheit 6),
Atari XL MQTT (Einheit 11), die Atari-Clients von Retro Tron Battle, Retro Game Battle und Quest of the
Four.

## 6. Ausprobieren

```sh
tools/machine.sh atari
```

Der Emulator startet in Atari BASIC. Tippen Sie (F7 ist in atari800 die BREAK-Taste):

```
PRINT FRE(0)
PRINT PEEK(106)*256
POKE 710,0:POKE 712,52
SETCOLOR 1,0,14
10 PRINT "HELLO ";:GOTO 10
RUN
```

`PEEK(106)` ist RAMTOP: die Seite (der 256-Byte-Block), an der das nutzbare RAM endet. Ein Farbbyte ist
**Farbton x 16 + Helligkeit**; `SETCOLOR 2,3,4` schreibt dasselbe nach 710 wie `POKE 710,52`.

## Übungen

1. **RAMTOP.** `PRINT PEEK(106)*256` ergibt 40960. Schreiben Sie es in Hex. Warum endet das RAM für
   BASIC genau dort? (Schauen Sie in die Speicheraufteilung.)
2. **Ein Farbbyte.** `POKE 712,52`: Schreiben Sie 52 binär und teilen Sie es in zwei Nibbles (B3).
   Welches Nibble ist der Farbton, welches die Helligkeit? Welches `SETCOLOR` macht dasselbe? Was
   ergibt `POKE 712,0`?
3. **Der Schatten.** Erst vorhersagen: Was passiert bei `POKE 53272,0`? (53272 = `$D018`, das
   Hintergrundfarbregister des GTIA.) Dann ausprobieren. Erklären Sie es mit Abschnitt 4.
4. **Die Chips in Hex.** GTIA beginnt bei 53248, POKEY bei 53760, ANTIC bei 54272 (dezimal). Wandeln Sie
   in Hex um und prüfen Sie gegen die Speicheraufteilung.
5. **Zeit pro Bild.** Bei 1,77 MHz und 50 Bildern pro Sekunde: Wie viele CPU-Takte gibt es pro Bild?
   ANTIC nimmt der CPU Takte weg, um den Bildschirm zu holen ("DMA"): Was hieße das für ein Programm,
   das alle braucht?

## Fragen

- Warum hat der Atari so viele Chips, wo andere Computer mehr in der CPU erledigen?
- Was ist eine Display List, und was kann sie, was ein fester Bildschirmaufbau nicht kann?
- Warum pokt man 710 und nicht das GTIA-Register?
- Wo wird FujiNet eingesteckt, und was spielt es?
