# S8: Der ZX Spectrum - ein ganzer Rechner in einem Chip und eine Gummitastatur

Der Spectrum war billig, klein und voller Tricks, um Teile zu sparen. Seine Tastatur war aus Gummi,
sein Ton ein einziges Bit, und seine Farben kamen in Blöcken von 8 x 8 Pixeln. Großbritannien liebte
ihn trotzdem: Eine ganze Generation britischer Spieleprogrammierer hat auf ihm angefangen. Diese
Lektion zeigt, was Sinclair weggelassen hat und wie schlau der Rest ist.

Antworten in `notes/S8.md`, Lösungen in `systems/answers.md`, Abschnitt S8.

## 1. Der Rechner

- **Sinclair Research**, Großbritannien, dieselbe Firma wie beim QL (S5). Der **ZX Spectrum** kam im
  **April 1982**: 16 KB für 125 £, 48 KB für 175 £ - ein Bruchteil des Preises eines Apple II.
- Die Hardware von Richard Altwasser, das BASIC im ROM von Steve Vickers (mit Nine Tiles). „ZX" hatte
  schon den ZX80 und ZX81 bezeichnet, schwarz-weiß; „Spectrum" kündigte Farbe an.
- Mehrere Millionen wurden verkauft. In den USA wurde er in Lizenz gebaut (Timex), in Osteuropa und
  der Sowjetunion ohne Lizenz nachgebaut.
- Amstrad (S3) kaufte 1986 Sinclairs Rechner und baute Spectrums mit einer richtigen Tastatur und
  eingebautem Kassetten- oder Diskettenlaufwerk.

## 2. Innen

| Teil | ZX Spectrum 48K |
|---|---|
| CPU | Zilog **Z80A**, 3,5 MHz (dieselbe Familie wie im CPC, S3) |
| RAM | 16 oder 48 KB |
| ROM | 16 KB: Sinclair BASIC und die Kassettenroutinen |
| Die **ULA** | ein eigener Chip (Ferranti) für fast alles andere: Bildschirm, Tastatur, Ton, Kassette |
| Video | 256 x 192 Pixel; **15 Farben** (8 Farben, 7 davon auch in BRIGHT) in Blöcken von 8 x 8 |
| Ton | ein **Beeper**: ein Bit an einen kleinen Lautsprecher, von der CPU geschaltet |
| Speicher | ein normaler **Kassettenrekorder**; später das Microdrive (dieselben Bandschleifen wie beim QL) |
| Anschlüsse | der Platinenstecker hinten (der ganze Bus: hier kommen Erweiterungen dran), TV, EAR und MIC für die Kassette |

Es gibt nur eine Handvoll Chips: die CPU, die ULA, das ROM und die RAMs. ULA und CPU teilen sich die
ersten 16 KB RAM: Wenn beide gleichzeitig wollen, wartet die CPU (*contended memory*).

## 3. Die Speicherkarte

```
    0-16383    ROM, 16 KB: BASIC
16384-22527    der Bildschirm: 6144 Bytes Pixel
22528-23295    die Farben: 768 Attributbytes, eines pro 8x8-Block
23296-23551    der Druckerpuffer
23552-23733    Systemvariablen
23734-...      Kanalinformationen, dann das BASIC-Programm (PROG = 23755)
  ...-65367    Variablen, Arbeitsbereich, der Stack; RAMTOP = 65367
65368-65535    die selbst definierten Zeichen (UDG)
```

Das Handbuch des Spectrum gibt die Adressen dezimal an, und so macht es jeder, der ihn in BASIC
programmiert: `PEEK` und `POKE` nehmen Dezimalzahlen.

## 4. Was ihn besonders macht

**Schlüsselwörter auf den Tasten.** Sie buchstabieren `PRINT` nicht: Am Zeilenanfang zeigt der Cursor
**K** (Keyword-Modus), und die Taste P *ist* `PRINT`. Jede Taste hat bis zu fünf Bedeutungen, auf
und neben ihr gedruckt. Nach dem Schlüsselwort wird der Cursor zum **L** (Buchstaben). `PEEK` braucht
den *erweiterten* Modus: CAPS SHIFT und SYMBOL SHIFT zusammen ergeben einen **E**-Cursor, dann O. Ein
Wort wird als ein einziges Byte gespeichert, als *Token*.

**Attribute.** Jeder 8x8-Block hat ein Byte für seine Farben:

```
Bit   7      6        5 4 3         2 1 0
    FLASH  BRIGHT  PAPER (0-7)    INK (0-7)       0 schwarz 1 blau 2 rot 3 magenta
                                                  4 grün 5 cyan 6 gelb 7 weiß
```

Ein Block kann nur zwei Farben haben. Läuft ein gelbes Sprite über ein rotes, ändert sich die Farbe
des ganzen Blocks: **Colour Clash**, das Markenzeichen des Spectrum.

**Der Bildschirm in Dritteln.** Die Pixelbytes liegen nicht Zeile für Zeile im Speicher: Der
Bildschirm ist in drei Drittel geteilt, und in jedem kommen zuerst die ersten Rasterzeilen aller acht
Zeichenzeilen, dann ihre zweiten. Beim Laden eines Bildes von Kassette sieht man es: Das Bild baut
sich in Streifen auf.

## 5. Im Netz

Ein FujiNet für den Spectrum gibt es nicht. Seine Netzwerkkarte ist das **Spectranet** (Dylan Smith,
um 2010): eine Ethernet-Platine am Platinenstecker mit einem W5100-Chip, der TCP/IP selbst erledigt,
eigenem Flash-ROM und RAM und einem Menü auf der NMI-Taste. Wenn der Spectrum sie aufruft, blendet die
Karte ihren eigenen Speicher unten in den Adressraum ein, wo das ROM liegt. Programme benutzen
**Sockets** (`socket`, `connect`, `recv`) wie unter Linux. Eine Schicht, die darauf
die FujiNet-Aufrufe anbietet (`network_open`, `network_read`), sodass Programme, die für FujiNet
geschrieben sind, auch hier laufen, entsteht gerade ([fujinet-network-zx-spectrum](https://github.com/joergr72idb/fujinet-network-zx-spectrum)). Das ZX-Kit
(`development-kit-zx-spectrum-and-spectranet`, öffentlich) baut den C-Compiler z88dk und den Emulator Fuse
mit einem emulierten Spectranet. In Fuse sind seine Sockets die des PCs.

## 6. Ausprobieren

```sh
tools/machine.sh zx
```

Ein 48K-Spectrum mit dem Spectranet startet im BASIC; oben zeigt das Spectranet seine Version und
IP-Adresse. Auf der PC-Tastatur ist **Shift** CAPS SHIFT, **Strg** (oder Alt) ist SYMBOL SHIFT, die
Rücktaste löscht. Achten Sie auf den Cursor (K, L, E) und tippen Sie:

| Was Sie sehen | Was Sie drücken |
|---|---|
| `CLS` | V, Enter |
| `PRINT 6*7` | P, dann `6`, Strg+B (`*`), `7`, Enter |
| `PRINT PEEK 22528` | P, Shift+Strg (Cursor E), O, dann `22528`, Enter |
| `PRINT PEEK 23635+256*PEEK 23636` | genauso: PEEK ist immer E, dann O |
| `POKE 22528,178` | O, dann `22528`, Strg+N (`,`), `178`, Enter |
| `10 PRINT "hi"` | `10`, P, Strg+P (`"`), `hi`, Strg+P, Enter |
| `RUN` | R, Enter |

Eine falsche Taste im K-Modus ergibt ein ganzes Wort: Die Rücktaste nimmt es zurück.

## Übungen

1. **Der Bildschirm.** 256 x 192 Pixel zu je 1 Bit: wie viele Bytes? Dazu 32 x 24 Attributbytes:
   Wie groß ist der ganze Bildschirm? Vergleichen Sie mit der Bitmap des C64 (8000 Bytes + 1000
   Farben) und mit der Speicherkarte.
2. **Ein Attribut.** `PEEK 22528` ergibt auf einem frischen Spectrum 56. Zerlegen Sie 56 in seine
   Bits: welche Ink, Paper, Bright, Flash?
3. **Ein POKE.** Bevor Sie es ausprobieren: Was macht `POKE 22528,178` mit der linken oberen Ecke?
   Schreiben Sie 178 zuerst binär.
4. **PROG.** `PEEK 23635+256*PEEK 23636` liest eine Systemvariable aus zwei Bytes. Was ist sie, und
   warum wird das zweite Byte mit 256 multipliziert? In welcher Reihenfolge liegen die beiden Bytes?
   (Vergleichen Sie den Z80 mit dem 68000 in S6.)
5. **Die UDGs.** RAMTOP ist 65367, die UDGs beginnen bei 65368. Wie viele Bytes haben sie, und wie
   viele Zeichen zu 8 x 8 Pixeln sind das?

## Fragen

- Was macht die ULA, und warum machte ein Chip statt vieler den Spectrum billig?
- Warum verursacht ein einziges Attributbyte pro 8x8-Block Colour Clash?
- Wie wird eine Taste zum Schlüsselwort, und was steht im Speicher: das Wort oder ein Token?
- Worin unterscheidet sich das Spectranet von einem FujiNet?
