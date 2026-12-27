# S5: Der Sinclair QL - 32 Bit und Multitasking im Jahr 1984

Der QL war seiner Zeit voraus und zugleich zu spät. Ein Prozessor aus der 68000-Familie, ein
Multitasking-Betriebssystem und ein eingebautes Netzwerk - in einem Heimcomputer vom Januar 1984, im
selben Monat wie der Apple Macintosh. Er verkaufte sich schlecht, hat aber heute noch Fans, und dieser
Kurs baut ein FujiNet für ihn.

Antworten in `notes/S5.md`, Lösungen in `systems/answers.md`, Abschnitt S5.

## 1. Der Rechner

- **Sinclair Research**, Großbritannien (Clive Sinclair, der auch den ZX81 und den ZX Spectrum baute).
  "QL" steht für *Quantum Leap* (Quantensprung). Angekündigt im **Januar 1984**, mit Monaten Verspätung
  geliefert; die ersten Geräte trugen einen Teil des ROMs in einem externen Stecker.
- Gedacht für kleine Büros: Vier Büroprogramme von Psion lagen bei (Textverarbeitung,
  Tabellenkalkulation, Datenbank, Diagramme).
- **Linus Torvalds** hatte als Jugendlicher in Finnland einen QL und programmierte ihn bis in die Tiefe -
  Jahre bevor er Linux begann.
- 1986 kaufte Amstrad (S3) das Computergeschäft von Sinclair und stellte den QL ein.

## 2. Innen

| Teil | Sinclair QL |
|---|---|
| CPU | Motorola **68008**, 7,5 MHz: innen 32-Bit-Register (8 Daten-, 8 Adressregister), außen ein 8-Bit-Datenbus, 20 Adressleitungen (1 MB) |
| RAM | 128 KB, davon 32 KB Bildschirm; erweiterbar |
| ROM | 48 KB: das Betriebssystem **QDOS** und **SuperBASIC** |
| Video | ZX8301 (Sinclairs Chip, frischt auch das RAM auf): Modus 4: 512 x 256 in 4 Farben, Modus 8: 256 x 256 in 8 Farben |
| Weitere Chips | ZX8302: Microdrives, Netzwerk, serielle Ausgabe, Uhr. Intel 8049 ("IPC"): Tastatur, Sound, serielle Eingabe |
| Speicher | 2 eingebaute **Microdrives**: eine Bandschleife in einer kleinen Kassette, etwa 100 KB |
| Anschlüsse | 2 seriell (`ser1`, `ser2`), **2 Netzwerkanschlüsse (QLAN)**, 2 Joystick, ROM-Modulport, Erweiterungssteckplatz, Monitor/Fernseher |

Der QL hatte 1984 ein eingebautes Netzwerk: mehrere QLs an einem Kabel - aber nur QL mit QL.

## 3. Die Speicheraufteilung

Der 68008 zählt bis 1 MB, deshalb haben die Adressen 5 Hex-Ziffern:

```
$00000-$0BFFF   ROM, 48 KB: QDOS und SuperBASIC
$0C000-$0FFFF   ROM-Modulport, 16 KB - hier sitzt das ROM der FujiNet-Platine
$18000-$1BFFF   I/O: der ZX8302, der ZX8301, die Verbindung zum IPC
$20000-$27FFF   der Bildschirm, 32 KB
$28000-...      Systemvariablen, dann Tabellen, der gemeinsame Heap, SuperBASIC, Programme
   ...$3FFFF    das Ende der 128 KB
$40000-$BFFFF   Platz für Erweiterungs-RAM
$C0000-$FFFFF   ROMs und I/O von Erweiterungskarten
```

Ein nicht erweiterter QL ignoriert die Adressleitungen A18 und A19: Oberhalb von `$40000` wiederholen
sich die ersten 256 KB.

## 4. Was ihn besonders macht

**Multitasking.** QDOS führt mehrere Programme ("Jobs") gleichzeitig aus und schaltet viele Male pro
Sekunde zwischen ihnen um - 1984, auf einem Heimcomputer. Fenster auf dem Bildschirm sind *Kanäle*:
`#0` ist die Befehlszeile, `#1` und `#2` die Ausgabefenster.

**Geräte mit Namen.** Alles ist ein Kanal mit einem Gerätenamen: `scr_`, `con_` (Bildschirm und
Tastatur), `ser1_`, `mdv1_` (Microdrive), `win1_` (Festplatte im Emulator) - und im FujiNet-ROM dieses
Kurses `n1_` bis `n8_`: `OPEN #3,"n1_tcp://host:port/"`.

**SuperBASIC** ist strukturiert: Prozeduren mit Parametern und Namen, `REPeat`/`END REPeat`-Schleifen,
`IF`-Blöcke über mehrere Zeilen. Großbuchstaben in einem Schlüsselwort (`DEFine PROCedure`) zeigen die
Kurzform, die man tippen darf.

## 5. Im Netz

Ein FujiNet für den QL gab es nicht - also baut der Trainer eins ([fujinet-ql](https://github.com/joergr72idb/fujinet-ql), kein offizielles FujiNet-Projekt; der Trainer kann
es zeigen). Eine Platine im ROM-Modulport trägt den Treiber in ihrem ROM; beim Start bindet
QDOS das Gerät `n1_`-`n8_` und die BASIC-Befehle `FN_INFO`, `FN_GET` und `FN_LINK` ein. Der Modulport
kann nur gelesen werden, also reisen Bytes zum FujiNet in der *Adresse* eines Lesezugriffs. Im Emulator
funktioniert es; die echte Platine kommt als Nächstes. Quest of the Four hat einen QL-Client (Haus
SINCLAIR).

## 6. Ausprobieren

```sh
tools/machine.sh ql
```

Der QL startet in SuperBASIC mit 128 KB, wie 1984 verkauft. Sie tippen im unteren Fenster (`#0`), die
Ergebnisse erscheinen im rechten (`#1`). Tippen Sie:

```
paper 0: ink 4: border 4,2: cls
print ver$
print peek_l(163872)
print peek_l(163872)-131072
100 DEFine PROCedure square(n)
110   PRINT n;" squared is ";n*n
120 END DEFine
square 12
for i=1 to 5: print i
mode 8
```

`peek_l` liest ein Langwort: 4 Bytes auf einmal, eine 32-Bit-Zahl.

## Übungen

1. **128 KB.** 163872 ist `$28020`, eine Systemvariable: das obere Ende des RAMs. Schreiben Sie 262144
   und 131072 in Hex. Wo beginnt und endet das RAM? Warum ist das Ergebnis der letzten Zeile genau
   128 KB?
2. **Fünf Hex-Ziffern.** Warum haben QL-Adressen 5 Hex-Ziffern und die des C64 4? Wie viele
   Adressleitungen hat jeder Prozessor?
3. **Der Bildschirm.** 512 x 256 Pixel in 4 Farben: wie viele Bytes? Und 256 x 256 in 8 Farben (Modus 8
   benutzt 4 Bits pro Pixel, eins davon fürs Blinken)? Vergleichen Sie mit der Speicheraufteilung.
4. **Das Spiegelbild.** Welche Adresse erreicht ein Lesen von `$4C000` auf einem QL ohne Erweiterung
   wirklich? Und `$CC000`? (Die Adressleitungen A18 und A19 werden ignoriert.) Warum ist das für ein
   ROM im Modulport wichtig?
5. **Eine Prozedur.** Schreiben Sie eine Prozedur `table n`, die `n x 1` bis `n x 10` ausgibt.

## Fragen

- Was bedeutet "innen 32 Bit, außen 8 Bit" beim 68008?
- Was ist Multitasking, und warum war es 1984 ungewöhnlich?
- Was ist ein Kanal in QDOS? Nennen Sie vier Geräte.
- Wie kann eine Platine an einem Port, der nur *gelesen* werden kann, Bytes an FujiNet senden?
