# B5: Wie ein Computer arbeitet - CPU, Speicher, Bus und ein Programm Schritt für Schritt

Ein 8-Bit-Heimcomputer hat dieselben Teile wie ein heutiger PC: einen Prozessor, Speicher, Ein- und
Ausgabe und Leitungen dazwischen. Beim C64 oder CPC sieht man jedes Teil noch auf der Platine. Diese
Lektion erklärt die Teile, wie sie über den **Bus** miteinander reden, und dann führen Sie ein kleines
Maschinenprogramm von Hand aus - genau so, wie es die CPU tut.

Antworten in `notes/B5.md`, Lösungen in `answers.md`, Abschnitt B5.

## 1. Die Teile

```
             +---------+
   Takt ---->|   CPU   |   Register: ein paar Bytes in der CPU
             +---------+
                 |  Adressbus  (16 Leitungen: welches Byte?)
                 |  Datenbus   ( 8 Leitungen: das Byte selbst)
                 |  Steuerung  (lesen oder schreiben? Speicher oder I/O? wann?)
   ==============+===========================================  der Bus
        |              |                |                |
     +-----+        +-----+       +----------+     +-------------+
     | ROM |        | RAM |       | Video-   |     | I/O-Chips   |
     +-----+        +-----+       | chip     |     | Tastatur,   |
   festes Programm  Arbeits-      +----------+     | Sound,      |
   (BASIC, OS)      speicher                       | Joystick    |
                                                   +-------------+
```

| Teil | Was es tut | In den Rechnern dieses Kurses |
|---|---|---|
| **CPU** | holt Befehle und führt sie aus | 6502 (Atari, C64 als 6510, Apple II), Z80 (CPC) |
| **Takt** | der Herzschlag: ein Schritt pro Takt | Atari 1,77 MHz, C64 0,99 MHz, CPC 4 MHz, Apple IIe 1,02 MHz |
| **ROM** | Speicher, der seinen Inhalt ohne Strom behält: das Betriebssystem, BASIC | 16-48 KB |
| **RAM** | Arbeitsspeicher, beim Ausschalten weg | 64 KB (CPC 6128: 128 KB, in Bänken umgeschaltet) |
| **I/O** | der Weg nach draußen: Bildschirm, Tastatur, Sound, Diskette, Netzwerk | ANTIC/GTIA/POKEY (Atari), VIC-II/SID (C64), ... |

## 2. Der Bus

Die CPU redet mit allem über dieselben Leitungen:

- **Adressbus**, 16 Leitungen bei einem 8-Bit-Computer: die Nummer des Bytes, das die CPU will. 16
  Leitungen ergeben 2^16 = 65.536 Adressen - daher kommt die Grenze von 64 KB (B1).
- **Datenbus**, 8 Leitungen: das Byte selbst, in beide Richtungen. "8-Bit-Computer" heißt, dieser Bus
  ist 8 Bit breit.
- **Steuerleitungen**: lesen oder schreiben? (`/RD`, `/WR` beim Z80, `R/W` beim 6502), und wann sind
  die Daten gültig?

Ein Lesezugriff, Schritt für Schritt: Die CPU legt die Adresse auf den Adressbus, sagt "lesen", der
Chip, der für diese Adresse zuständig ist, legt sein Byte auf den Datenbus, und die CPU nimmt es.
Welcher Chip antwortet, entscheidet die **Adressdekodierung** - Logikgatter (B2), die auf die oberen
Adressleitungen schauen. Das haben Sie in B2, Übung 4 gesehen: Die FujiNet-Platine antwortet nur,
wenn A15 und A14 1 sind.

## 3. Die Speicheraufteilung

Jede Adresse gehört zu etwas. Ein Teil der Aufteilung beim C64:

```
$0000-$03FF   Systembereich (Zero Page, Stack, Variablen des Betriebssystems)
$0400-$07E7   der Textbildschirm: 1000 Bytes, eins pro Zeichen (40 x 25)
$0801-$9FFF   BASIC-Programme
$A000-$BFFF   BASIC-ROM
$C000-$CFFF   freies RAM
$D000-$DFFF   I/O: VIC-II Video ($D000), SID Sound ($D400), Farb-RAM, CIA-Chips
$E000-$FFFF   KERNAL-ROM (das Betriebssystem)
```

Ein Schreiben nach `$D020` speichert kein Byte im Speicher - es ändert die Rahmenfarbe. Das ist
**speicherabgebildete Ein-/Ausgabe** (Memory-mapped I/O): Geräte sitzen in der Speicheraufteilung,
und die CPU redet mit ihnen wie mit Speicher. Die 6502-Rechner arbeiten alle so.

Der Z80 (CPC) hat zusätzlich einen **eigenen I/O-Bereich** mit eigenen Befehlen `IN` und `OUT` und
einer eigenen Steuerleitung `/IORQ`. Deshalb antwortet das FujiNet für den CPC auf den **Ports**
`&FBBA` und `&FBBB` statt auf Speicheradressen.

## 4. In der CPU: Register und der Zyklus

Der 6502 hat sehr wenige Register - jedes ein Byte, außer dem Programmzähler:

| Register | Name | Verwendung |
|---|---|---|
| A | Akkumulator | hier wird gerechnet |
| X, Y | Indexregister | Zähler, Abstände |
| PC | Programmzähler (16 Bit) | die Adresse des nächsten Befehls |
| SP | Stapelzeiger | die Spitze des Stapels (Seite `$01`) |
| P | Status | Flags: Carry (B4), Zero, Negative, ... |

Die CPU wiederholt endlos:

```
1. HOLEN       das Byte an Adresse PC lesen   (das ist der Opcode)
2. DEKODIEREN  welcher Befehl ist es, wie viele Bytes braucht er?
3. AUSFÜHREN   die Operanden lesen, rechnen, das Ergebnis schreiben
4. PC rückt zum nächsten Befehl weiter - und zurück zu 1
```

Ein Programm ist nichts als Bytes im Speicher. Ob ein Byte ein Befehl, eine Zahl oder ein Buchstabe
ist, hängt nur davon ab, wie die CPU (oder ein Programm) es liest.

## 5. Ein Programm von Hand

Diese vier Befehle stehen an Adresse `$C000` (6502):

| Adresse | Bytes | Befehl | Bedeutung |
|---|---|---|---|
| `$C000` | `A9 05` | `LDA #$05` | die Zahl 5 in A laden |
| `$C002` | `18` | `CLC` | das Carry-Flag löschen |
| `$C003` | `69 03` | `ADC #$03` | A = A + 3 + Carry |
| `$C005` | `8D 00 06` | `STA $0600` | A an Adresse `$0600` speichern |

Im Speicher ist das einfach: `A9 05 18 69 03 8D 00 06`.

## Übungen

**1. Spielen Sie die CPU**

Legen Sie eine Tabelle mit den Spalten PC, Opcode, A, Carry und Speicher `$0600` an. Gehen Sie das
Programm oben Schritt für Schritt durch. Was steht am Ende in `$0600`? Wie viele Bytes hat die CPU
insgesamt gelesen (Befehle und Operanden)?

**2. Wieder Little-Endian**

In `8D 00 06` ist die Adresse `$0600` als `00 06` gespeichert. Welche Bytereihenfolge ist das (B3)?

**3. Ein echtes Programm entschlüsseln**

Die Bytes `A9 0F 8D 20 D0` laufen auf einem C64. `A9` ist `LDA #`, `8D` ist `STA` (absolute Adresse).
a) Schreiben Sie die zwei Befehle auf. b) Welche Adresse wird beschrieben, und was ist sie (Abschnitt 3)?
c) Finden Sie dasselbe in C64-BASIC in `../development-kit-c64-and-fujinet/samples/hello.bas`
   (B1, Übung 5). Wie hängt `POKE` mit `STA` zusammen?

**4. Adressdekodierung**

a) Welche Adressleitungen entscheiden beim C64, ob eine Adresse im I/O-Bereich `$D000-$DFFF` liegt?
   (Schreiben Sie `$D000` und `$DFFF` binär und vergleichen Sie die oberen vier Bits.)
b) Wie viele Adressen umfasst dieser Bereich?

**5. Geschwindigkeit**

a) Der Z80 des CPC läuft mit 4 MHz. Wie lang ist ein Takt, in Nanosekunden?
b) Die FujiNet-Platine hat 255 ns Zeit, um auf ein ROM-Lesen zu antworten. Wie viele
   Z80-Takte sind das?
c) Der RP2350 auf der Platine läuft mit 250 MHz. Wie viele *seiner* Takte passen in dieselben 255 ns?
   Warum braucht die Platine so einen schnellen Chip, um einen langsamen nachzuahmen?

**6. Denkfragen**

a) Warum ändert sich der Bildschirm des C64 sofort, wenn ein Programm nach `$0400` schreibt?
b) Der Apple II hat überhaupt keine Farbregister (Einheit 15). Woher kommt dann die Farbe eines
   Blocks?
c) Warum kann ein Programm, das aus Bytes im Speicher besteht, sich auch selbst ändern? Ist das
   nützlich oder gefährlich?
