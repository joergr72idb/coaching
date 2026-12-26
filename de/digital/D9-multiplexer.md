# D9: Zwei Quellen, eine Leitung - der Multiplexer

Eine CPU hat viele Register, aber ihre ALU hat nur zwei Eingänge. Im Z80 (S3) wählen drei Bits des
Befehls (`rrr`), **welches** Register in die ALU geht. Die Schaltung, die diese Wahl trifft, ist der
**Multiplexer** (Mux, Datenselektor): mehrere Eingänge, ein Ausgang, und ein Auswahleingang, der sagt,
welcher Eingang durchkommt. Heute bauen Sie einen, erst für ein Bit, dann für vier - und auf diesem Board
passen die vier Bits nur, wenn jedes anders gebaut wird. Eine gute Wiederholung von De Morgan.

Antworten in `notes/D9.md`, Lösungen in `digital/answers.md`, Abschnitt D9. Nach D4 (Zähler) und D2/D3
(Gatter, De Morgan, NAND-NAND).

## 1. Die Idee

```
A ──┐
    ├── Y      S = 0: Y = A
B ──┘          S = 1: Y = B
    S
```

Eine Weiche für Bits. In Worten: "Y ist A, wenn S 0 ist, **oder** Y ist B, wenn S 1 ist":

```
Y = (A UND NICHT S)  ODER  (B UND S)
```

## 2. Ein Bit aus drei NANDs

Aus UND-ODER wird NAND-NAND (D2, D3), und das Board liefert NICHT S umsonst an der Buchse `S 7 NOT`:

```
Y = NAND( NAND(A, NICHT S), NAND(B, S) )
```

| Von | Nach | Was |
|---|---|---|
| +5 V, GND | IC 4 Buchsen 16 und 7 | Versorgung |
| S 0, S 7 NOT | IC 4 Buchsen 1, 2 | NAND(A, NICHT S) |
| S 1, S 7 | IC 4 Buchsen 4, 5 | NAND(B, S) |
| IC 4 Buchsen 3, 6 | IC 4 Buchsen 11, 12 | das letzte NAND ... |
| IC 4 Buchse 10 | **D 0** | ... = **Y** |
| S 7 | D 7 | welcher Eingang gewählt ist |

**A = S0, B = S1, Auswahl = S7.** Mit S7 unten folgt D0 dem S0 und ignoriert S1. Legen Sie S7 um: Jetzt
folgt es S1.

## 3. Vier Bits - jedes Bit anders

Jetzt ein 4-Bit-Mux: **A = S0-S3** (Schalter), **B = der Zähler QA-QD** (D4), Auswahl = S7. Die Anzeige
zeigt, was durchgekommen ist. Zählen Sie die Gatter: drei NANDs pro Bit macht 12 NANDs - das Board hat
vier. Aber es hat auch vier NORs, vier UNDs und sechs NICHTs. Also:

| Bit | A | B | Gebaut als | Gatter |
|---|---|---|---|---|
| 0 | S 0 | QA | NAND-NAND (Abschnitt 2) | 3 NAND |
| 1 | S 1 | QB | NOR-NOR: Y = NOR( NOR(A, S), NOR(B, NICHT S) ) | 3 NOR |
| 2 | S 2 | QC | UND, UND, dann ODER = NAND der invertierten Eingänge | 2 UND, 2 NICHT, 1 NAND |
| 3 | S 3 | QD | UND, UND, dann ODER = NICHT NOR | 2 UND, 1 NOR, 1 NICHT |

Vier Bits, vier Schaltungen, dieselbe Funktion - und jedes NAND, NOR und UND des Boards ist belegt.

| Von | Nach | Was |
|---|---|---|
| CLK Ausgang → Zähler CK A, Zähler QA → CK B, GND → RO 1 und RO 2 | | der Zähler (D4) |
| +5 V, GND | IC 0, IC 1, IC 2, IC 4: Buchsen 16 und 7 | Versorgung |
| **Bit 0:** S 0, S 7 NOT → IC 4 Buchsen 1, 2; QA, S 7 → IC 4 Buchsen 4, 5; IC 4 Buchsen 3, 6 → IC 4 Buchsen 11, 12 | | Y0 an IC 4 Buchse 10 |
| **Bit 1:** S 1, S 7 → IC 0 Buchsen 2, 3; QB, S 7 NOT → IC 0 Buchsen 5, 6; IC 0 Buchsen 1, 4 → IC 0 Buchsen 11, 10 | | Y1 an IC 0 Buchse 12 |
| **Bit 2:** S 2, S 7 NOT → IC 2 Buchsen 1, 2; QC, S 7 → IC 2 Buchsen 4, 5; IC 2 Buchse 3 → IC 1 Buchse 1; IC 2 Buchse 6 → IC 1 Buchse 3; IC 1 Buchsen 2, 4 → IC 4 Buchsen 14, 15 | | Y2 an IC 4 Buchse 13 |
| **Bit 3:** S 3, S 7 NOT → IC 2 Buchsen 11, 12; QD, S 7 → IC 2 Buchsen 14, 15; IC 2 Buchsen 10, 13 → IC 0 Buchsen 14, 13; IC 0 Buchse 15 → IC 1 Buchse 5 | | Y3 an IC 1 Buchse 6 |
| Y0, Y1, Y2, Y3 | B/7S 1, 2, 4, 8 und D 0 - D 3; GND → B/7S E | der Ausgang |
| S 7 | D 7 | die Auswahl |

Stellen Sie an S0-S3 eine Zahl ein und takten Sie den Zähler auf eine andere. S7 unten: Die Anzeige zeigt
Ihre Schalter. S7 oben: den Zähler. Zwei Quellen, eine Anzeige.

## 4. Viele Quellen, ein Bus

In einem Rechner wollen jedes Register, der Speicher und jede E/A-Karte Daten auf **dieselben** acht
Datenleitungen legen. Ein Mux vor jedem Empfänger wäre riesig. Echte Busse nutzen einen anderen Trick:
Jede Quelle hat Ausgänge, die sich ganz **abschalten** lassen (Tri-State, zum Beispiel 74LS244/245), und
ein Decoder (D4, D8) sorgt dafür, dass immer nur einer eingeschaltet ist. Zwei Ausgänge, die gleichzeitig
eine Leitung treiben, sind genau der Konflikt, den der DigiTrainer gar nicht erst verdrahten lässt (D1) -
an einem echten Bus kostet er einen Chip.

## Übungen

1. **Die Tabelle.** Schreiben Sie die Wahrheitstabelle des 1-Bit-Mux (A, B, S → Y, acht Zeilen) und
   prüfen Sie sie am Board.
2. **NOR-NOR.** Beweisen Sie die Formel von Bit 1: Was ist NOR(A, S) bei S = 0, und bei S = 1? Was macht
   das letzte NOR daraus?
3. **Was bleibt übrig?** Welche Gatter des Boards sind nach Abschnitt 3 noch frei? Könnten Sie ein
   fünftes Bit dazubauen?
4. **Abtasten.** Lassen Sie statt S7 das **QD** des Zählers auswählen (mit einem NICHT, damit die
   Schalter zuerst kommen). STOP oben, 10 Hz: Was sehen Sie? Wo wird dieser Trick in echten Geräten
   benutzt?
5. **Der Mux als beliebiges Gatter.** Legen Sie die Eingänge des 1-Bit-Mux fest und sehen Sie, was er
   wird: A = 0, B = X? A = X, B = 1? A = X, B = NICHT X? (S ist der zweite Eingang.) Warum heißt der Mux
   ein universeller Baustein, und was hat er mit einem FPGA zu tun?
6. **Die andere Richtung.** Ein **Demultiplexer** schickt einen Eingang D an Ausgang Y0 (S = 0) oder Y1
   (S = 1). Schreiben Sie die beiden Formeln und bauen Sie ihn mit zwei UNDs. Welche Schaltung aus D4 ist
   ein Demultiplexer?
7. **In der CPU.** Beim Z80 unterscheiden sich `ADD A,B` (`80h`) und `ADD A,C` (`81h`) nur in `rrr`. Wo im
   Z80 arbeitet ein Multiplexer, und wie viele Eingänge hat er?

## Fragen

- Warum braucht eine CPU einen Multiplexer vor ihrer ALU?
- Warum konnten Sie dieselbe Funktion auf vier verschiedene Arten bauen?
- Warum baut man einen Bus nicht aus Multiplexern?
- Was passiert an einem Bus, wenn der Decoder zwei Quellen gleichzeitig einschaltet?

Beispielschaltungen (Projekt → Datei importieren): `digital/projects/d9-mux1.json` (Abschnitt 2),
`d9-mux4.json` (Abschnitt 3), `d9-scan.json` (Übung 4).
