# D3: Rechnen mit Gattern - vom Halbaddierer zum 2-Bit-Addierer

In B4 haben Sie Binärzahlen auf Papier addiert: Spalte für Spalte, mit Übertrag. Hier bauen Sie das aus
Gattern. Erst eine Spalte, dann eine Spalte, die einen Übertrag annimmt, dann zwei Spalten
nebeneinander - und das Ergebnis erscheint auf der 7-Segment-Anzeige. Am Ende wissen Sie, was im
Addierer jeder CPU steckt.

Antworten in `notes/D3.md`, Lösungen in `digital/answers.md`, Abschnitt D3. Nach D2; B4 (binär
addieren) hilft.

## 1. Eine Spalte auf Papier

Zwei einzelne Bits zu addieren ergibt vier Fälle:

| A | B | A + B | Übertrag | Summe |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 2 = `10` | 1 | 0 |

Schauen Sie sich die Spalten **Summe** und **Übertrag** an und vergleichen Sie sie mit den vier
Wahrheitstabellen aus D2. Beide Gatter kennen Sie schon.

## 2. Der Halbaddierer

Summe = A XOR B, Übertrag = A UND B. Auf dem Board: **S0 = A, S1 = B**.

| Von | Nach | Was |
|---|---|---|
| +5 V, GND | IC 3 Buchsen 16, 7 und IC 2 Buchsen 16, 7 | Versorgung für XOR und UND |
| S 0 | IC 3 Buchse 1 und IC 2 Buchse 1 | A |
| S 1 | IC 3 Buchse 2 und IC 2 Buchse 2 | B |
| IC 3 Buchse 3 | D 0 | Summe |
| IC 2 Buchse 3 | D 1 | Übertrag |

Einschalten und addieren: 1 + 1 sollte nur D1 leuchten lassen - `10`, gelesen mit Bit 0 links, wie
immer auf diesem Board.

## 3. Der Volladdierer

Der Halbaddierer schafft die zweite Spalte einer Summe nicht, denn dort sind **drei** Bits zu addieren:
A, B und der Übertrag aus der Spalte davor. Das ist der **Volladdierer**. **S2 = Übertrag hinein.**

Die **Summe** ist 1, wenn eine ungerade Anzahl der drei Eingänge 1 ist: `A XOR B XOR Cin` - zwei
XOR-Gatter.

Der **Übertrag hinaus** ist 1, wenn A und B beide 1 sind, oder wenn der Übertrag hereinkommt und genau
eins von A, B 1 ist. Mit P = A XOR B (das haben Sie schon von der Summe):

```
Cout = (A ∧ B) ∨ (Cin ∧ P)
```

Das braucht ein ODER - und das Board hat keins (D2). Aber De Morgan hilft: `X ∨ Y = ¬(¬X ∧ ¬Y)`, und
`¬(A ∧ B)` ist einfach ein NAND. Also:

```
Cout = NAND( NAND(A, B), NAND(Cin, P) )
```

Drei NANDs, kein ODER, kein NICHT. Chipentwickler lieben diese Form.

| Von | Nach | Was |
|---|---|---|
| +5 V, GND | IC 3 und IC 4, Buchsen 16 und 7 | Versorgung |
| S 0, S 1 | IC 3 Buchsen 1, 2 | A, B in XOR 1 |
| IC 3 Buchse 3 | IC 3 Buchse 4 | P in XOR 2 |
| S 2 | IC 3 Buchse 5 | Cin in XOR 2 |
| IC 3 Buchse 6 | D 0 | **Summe** |
| S 0, S 1 | IC 4 Buchsen 1, 2 | NAND(A, B) |
| S 2 | IC 4 Buchse 4 | NAND(Cin, P) ... |
| IC 3 Buchse 3 | IC 4 Buchse 5 | ... P |
| IC 4 Buchsen 3 und 6 | IC 4 Buchsen 11 und 12 | das letzte NAND |
| IC 4 Buchse 10 | D 1 | **Übertrag hinaus** |

Gehen Sie alle acht Kombinationen von S0, S1, S2 durch und füllen Sie die Tabelle in Ihren Notizen aus.
Dann öffnen Sie den **Schaltplan** - er ist leichter zu verfolgen als die Kabel.

## 4. Zwei Bits und eine Anzeige

Jetzt addieren Sie zwei 2-Bit-Zahlen: **A = S1 S0, B = S3 S2** (je 0-3). In Spalte 0 kommt kein
Übertrag herein: Ein Halbaddierer genügt. Spalte 1 braucht einen Volladdierer, gespeist mit dem Übertrag
aus Spalte 0. Das Board hat genau genug Gatter: 3 der 4 XORs, 1 UND, 3 der 4 NANDs.

| Von | Nach | Was |
|---|---|---|
| +5 V, GND | IC 2, IC 3, IC 4, Buchsen 16 und 7 | Versorgung |
| S 0, S 2 | IC 3 Buchsen 1, 2 und IC 2 Buchsen 1, 2 | A0, B0: Halbaddierer |
| IC 3 Buchse 3 | D 0 | Summenbit 0 |
| S 1, S 3 | IC 3 Buchsen 4, 5 | A1 XOR B1 = P1 |
| IC 3 Buchse 6, IC 2 Buchse 3 | IC 3 Buchsen 11, 12 | P1 XOR Übertrag 0 |
| IC 3 Buchse 10 | D 1 | Summenbit 1 |
| S 1, S 3 | IC 4 Buchsen 1, 2 | NAND(A1, B1) |
| IC 2 Buchse 3, IC 3 Buchse 6 | IC 4 Buchsen 4, 5 | NAND(Übertrag 0, P1) |
| IC 4 Buchsen 3 und 6 | IC 4 Buchsen 11 und 12 | das letzte NAND |
| IC 4 Buchse 10 | D 2 | Übertrag hinaus = Bit 2 |

Die **7-Segment-Anzeige** (oben rechts) zeigt eine Hex-Ziffer aus vier Eingängen mit den Wertigkeiten
**1, 2, 4, 8**, dazu ein Eingang **E**. Mit E auf 0 folgt die Anzeige ihren Eingängen; mit E auf 1 hält
sie den letzten Wert fest (ein *Latch*). Verdrahten Sie: das Signal von D 0 (IC 3 Buchse 3) → **1**,
IC 3 Buchse 10 → **2**, IC 4 Buchse 10 → **4**, GND → **8**, GND → **E**.

Einschalten, 3 + 3 einstellen und die Anzeige ablesen.

## Übungen

1. **Warum "halb"?** Füllen Sie die Tabelle des Halbaddierers am Board aus. Was kann ein Halbaddierer
   nicht, das Sie für die zweite Spalte einer Summe brauchen?
2. **Der Volladdierer.** Füllen Sie alle acht Zeilen aus. Zählen Sie dann in jeder Zeile, wie viele der
   drei Eingänge 1 sind, und vergleichen Sie mit der Summenspalte. Wie lautet die Regel? Wo ist sie
   Ihnen schon begegnet?
3. **Beweis mit De Morgan.** Zeigen Sie auf Papier, dass `NAND(NAND(A, B), NAND(Cin, P))` gleich
   `(A ∧ B) ∨ (Cin ∧ P)` ist. Zwei Schritte aus B2 genügen.
4. **Die Anzeige.** a) Rechnen Sie 2 + 1, 3 + 1 und 3 + 3 erst im Kopf, dann am Board. b) Was ist das
   größte Ergebnis, und warum braucht ein 2-Bit-Addierer **drei** Ausgangsbits? c) Lassen Sie Eingang 8
   der Anzeige offen: Was passiert, und warum? (D1.) d) Trainer aus: Verbinden Sie E mit **S 7** statt
   mit GND. Mit S7 unten einschalten, 2 + 1 einstellen, dann S7 nach oben und die anderen Schalter
   ändern. Was tut die Anzeige? Und wenn S7 wieder nach unten geht?
5. **Größere Addierer.** Bauen Sie mit diesem Entwurf einen Addierer für **8 Bits**: einen Halbaddierer
   für Bit 0, einen Volladdierer (2 XOR + 3 NAND) für jedes weitere Bit. a) Wie viele Gatter, und wie
   viele Chips mit je vier Gattern? b) Der Übertrag muss durch jede Spalte. Durch wie viele Gatter läuft
   er von Bit 0 bis zum Übertrag hinaus von Bit 7? Wenn ein LS-Gatter etwa 10 ns braucht, wie lange
   dauert es, bis der Übertrag aus Bit 7 gültig ist? c) Ein 6502 mit 1 MHz hat 1000 ns pro Taktzyklus.
   Ist das ein Problem?

## Fragen

- Warum ist Addieren "nur Logik"? Was weiß ein Gatter über Zahlen?
- Welche zwei Signale des Volladdierers haben ihre Namen vom Rechnen auf Papier?
- Warum zeigt der Simulator die Summe sofort, während ein echter Addierer Zeit braucht?
- Das Board hat neben der Anzeige eine ALU (SN74LS382). Was erwarten Sie, was sie tut?

Beispielschaltungen (Projekt → Datei importieren): `digital/projects/d3-half-adder.json`,
`d3-full-adder.json`, `d3-two-bit-adder.json` - bauen Sie zuerst Ihre eigenen.
