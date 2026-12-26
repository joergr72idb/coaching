# B1: Zahlensysteme - dezimal, binär, hexadezimal

Ein Computer kennt nur zwei Zustände: Strom oder kein Strom, 1 oder 0. Alles andere - Zahlen,
Buchstaben, Bilder, Klang, Programme - ist aus diesen beiden gebaut. Um zu lesen, was ein Computer
speichert, brauchen Sie drei Schreibweisen für Zahlen: **dezimal** (unsere), **binär** (die des
Computers) und **hexadezimal** (die Kurzschreibweise für binär).

Schreiben Sie Ihre Antworten in `notes/B1.md`. Lösungen: `answers.md`, Abschnitt B1 - erst nach dem
Versuchen.

## 1. Dezimal: was Sie schon kennen, genau betrachtet

Wir zählen mit zehn Ziffern, 0 bis 9. Die **Stelle** einer Ziffer bestimmt ihren Wert:

```
   1     9     8     7
   |     |     |     +--  7 x    1  (10^0)
   |     |     +--------  8 x   10  (10^1)
   |     +--------------  9 x  100  (10^2)
   +--------------------  1 x 1000  (10^3)
                         = 1987
```

Das ist ein **Stellenwertsystem** mit der **Basis 10**. Jede Stelle ist zehnmal so viel wert wie die
rechts daneben. Daran ist nichts Besonderes - wir nehmen zehn, weil wir zehn Finger haben.

## 2. Binär: Basis 2

Binär hat zwei Ziffern, 0 und 1. Jede Stelle ist **doppelt** so viel wert wie die rechts daneben:

```
Stelle:     7    6    5    4    3    2    1    0
Wert:     128   64   32   16    8    4    2    1
```

Beispiel: `1001 1011` (binär)

```
  1    0    0    1    1    0    1    1
128 +  0 +  0 + 16 +  8 +  0 +  2 +  1  = 155
```

Eine Binärziffer ist ein **Bit**. Acht Bits sind ein **Byte**. Ein Byte kann 2^8 = 256 verschiedene
Werte aufnehmen: 0 bis 255. Lernen Sie die Reihe der Werte (1, 2, 4, 8, 16, 32, 64, 128, dann 256,
512, 1024 ...) auswendig - Sie brauchen sie jeden Tag.

**Dezimal nach binär**, Methode 1 - die größte Zweierpotenz abziehen, die hineinpasst:

```
155:  128 passt -> 1, Rest 27
       64 nein  -> 0
       32 nein  -> 0
       16 passt -> 1, Rest 11
        8 passt -> 1, Rest 3
        4 nein  -> 0
        2 passt -> 1, Rest 1
        1 passt -> 1, Rest 0         -> 1001 1011
```

Methode 2 - immer wieder durch 2 teilen, die Reste **von unten nach oben** lesen:

```
155 / 2 = 77 Rest 1
 77 / 2 = 38 Rest 1
 38 / 2 = 19 Rest 0
 19 / 2 =  9 Rest 1
  9 / 2 =  4 Rest 1
  4 / 2 =  2 Rest 0
  2 / 2 =  1 Rest 0
  1 / 2 =  0 Rest 1                  -> 1001 1011
```

## 3. Hexadezimal: Basis 16, die Kurzform von binär

Binär ist lang und schwer zu lesen. Hexadezimal ("Hex") hat sechzehn Ziffern: 0-9 und dann A-F:

| hex | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dezimal | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| binär | 0000 | 0001 | 0010 | 0011 | 0100 | 0101 | 0110 | 0111 | 1000 | 1001 | 1010 | 1011 | 1100 | 1101 | 1110 | 1111 |

Der Trick: **eine Hex-Ziffer sind genau vier Bits** (ein "Nibble"). Deshalb braucht das Umwandeln
zwischen binär und hex keine Rechnung - fassen Sie die Bits von rechts in Vierergruppen zusammen:

```
1001 1011          binär
   9    B          hex      -> 9B
```

Und zurück: Jede Hex-Ziffer wird zu vier Bits. Ein Byte sind immer genau **zwei** Hex-Ziffern
(`00` bis `FF`), eine 16-Bit-Adresse immer vier (`0000` bis `FFFF`).

Hex nach dezimal, über den Stellenwert (jede Stelle ist 16-mal so viel wert wie die rechts daneben):

```
9B = 9 x 16 + 11 = 155
FBBA = 15 x 4096 + 11 x 256 + 11 x 16 + 10 = 64442
```

## 4. Wie die verschiedenen Rechner es schreiben

Dieselbe Zahl, `155`, in den Schreibweisen, die Ihnen in diesem Kurs begegnen:

| Wo | Hex | Binär |
|---|---|---|
| C, Python, die meisten modernen Sprachen | `0x9B` | `0b10011011` |
| 6502-Assembler (Atari, C64, Apple II) | `$9B` | `%10011011` |
| CPC-BASIC (Locomotive BASIC) | `&9B` | `&X10011011` |
| Z80-Assembler (CPC) | `9Bh` oder `#9B` oder `&9B` | |
| Hexdump-Werkzeuge (`xxd`) | `9b` | |

Wenn eine Zahl kein Präfix hat, ist sie meistens dezimal - aber prüfen Sie es. `10` kann zehn, zwei
oder sechzehn sein.

## Übungen

**1. Binär nach dezimal**

a) `0000 1111`   b) `1000 0000`   c) `1111 1111`   d) `0110 0100`   e) `0100 0001`

**2. Dezimal nach binär** (8 Bit; benutzen Sie jede Methode mindestens einmal)

a) 64   b) 100   c) 127   d) 200   e) 255

**3. Binär nach hex und zurück**

a) `1100 0000` → hex   b) `0111 1111` → hex   c) `A5` → binär   d) `3C` → binär

**4. Hex nach dezimal**

a) `$FF`   b) `$C000` (wo der freie RAM-Block des C64 beginnt)   c) `&FBBA` (ein Port des FujiNet
für den CPC)   d) `$D020` (das Rahmenfarbregister des C64)

**5. Dezimal nach hex**

a) 6502   b) 1987   c) 6128   d) 53280 - vergleichen Sie mit 4d. Suchen Sie dann `POKE 53280` in
`../development-kit-c64-and-fujinet/samples/hello.bas`. Was macht diese Zeile?

**6. Denkfragen**

a) Wie viele verschiedene Werte passen in 16 Bit? Warum haben 8-Bit-Computer höchstens 64 KB
   Speicher ("K" = 1024 hier)?
b) Warum mögen Programmierer für Speicheradressen Hex lieber als dezimal? (Versuchen Sie, `$C000`,
   `$D000`, `$E000` dezimal zu schreiben.)
c) Was ist die größte Zahl mit 3 Hex-Ziffern? Mit 3 Dezimalziffern? Warum der Unterschied?
d) Ein FujiNet-Paket beginnt mit dem Byte `C0`. Schreiben Sie es binär. Warum könnte jemand so einen
   "selten aussehenden" Wert als Markierung wählen?

**7. Prüfen Sie sich mit dem Computer**

```sh
python3 -c "print(bin(155), hex(155), int('9B', 16), int('10011011', 2))"
```

Benutzen Sie das erst, **nachdem** Sie von Hand gerechnet haben. Das Ziel ist, es schnell im Kopf zu
können - Hex begegnet Ihnen in jeder Einheit.
