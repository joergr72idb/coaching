# S7: Der IBM PC/AT - der Rechner, der zum Standard wurde

Jeder PC auf dem Schreibtisch von heute stammt von diesem ab. Der IBM PC von 1981 und sein großer
Bruder, der AT von 1984, waren aus Teilen gebaut, die jeder kaufen konnte, und IBM druckte den
ganzen Aufbau in einem Buch ab. Andere Firmen bauten ihn nach, und nach wenigen Jahren hieß „PC"
ein Rechner, auf dem dieselbe Software läuft, egal von wem. Er war nie der aufregendste Rechner
seiner Zeit. Er hat gewonnen, weil er offen war.

Antworten in `notes/S7.md`, Lösungen in `systems/answers.md`, Abschnitt S7.

## 1. Der Rechner

- **IBM**, USA. Der **IBM PC** (Modell 5150) kam im **August 1981**: ein Intel 8088 mit 4,77 MHz,
  in einem Jahr von einem kleinen Team in Boca Raton aus Teilen vom Markt gebaut, mit **PC DOS**,
  eingekauft bei Microsoft (Microsoft verkaufte es an andere als **MS-DOS**).
- IBM veröffentlichte die *Technical Reference*: Schaltpläne und das vollständige Listing des BIOS.
  Compaq (1983) und viele andere bauten **Klone** mit eigenem BIOS, und diese Klone übernahmen den
  Markt.
- Der **PC/AT** (Modell 5170, „Advanced Technology") folgte im **August 1984** mit dem **80286**,
  einem 16-Bit-Bus für Steckkarten (später **ISA** genannt), einem 1,2-MB-Diskettenlaufwerk und, in
  den größeren Modellen, einer 20-MB-Festplatte. Teuer: ein Rechner fürs Büro, nicht fürs
  Wohnzimmer.
- Der Emulator in diesem Kurs ist ein AT mit dem 286 bei 8 MHz und IBMs BIOS vom 15. November 1985.

## 2. Innen

| Teil | IBM PC/AT (5170) |
|---|---|
| CPU | Intel **80286**, 6 oder 8 MHz: 16-Bit-Register, ein **16-Bit-Datenbus**, 24 Adressleitungen (16 MB, aber nur im *Protected Mode*) |
| RAM | 256 oder 512 KB auf der Platine, Karten für mehr (der emulierte: 512 KB) |
| ROM | 64 KB: das **BIOS** (Selbsttest beim Start, die Routinen für Tastatur, Bildschirm, Disketten, serielle Schnittstelle) und, in IBMs eigenen Rechnern, ein BASIC |
| Video | eine **Karte** in einem Steckplatz: MDA (Text, grün), **CGA** (Farbe, 640 x 200 in 2 Farben, 320 x 200 in 4), später EGA |
| Ton | ein Lautsprecher (der Timer-Chip erzeugt den Ton) |
| Weitere Chips | 8259 Interrupt-Controller, 8254 Timer, 8237 DMA, eine Echtzeituhr mit batteriegepuffertem CMOS-Speicher |
| Speicher | 5,25"-Diskette, 1,2 MB; Festplatte |
| Anschlüsse | **seriell (COM1)** und parallel (LPT1) auf einer Karte, Tastatur; 8 Steckplätze |

Fast alles ist eine Karte: der Bildschirm, die serielle Schnittstelle, der Diskettencontroller.
Das machte den PC so leicht zu erweitern - und nachzubauen.

## 3. Die Speicherkarte: Segmente und die 640 KB

Im *Real Mode* - dem Modus, in dem DOS läuft, derselbe wie beim 8088 von 1981 - hat der 286 **20
Adressleitungen: 1 MB**. Seine Register haben 16 Bit, also setzt er jede Adresse aus zwei zusammen:
einem **Segment** und einem **Offset**, geschrieben `B800:0000`:

```
lineare Adresse = Segment x 16 + Offset          B800:0000  ->  B8000
```

```
00000-003FF    Interrupt-Vektoren: 256 x 4 Bytes (Segment:Offset jeder Routine)
00400-004FF    die Variablen des BIOS
00500-9FFFF    DOS, Treiber, Programme: die berühmten 640 KB (hier 512 KB: bis 7FFFF)
A0000-BFFFF    Videospeicher auf der Karte: B0000 MDA-Text, B8000 CGA
C0000-EFFFF    ROMs von Steckkarten
F0000-FFFFF    das BIOS-ROM; nach einem Reset beginnt die CPU bei F000:FFF0, kurz vor dem Ende
```

Die 640-KB-Grenze steckt nicht im Prozessor: Dort hat IBM den Videospeicher hingelegt.

**I/O-Ports.** Wie der Z80 (S3) hat der x86 einen zweiten Adressraum für Ein-/Ausgabe mit `IN` und
`OUT`: Die serielle Schnittstelle COM1 liegt bei **3F8h**, der Timer bei 40h, die Tastatur bei 60h.

## 4. Was ihn besonders macht

**Das BIOS und DOS.** Programme fassen die Hardware nicht direkt an (sollten sie jedenfalls nicht):
Sie rufen **Interrupts** auf. `INT 10h` ist der Bildschirm des BIOS, `INT 13h` seine Disketten,
`INT 21h` ist DOS. Jede Interrupt-Nummer zeigt über die Tabelle bei Adresse 0 auf eine Routine. Ein
Treiber kann eigene hinzufügen: Der FujiNet-Treiber richtet **INT F5** ein.

**Treiber in der CONFIG.SYS.** Beim Start liest DOS die `CONFIG.SYS` und lädt die Treiber, die
dort stehen: `DEVICE=A:\FUJINET.SYS FUJI_PORT=1`. Dann läuft `AUTOEXEC.BAT`. Der Atari hat seine
SIO-Routinen im ROM; der PC hat nichts für ein FujiNet, bis der Treiber geladen ist.

**Der Textbildschirm** bei `B800:0000`: 80 x 25 Zeichen, **je zwei Bytes**: das Zeichen, dann seine
Farbe (Attribut). Ein Programm kann einen Buchstaben mit einem einzigen Schreibzugriff in den
Speicher auf den Bildschirm bringen.

## 5. Im Netz

Ein **FujiNet mit der RS-232-Firmware** kommt an die serielle Schnittstelle. Der DOS-Treiber
`FUJINET.SYS` (fujinet-rs232) spricht mit 115200 Baud mit ihm und bietet die Netzwerkaufrufe über
INT F5 an; außerdem bindet er die Disketten des FujiNet als Laufwerke C: bis J: ein und stellt die
Uhr nach dem FujiNet. Das PC-Kit (`development-kit-pc-and-fujinet`, öffentlich) baut alles: den
C-Compiler Open Watcom, fujinet-lib für DOS, FujiNet-PC und den Emulator 86Box, dessen COM1 mit
FujiNet-PC spricht (Port 1987). Quest of the Four hat einen DOS-Client, der damit gebaut ist.

Ein originaler AT hat einen **16450**-UART ohne Puffer: Bei 115200 Baud können Bytes verloren gehen.
Der Emulator meldet einen 16550A mit 16-Byte-FIFO.

## 6. Ausprobieren

```sh
tools/machine.sh pc
```

Der AT startet FreeDOS von der Diskette in A: - wie der echte braucht er etwa eine Minute:
Speichertest, das BIOS, dann die Meldungen des FujiNet-Treibers. Lesen Sie sie: Port,
Geschwindigkeit, Firmware, INT F5. Bei `B:\>` (die Programmdiskette) tippen Sie:

```
ver
mem
dir a:
type a:\fdconfig.sys
hello
```

`hello` ist eines der Beispielprogramme des Kits, in C geschrieben.

## Übungen

1. **Segment und Offset.** Berechnen Sie die lineare Adresse von `B800:0000`, `0040:0013` und
   `B800:00A0`. Finden Sie eine zweite Schreibweise für `B8000` als Segment:Offset. Wie viele gibt es?
2. **1 MB.** Warum ergeben 20 Adressleitungen 1 MB? Schreiben Sie 640 KB in Hex. Warum helfen die
   24 Leitungen des AT unter DOS nicht?
3. **Der Bildschirm.** 80 x 25 Zeichen zu je 2 Bytes: wie viele Bytes? An welcher Adresse
   (Segment:Offset) steht das erste Zeichen der zweiten Zeile? Und das Farbbyte des allerersten
   Zeichens?
4. **Wo ist mein Speicher?** Wie viel konventionellen Speicher zeigt `mem`? Vergleichen Sie mit der
   Speicherkarte. Warum nicht 640 KB?
5. **INT F5.** Die Interrupt-Tabelle hat 4 Bytes pro Eintrag. An welcher Adresse steht der Eintrag
   für INT F5h? Und für INT 21h?

## Fragen

- Warum wurde der IBM PC zum Standard und nicht ein besserer Rechner?
- Was ist der Unterschied zwischen dem BIOS und DOS?
- Was macht `FUJINET.SYS`, und warum braucht der PC ihn, der Atari aber nicht?
- Real Mode, Protected Mode: Was gewinnt der 286 im Protected Mode, und warum nutzt DOS ihn nicht?
