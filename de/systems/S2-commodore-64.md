# S2: Der Commodore 64 - Sprites, der SID und alles per POKE

Das meistverkaufte Heimcomputermodell aller Zeiten. Sein BASIC kennt keinen Befehl für Farben, Grafik
oder Sound: Alles geht über `POKE` in die Chips - was den C64 zu einem sehr guten Lehrer für die
Speicheraufteilung macht.

Antworten in `notes/S2.md`, Lösungen in `systems/answers.md`, Abschnitt S2.

## 1. Der Rechner

- **Commodore Business Machines**, USA, **1982**. Schätzungen der verkauften Stückzahl reichen von 12,5
  bis 17 Millionen - mehr als bei jedem anderen einzelnen Computermodell.
- Commodore gehörte der Chiphersteller **MOS Technology**, wo 1975 der 6502 entworfen worden war. So
  baute Commodore eigene CPU-, Video- und Soundchips und konnte den C64 billig verkaufen.
- BASIC V2 ist eingebaut - ein altes Microsoft-BASIC mit nur dem Nötigsten. Der C64C (1986) ist
  derselbe Computer in einem flacheren Gehäuse.

## 2. Innen

| Teil | Commodore 64 |
|---|---|
| CPU | 6510 (ein 6502 mit einem kleinen I/O-Port an den Adressen 0 und 1), 0,985 MHz (PAL) / 1,023 MHz (NTSC) |
| RAM | 64 KB, dazu 1 KB Farb-RAM (4 Bit pro Zeichen) |
| ROM | 20 KB: BASIC V2 (8 KB), KERNAL (8 KB, das Betriebssystem), Zeichensatz (4 KB) |
| Video | **VIC-II**: 40 x 25 Text, 320 x 200 Pixel, 16 Farben, **8 Sprites**, Raster-Interrupts |
| Sound | **SID** 6581: 3 Stimmen, 4 Wellenformen, ein analoges Filter - ein echter Synthesizer |
| I/O | 2 x **CIA** 6526: Tastatur, Joysticks, Timer, der serielle Bus, der User-Port |
| Speicher | Diskettenlaufwerk 1541 (5,25", 170 KB pro Seite) am seriellen **IEC**-Bus; Datasette (Kassette) |
| Anschlüsse | 2 Joystick, Expansion-Port (Module), User-Port, serieller Bus, Kassette, Video |

Die 1541 hat ihren eigenen 6502, RAM und ROM: Das Diskettenlaufwerk ist selbst ein kleiner Computer.

## 3. Die Speicheraufteilung

```
$0000-$0001   der Port des 6510: welche ROMs sichtbar sind
$0002-$00FF   Zero Page
$0100-$01FF   der Stapel
$0400-$07E7   der Textbildschirm: 1000 Bytes, eins pro Zeichen (40 x 25)
$0801-$9FFF   BASIC-Programm und Variablen ("38911 BASIC BYTES FREE")
$A000-$BFFF   BASIC-ROM (RAM darunter)
$C000-$CFFF   4 KB freies RAM - ein beliebter Platz für Maschinenprogramme
$D000-$DFFF   die Chips: VIC-II $D000, SID $D400, Farb-RAM $D800, CIA 1 $DC00, CIA 2 $DD00
$E000-$FFFF   KERNAL-ROM (RAM darunter)
```

## 4. Was ihn besonders macht

**Sprites.** Der VIC-II zeichnet 8 kleine Bilder (24 x 21 Pixel) über den Bildschirm, irgendwohin, ohne
dass die CPU ein einziges Pixel zeichnet: Sie schreibt nur die X- und Y-Position in den VIC-II. Spiele
bewegen eine Spielfigur, indem sie zwei Bytes ändern. Und der VIC-II meldet, wenn sich zwei Sprites
berühren (Kollision).

**Raster-Interrupts.** Der VIC-II kann die CPU bei einer gewählten Bildzeile rufen. Ändert man dort die
Rahmenfarbe, hat der Rahmen zwei Farben - das ist der Anfang von Rasterbalken (Einheit 13).

**Farb-RAM.** Der Bildschirm bei `$0400` sagt, *welches* Zeichen; das Farb-RAM bei `$D800` sagt, *in
welcher Farbe*. Zwei Speicher für ein Zeichen - poken Sie ein Zeichen und vergessen Sie seine Farbe,
bleibt es womöglich unsichtbar.

## 5. Im Netz

FujiNet und **Meatloaf** hängen am seriellen IEC-Bus und spielen Diskettenlaufwerke mit besonderen
Gerätenummern. Im Kit spricht der VICE-Emulator (eine FujiNet-Abspaltung) IEC über TCP mit FujiNet-PC
(Einheit 13). In diesem Kurs: das C64-Kit, die C64-Clients von Retro Tron Battle, Retro Game Battle
und Quest of the Four.

## 6. Ausprobieren

```sh
tools/machine.sh c64
```

Der Emulator startet mit `READY.` Tippen Sie in Kleinbuchstaben - der C64 zeigt sie als Großbuchstaben:

```
print fre(0)
poke 53280,0:poke 53281,6
print peek(53280) and 15
poke 1024,1:poke 55296,1
```

53280 (`$D020`) ist die Rahmenfarbe, 53281 der Hintergrund. 1024 ist das erste Byte des Bildschirms,
55296 (`$D800`) das erste Byte des Farb-RAMs.

## Übungen

1. **Ein negativer Speicher.** `print fre(0)` liefert eine negative Zahl. Addieren Sie 65536. Welche
   Zahl vom Startbildschirm bekommen Sie (fast)? Warum war sie negativ? (B4: eine 16-Bit-Zahl, mit
   Vorzeichen gelesen.)
2. **Obere Bits.** `poke 53280,0` und dann `print peek(53280)` liefert 240, nicht 0. Schreiben Sie 240
   binär. Der VIC-II hat nur 4 Bits pro Farbregister: Als was werden die anderen 4 Bits gelesen? Warum
   behebt `and 15` das?
3. **Ein Zeichen an zwei Stellen.** `poke 1024,1:poke 55296,1` setzt ein weißes `A` oben links. Wo ist
   das dritte Zeichen der zweiten Zeile? (40 Zeichen pro Zeile.) Schreiben Sie beide Adressen
   (Bildschirm und Farb-RAM) in Hex.
4. **Finden Sie die Chips.** Wandeln Sie 53248, 54272, 56320 in Hex um: Welche Chips sind das?
5. **Das Diskettenlaufwerk ist ein Computer.** Die 1541 hat ihren eigenen 6502. Nennen Sie einen
   Vorteil und einen Nachteil davon, einen Computer ins Laufwerk zu stecken.

## Fragen

- Warum konnte Commodore den C64 so billig verkaufen?
- Was erspart ein Sprite der CPU?
- Was ist Farb-RAM, und warum braucht der C64 es neben dem Bildschirmspeicher?
- Wie sieht ein FujiNet oder Meatloaf für den C64 aus?
