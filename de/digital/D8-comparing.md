# D8: Gleich, größer, kleiner - Zahlen vergleichen

Jedes Programm vergleicht: Ist die Taste ein Leerzeichen? Steht der Zähler schon auf 10? Stimmt das
Passwort? In B10 haben Sie das `CMP` des 6502 gesehen, gefolgt von `BEQ` oder `BCC`. Heute bauen Sie die
Hardware, die diese Fragen beantwortet: zuerst "gleich?", dann "größer?", und schließlich einen
vollständigen Vergleicher aus der ALU von D5.

Antworten in `notes/D8.md`, Lösungen in `digital/answers.md`, Abschnitt D8. Nach D5 (ALU); B10 hilft
beim letzten Abschnitt.

## 1. Ein Bit

Zwei Bits A und B. Wann sind sie gleich, wann ist A größer?

| A | B | A = B | A > B | A < B |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 0 |
| 0 | 1 | 0 | 0 | 1 |
| 1 | 0 | 0 | 1 | 0 |
| 1 | 1 | 1 | 0 | 0 |

- **A = B** ist das Gegenteil von XOR: XOR sagt "verschieden". NICHT XOR heißt **XNOR** - das
  Gleichheitsgatter.
- **A > B** steht nur in der Zeile A = 1, B = 0: **A UND NICHT B**.
- **A < B** ist **NICHT A UND B**.

In jeder Zeile ist genau eine der drei 1. Das gilt immer, für jede Breite.

## 2. Vier Bits: gleich

Zwei 4-Bit-Zahlen sind gleich, wenn **alle vier** Bitpaare gleich sind - wenn kein XOR "verschieden"
sagt. "Keins davon ist 1" ist ein NOR. Die NORs auf dem Board haben zwei Eingänge, also nehmen Sie zwei
und verknüpfen sie mit einem UND:

```
A = B  =  NOR(X0, X1) UND NOR(X2, X3)        Xi = Ai XOR Bi
```

| Von | Nach | Was |
|---|---|---|
| +5 V, GND | IC 3, IC 0, IC 2: Buchsen 16 und 7 | Versorgung für XOR, NOR, UND |
| S 0, S 4 / S 1, S 5 | IC 3 Buchsen 1, 2 / 4, 5 | X0, X1 |
| S 2, S 6 / S 3, S 7 | IC 3 Buchsen 11, 12 / 14, 15 | X2, X3 |
| IC 3 Buchsen 3, 6, 10, 13 | D 4, D 5, D 6, D 7 | welches Bit verschieden ist |
| IC 3 Buchsen 3, 6 | IC 0 Buchsen 2, 3 | NOR(X0, X1) an IC 0 Buchse 1 |
| IC 3 Buchsen 10, 13 | IC 0 Buchsen 5, 6 | NOR(X2, X3) an IC 0 Buchse 4 |
| IC 0 Buchsen 1, 4 | IC 2 Buchsen 1, 2 | UND ... |
| IC 2 Buchse 3 | **D 0** | ... = **A = B** |
| S 0 - S 3 | B/7S 1, 2, 4, 8; GND → B/7S E | A auf der Anzeige |

**A = S0-S3, B = S4-S7.** Stellen Sie beide auf dieselbe Zahl: D0 leuchtet. Ändern Sie einen Schalter: D0
geht aus, und D4-D7 zeigen Ihnen, welches Bit verschieden ist.

## 3. Zwei Bits: größer

"Größer" ist schwerer als "gleich", denn die Bits sind keine gleichberechtigten Partner: Das **höhere**
Bit entscheidet zuerst. A1 A0 > B1 B0, wenn

- A1 = 1 und B1 = 0 (das hohe Bit entscheidet), **oder**
- A1 = B1 und A0 = 1 und B0 = 0 (hohe Bits gleich, das niedrige Bit entscheidet).

```
A > B  =  (A1 UND NICHT B1)  ODER  ( XNOR(A1, B1) UND A0 UND NICHT B0 )
```

Das Board hilft: **S 4 NOT** und **S 5 NOT** liefern NICHT B0 und NICHT B1 ohne Inverter.

| Von | Nach | Was |
|---|---|---|
| +5 V, GND | IC 2, IC 3, IC 1, IC 0: Buchsen 16 und 7 | Versorgung |
| S 1, S 5 NOT | IC 2 Buchsen 1, 2 | A1 UND NICHT B1 → IC 2 Buchse 3, auch → **D 6** |
| S 1, S 5 | IC 3 Buchsen 1, 2; IC 3 Buchse 3 → IC 1 Buchse 1 | XNOR(A1, B1) an IC 1 Buchse 2 |
| IC 1 Buchse 2, S 0 | IC 2 Buchsen 4, 5 | ... UND A0 |
| IC 2 Buchse 6, S 4 NOT | IC 2 Buchsen 11, 12 | ... UND NICHT B0 → IC 2 Buchse 10, auch → **D 7** |
| IC 2 Buchsen 3, 10 | IC 0 Buchsen 2, 3; IC 0 Buchse 1 → IC 1 Buchse 3 | ODER = NICHT NOR |
| IC 1 Buchse 4 | **D 0** | **A > B** |

**A = S1 S0, B = S5 S4.** D6 leuchtet, wenn das hohe Bit entschieden hat, D7, wenn es das niedrige war.

## 4. Die ALU vergleicht für Sie

Für vier Bits wird dieser Weg lang (probieren Sie Übung 4). Es gibt einen kürzeren: **subtrahieren**.
A − B verrät alles:

- die Differenz ist **0** → A = B;
- **kein Borgen** (Cn+4 = 1, wie in D5) → A ≥ B;
- **Borgen** (Cn+4 = 0) → A < B;
- A ≥ B und nicht A = B → A > B.

| Von | Nach | Was |
|---|---|---|
| S 0 - S 3 / S 4 - S 7 | ALU A0 - A3 / B0 - B3 | A und B |
| GND, +5 V, GND | ALU S0, S1, S2 | 010 = A minus B |
| +5 V | ALU Cn | kein Borgen hinein |
| ALU F0 - F3 | B/7S 1, 2, 4, 8; GND → B/7S E | die Differenz |
| ALU F0, F1 / F2, F3 | IC 0 Buchsen 2, 3 / 5, 6 | NOR, NOR ... |
| IC 0 Buchsen 1, 4 | IC 2 Buchsen 1, 2; IC 2 Buchse 3 → **D 0** | ... UND = **A = B** |
| ALU Cn+4 | **D 1** | **A ≥ B** |
| IC 2 Buchse 3 → IC 1 Buchse 1; IC 1 Buchse 2, ALU Cn+4 → IC 2 Buchsen 4, 5 | IC 2 Buchse 6 → **D 2** | **A > B** |
| ALU Cn+4 → IC 1 Buchse 3 | IC 1 Buchse 4 → **D 3** | **A < B** |

(IC 0, IC 1 und IC 2 wie vorher versorgen.) Probieren Sie 5 und 7: Die Anzeige zeigt E, und D3 sagt
A < B.

Genau das macht der 6502 mit `CMP`: Er subtrahiert, wirft die Differenz weg und behält die Flags -
**Z** für "gleich", **C** für "nicht kleiner" (wie Cn+4 der ALU: 1 = kein Borgen). `BEQ` und `BCC` lesen
dann Ihre D0 und D3.

## Übungen

1. **XNOR.** Das Board hat kein XNOR-Gatter. Bauen Sie es zweimal: aus XOR und NICHT, und nur aus XOR
   (Tipp: Was macht XOR mit einer festen 1 an einem Eingang?).
2. **Das Schloss.** Bauen Sie ein Zahlenschloss: D0 leuchtet nur beim Code **1011** an S0-S3. Nehmen Sie
   die Schaltung aus Abschnitt 2, aber ersetzen Sie S4-S7 durch feste Pegel (+5 V und GND). Geht es mit
   weniger Gattern?
3. **Welche Hälfte?** Warum gehen in Abschnitt 2 die XOR-Ausgänge in **NOR**-Gatter und nicht in
   UND-Gatter? Was würde `X0 UND X1 UND X2 UND X3` Ihnen sagen?
4. **Vier Bits größer, von Hand.** Schreiben Sie die Formel für A > B mit vier Bits im Stil von
   Abschnitt 3. Wie viele Gatter bräuchte sie? Würde sie aufs Board passen?
5. **Mit Vorzeichen.** Vergleichen Sie im ALU-Vergleicher 3 und −2 (= E). Was sagt D3? Ist −2 kleiner als
   3? Welcher ALU-Ausgang würde hier helfen? (D5, Überlauf.)
6. **Der Chip.** Es gibt einen fertigen 4-Bit-Vergleicher, den **74LS85**, mit den Ausgängen A>B, A=B,
   A<B und Kaskadeneingängen. Wofür sind die Kaskadeneingänge? Wie würden Sie mit zwei Chips zwei Bytes
   vergleichen?
7. **In einem Programm.** Ein 6502-Programm sucht ein Leerzeichen mit `CMP #$20`, dann `BEQ`. Welche Ihrer
   drei Schaltungen ist die Hardware für diesen Vergleich, und welches Flag liest `BEQ`?

## Fragen

- Warum ist "gleich" leichter zu bauen als "größer"?
- Wie beantwortet eine Subtraktion drei Fragen auf einmal?
- Warum braucht eine CPU nur "vergleichen" plus Sprünge, und keinen eigenen Befehl für "größer"?
- Wo in einem Rechner arbeitet ständig eine "gleich"-Schaltung? (Denken Sie an den Adressdecoder aus D4.)

Beispielschaltungen (Projekt → Datei importieren): `digital/projects/d8-equal.json` (Abschnitt 2),
`d8-greater.json` (Abschnitt 3), `d8-alu-compare.json` (Abschnitt 4).
