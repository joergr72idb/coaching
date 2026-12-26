# B2: Boolesche Algebra und Logikgatter

George Boole beschrieb 1854, wie man mit "wahr" und "falsch" rechnet. Hundert Jahre später wurde
daraus die Mathematik jedes Computers: Ein Chip ist aus **Gattern** gebaut, und jedes davon berechnet
eine kleine boolesche Funktion seiner Eingänge. In dieser Lektion lernen Sie die Gatter kennen, wie
man sie mit Wahrheitstabellen beschreibt, und wie man eine echte Schaltung aus dem FujiNet für den
CPC liest.

Antworten in `notes/B2.md`, Lösungen in `answers.md`, Abschnitt B2.

## 1. Die Grundoperationen

Es gibt nur zwei Werte: **0** (falsch, niedrige Spannung) und **1** (wahr, hohe Spannung).

| Name | Geschrieben | Ergebnis ist 1, wenn ... |
|---|---|---|
| NOT (nicht) | ¬A, /A, A̅, `!A`, `~A` | A 0 ist (es kehrt den Wert um) |
| AND (und) | A ∧ B, A · B, `A & B` | **beide** Eingänge 1 sind |
| OR (oder) | A ∨ B, A + B, `A \| B` | **mindestens ein** Eingang 1 ist |
| XOR (exklusiv oder) | A ⊕ B, `A ^ B` | die Eingänge **verschieden** sind |
| NAND | ¬(A ∧ B) | NOT von AND: nicht beide sind 1 |
| NOR | ¬(A ∨ B) | NOT von OR: keiner ist 1 |

## 2. Wahrheitstabellen

Eine Wahrheitstabelle listet jede Kombination der Eingänge und den Ausgang auf. Bei zwei Eingängen
gibt es vier Kombinationen:

| A | B | AND | OR | XOR | NAND | NOR |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 |

Bei *n* Eingängen gibt es 2^n Zeilen - bei drei Eingängen 8, bei vier 16. (B1: wieder die
Zweierpotenzen.)

## 3. Rechenregeln

| Regel | AND | OR |
|---|---|---|
| mit 0 | A ∧ 0 = 0 | A ∨ 0 = A |
| mit 1 | A ∧ 1 = A | A ∨ 1 = 1 |
| mit sich selbst | A ∧ A = A | A ∨ A = A |
| mit seinem Gegenteil | A ∧ ¬A = 0 | A ∨ ¬A = 1 |
| Reihenfolge egal | A ∧ B = B ∧ A | A ∨ B = B ∨ A |

Doppeltes NOT: ¬¬A = A.

**Die Gesetze von De Morgan** - die nützlichsten Regeln in der Hardware:

```
¬(A ∧ B) = ¬A ∨ ¬B        "nicht beide"   ist dasselbe wie "mindestens einer nicht"
¬(A ∨ B) = ¬A ∧ ¬B        "keiner"        ist dasselbe wie "beide nicht"
```

Prüfen Sie sie selbst mit einer Wahrheitstabelle (Übung 2).

## 4. Gatter: Logik zum Kaufen

Ein Gatter ist eine winzige Schaltung, die eine Funktion berechnet. Es gibt sie zu viert bis zu
sechst pro Chip, zum Beispiel in der 74er-Reihe, die es seit den 1960ern gibt:

```
 74LVC02:  vier NOR-Gatter      74LVC08: vier AND-Gatter      74LVC04: sechs NOT-Gatter
 74LVC1G11: ein AND-Gatter mit drei Eingängen (auf der FujiNet-CPC-Platine)
```

**Jede** Funktion lässt sich allein aus NAND-Gattern bauen (oder allein aus NOR-Gattern). Ein NOT ist
ein NAND mit verbundenen Eingängen: ¬(A ∧ A) = ¬A.

## 5. Low-aktiv: wenn 0 "ja" bedeutet

Viele Signale in einem Computer sind **low-aktiv**: Das Signal tut seine Arbeit, wenn es **0** ist.
Man schreibt sie mit einem Schrägstrich oder Strich darüber: `/RD` ("lesen, low-aktiv"), `/WR`,
`/IORQ`, `/ROMEN`.

```
/RD = 1   der Z80 liest gerade nicht
/RD = 0   der Z80 liest gerade
```

Warum? Teils Geschichte und Elektronik (eine Leitung auf Masse zu ziehen ist einfach und sicher). Für
Sie heißt das: Lesen Sie `/RD = 0` als "Lesen ist aktiv". Die meisten Fehler in der Hardware-Logik
sind Fehler mit low-aktiven Signalen.

## Übungen

**1. Wahrheitstabellen**

a) Schreiben Sie die Wahrheitstabelle für `A ∧ ¬B` (A und nicht B).
b) Schreiben Sie die Wahrheitstabelle für ein AND mit 3 Eingängen (`A ∧ B ∧ C`). Wie viele Zeilen?
   In wie vielen ist der Ausgang 1?

**2. De Morgan**

Beweisen Sie `¬(A ∧ B) = ¬A ∨ ¬B` mit einer Wahrheitstabelle: eine Spalte für jede Seite. Sie müssen
in allen vier Zeilen gleich sein.

**3. Nur aus NAND bauen**

a) Bauen Sie NOT aus einem NAND. b) Bauen Sie AND aus zwei NANDs. c) (schwerer) Bauen Sie OR aus drei
NANDs. Tipp: De Morgan - `A ∨ B = ¬(¬A ∧ ¬B)`.

**4. Eine echte Schaltung: ROMDIS auf dem FujiNet für den CPC**

Die Platine muss das eigene ROM des CPC genau dann abschalten, wenn ihr ROM ausgewählt ist (Signal
ROMSEL = 1) **und** die CPU den oberen ROM-Bereich liest (Adressleitungen A15 = 1 und A14 = 1). Ein
Gatter erledigt das: ein 74LVC1G11, ein AND mit 3 Eingängen.

a) Schreiben Sie die Wahrheitstabelle für `ROMDIS_EN = ROMSEL ∧ A15 ∧ A14`.
b) Der obere ROM-Bereich ist `$C000-$FFFF`. Schreiben Sie `$C000` und `$FFFF` binär (B1). Was haben A15
   und A14 (die zwei höchsten Bits) im ganzen Bereich gemeinsam? Und bei `$8000`?

**5. Eine echte Schaltung mit low-aktiven Signalen: die Datenbussteuerung**

Auf derselben Platine entscheidet ein 74LVC02 (vier NOR-Gatter), in welche Richtung der
Datenbuspuffer arbeitet. Zwei seiner Gatter berechnen:

```
DIR  = NOR(/RD, /DRIVE)        DIR = 1: die Platine sendet zum CPC;  DIR = 0: sie hört zu
/OE  = NOR(/RD, DRIVE)         /OE = 0: der Puffer ist an;  /OE = 1: er ist aus
       wobei DRIVE = NOT /DRIVE (Gatter 1 desselben Chips)
```

`/RD` ist 0, solange der CPC liest; `/DRIVE` ist 0, wenn die Platine antworten will.

a) Füllen Sie diese Tabelle aus:

| /RD | /DRIVE | DRIVE | DIR | /OE | Puffer an? | Richtung |
|---|---|---|---|---|---|---|
| 1 | 1 | | | | | |
| 1 | 0 | | | | | |
| 0 | 1 | | | | | |
| 0 | 0 | | | | | |

b) In welcher Zeile legt die Platine Daten auf den Bus des CPC? Ergibt das Sinn?
c) Warum ist es wichtig, dass der Puffer in Zeile 3 **aus** ist (der CPC liest, aber nicht von uns)?
   Was würde sonst passieren? (Tipp: Wer antwortet sonst noch auf ein Lesen?)
d) Gatter 1 ist `DRIVE = NOR(/DRIVE, /DRIVE)`. Welches einfache Gatter ist ein NOR mit verbundenen
   Eingängen?

**6. Bits und Logik zusammen** (ein Vorgeschmack auf B3)

`&` in C arbeitet Bit für Bit: Bit 0 mit Bit 0, Bit 1 mit Bit 1 und so weiter.

a) `1100 1010 & 0000 1111` = ?   b) `1100 1010 | 0000 1111` = ?   c) `1100 1010 ^ 1111 1111` = ?
d) Was macht `& 0000 1111` mit einem beliebigen Byte? Und `^ 1111 1111`?
