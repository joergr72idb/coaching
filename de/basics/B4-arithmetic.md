# B4: Rechnen - addieren, Überlauf, negative Zahlen

Ein Computer addiert mit Gattern (B2), und zwar mit Zahlen fester Breite (B1: 8 Bit = 0 bis 255). Diese
Lektion zeigt, was diese feste Breite bedeutet: Zahlen, die "überlaufen", negative Zahlen ohne
Minuszeichen und eine andere Art, Zahlen zu speichern, die Taschenrechner benutzen.

Antworten in `notes/B4.md`, Lösungen in `answers.md`, Abschnitt B4.

## 1. Binär addieren

Wie das schriftliche Addieren mit Übertrag im Dezimalsystem, nur mit 1 + 1 = 10 (zwei):

```
  0110 0101      101
+ 0011 1001    +  57
  ---------    -----
  1001 1110      158
```

Spalte für Spalte von rechts: 1+1 = 0 Übertrag 1, 0+0+1 = 1, 1+0 = 1, ...

Eine Spalte davon ist eine kleine Schaltung aus B2: Das **Summenbit** ist A XOR B, der **Übertrag** ist
A AND B (ein "Halbaddierer"; mit dem Übertrag von rechts wird daraus ein "Volladdierer"). Acht
Volladdierer hintereinander addieren zwei Bytes. Das ist das Herz des Rechenwerks jeder CPU.

## 2. Überlauf: wenn das Ergebnis nicht passt

Ein 8-Bit-Register hat kein neuntes Bit:

```
  1111 1111      255
+ 0000 0001    +   1
  ---------
1 0000 0000      256 - aber nur 8 Bits bleiben: 0000 0000 = 0
^ der Übertrag
```

Die Zahl **läuft über** wie ein Kilometerzähler, der von 999999 auf 000000 springt. Die CPU hebt das
verlorene Bit in ihrem **Carry-Flag** auf, damit ein Programm es bemerken und beim nächsten Byte
mitaddieren kann - so addiert eine 8-Bit-CPU 16- oder 32-Bit-Zahlen.

Mathematisch ist 8-Bit-Rechnen Rechnen **modulo 256**: Jedes Ergebnis ist der Rest nach der Division
durch 256.

**Echtes Beispiel:** Der Atari zählt die Bilder in einem 3-Byte-Zähler (24 Bit) - nach 3,9 Tagen
springt er auf 0. Die Blues BBS rechnet "Zeit seit" als `(now - start) & 0xFFFFFF`, damit der Überlauf
nicht schadet (Einheit 6).

## 3. Negative Zahlen: Zweierkomplement

In einem Byte gibt es kein Minuszeichen. Der Trick, den praktisch jeder Computer benutzt:

> **-x ist die Zahl, die 0 ergibt, wenn man x dazuaddiert** (mit dem Überlauf aus Abschnitt 2).

Was ergibt 0, wenn man 1 dazuaddiert? `1111 1111`: 255 + 1 = 256 = 0 in 8 Bit. Also steht `$FF` für
**-1**.

So bilden Sie -x: **alle Bits kippen und 1 addieren.**

```
 5     = 0000 0101
kippen   1111 1010
 +1      1111 1011  = -5   Probe: 0000 0101 + 1111 1011 = 1 0000 0000 = 0  (8 Bit)
```

Mit diesem "Zweierkomplement" fasst ein vorzeichenbehaftetes Byte **-128 bis +127**; **Bit 7 ist das
Vorzeichen** (1 = negativ). Dieselben 8 Bits bedeuten Verschiedenes, je nachdem, wie das Programm sie
liest:

| Bits | ohne Vorzeichen | mit Vorzeichen |
|---|---|---|
| `0000 0001` | 1 | 1 |
| `0111 1111` | 127 | 127 |
| `1000 0000` | 128 | -128 |
| `1111 1111` | 255 | -1 |

Das Schöne daran: Dem Addierer ist es egal. Addieren funktioniert für beide gleich - Subtrahieren
`a - b` ist einfach `a + (-b)`.

## 4. BCD: Dezimalziffern in einem Byte

Manche Rechner speichern Dezimalziffern direkt, zwei pro Byte, eine pro Nibble - **binär codierte
Dezimalzahlen** (BCD): Aus `1987` werden die Bytes `19 87`. Jedes Nibble ist nur 0-9 (`A`-`F` kommen
nie vor). Taschenrechner und Atari BASIC speichern Zahlen so (`1987` ist in Atari BASIC
`41 19 87 00 00 00`). Der 6502 hat sogar einen Dezimalmodus, der BCD direkt addiert.

## Übungen

**1. Binär addieren** (8 Bit; prüfen Sie dezimal)

a) `0000 1111 + 0000 0001`   b) `0101 0101 + 0010 1010`   c) `1000 0000 + 1000 0000` - was bleibt,
und was steht im Übertrag?

**2. Überlauf**

a) 8 Bit: 250 + 10 = ?   b) 16 Bit: `$FFFF` + 2 = ?   c) 8 Bit: 3 - 5 = ? (ohne Vorzeichen)
d) Der Bildzähler des Atari hat 24 Bit und zählt 50-mal pro Sekunde. Zeigen Sie, dass er nach etwa
   3,9 Tagen überläuft.
e) Die BBS hat `start = 16,777,000` gespeichert; jetzt zeigt der Zähler `200`. Berechnen Sie
   `(200 - 16777000) & 0xFFFFFF`. Wie viele Sekunden sind das?

**3. Zweierkomplement**

a) Schreiben Sie -1, -2, -16, -128 als 8-Bit-Binärzahl und in Hex.
b) Welcher vorzeichenbehaftete Wert ist `$F6`? `$80`? `$7F`?
c) Rechnen Sie `7 - 3` als `7 + (-3)` in 8-Bit-Binär.
d) Warum gibt es eine negative Zahl mehr als positive (-128, aber nur +127)?

**4. Halbaddierer** (wieder B2)

Schreiben Sie die Wahrheitstabelle eines Halbaddierers: Eingänge A, B; Ausgänge SUM und CARRY. Welche
Gatter berechnen SUM und CARRY?

**5. BCD**

a) Schreiben Sie 42 und 1988 in BCD. b) Ist `$3A` ein gültiges BCD-Byte? Warum nicht? c) Was ist der
Dezimalwert der BCD-Bytes `20 26`?

**6. Denkfrage**

Ein Spiel speichert einen Punktestand in einem Byte. Ein Spieler bekommt den 256. Punkt. Was sehen
die anderen auf dem Bildschirm, und wie hätten Sie das vermieden?
