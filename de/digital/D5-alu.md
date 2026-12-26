# D5: Die ALU - ein Chip, acht Operationen

In D3 brauchten Sie sieben Gatter, um zwei 2-Bit-Zahlen zu addieren. Neben der Anzeige sitzt ein Chip,
der zwei **4-Bit**-Zahlen addiert - und subtrahiert und UND, ODER und XOR auf allen vier Bits
gleichzeitig ausführt, ausgewählt über drei Steuereingänge. Das ist eine **ALU**, eine *Arithmetic Logic
Unit*: der Teil jeder CPU, der tatsächlich rechnet. Und ja: Sie hat das ODER, das D2 nicht finden konnte.

Antworten in `notes/D5.md`, Lösungen in `digital/answers.md`, Abschnitt D5. Nach D4; B4
(Zweierkomplement) wird in den Abschnitten 4 und 6 gebraucht.

## 1. Der 74LS382 auf dem Board

Die ALU ist fest ins Board eingebaut, wie der Zähler: keine Versorgungskabel. Ihre Buchsen (mit der Maus
darüberfahren):

| Buchsen | Was |
|---|---|
| ALU A0-A3 | Operand A, 4 Bits (A0 = Bit 0) |
| ALU B0-B3 | Operand B, 4 Bits |
| ALU S0, S1, S2 | welche Operation (Tabelle unten) |
| ALU Cn | Übertrag **hinein** |
| ALU F0-F3 | das Ergebnis, 4 Bits |
| ALU Cn+4 | Übertrag **hinaus** |
| ALU OVR | Überlauf (Abschnitt 6) |

| S2 S1 S0 | Operation |
|---|---|
| 0 0 0 | CLEAR: F = 0000 |
| 0 0 1 | B minus A |
| 0 1 0 | A minus B |
| 0 1 1 | A plus B |
| 1 0 0 | A XOR B |
| 1 0 1 | A ODER B |
| 1 1 0 | A UND B |
| 1 1 1 | PRESET: F = 1111 |

**Alle 14 Eingänge müssen verbunden sein** - A, B, S und Cn. Im Simulator macht ein offener Eingang das
ganze Ergebnis unbestimmt (Übung 7).

## 2. Die Verdrahtung

Acht Schalter, acht Operandenbits: **A = S0-S3, B = S4-S7**. Die Operation und Cn werden mit Kabeln an
+5 V (1) oder GND (0) eingestellt - um die Operation zu wechseln, ausschalten und ein Kabel umstecken.

| Von | Nach | Was |
|---|---|---|
| S 0, S 1, S 2, S 3 | ALU A0, A1, A2, A3 | A |
| S 4, S 5, S 6, S 7 | ALU B0, B1, B2, B3 | B |
| ALU F0, F1, F2, F3 | D 0, D 1, D 2, D 3 | das Ergebnis binär |
| ALU F0, F1, F2, F3 | B/7S 1, 2, 4, 8 | das Ergebnis in Hex |
| GND | B/7S E | die Anzeige folgt |
| ALU Cn+4 | D 4 | Übertrag hinaus |
| ALU OVR | D 5 | Überlauf |
| +5 V oder GND | ALU S0, S1, S2, Cn | Operation, Übertrag hinein |

## 3. Addieren

Operation **A plus B**: S2 = 0, S1 = 1, S0 = 1. **Cn = 0.** Einschalten und **3 + 2** einstellen - der
erste Test des DigiTrainer-Autors an der ALU. Dann **9 + 8**: Was zeigt die Anzeige, und was sagt D4?

## 4. Subtrahieren

Operation **A minus B**: S2 = 0, S1 = 1, S0 = 0. **Cn = 1** - bei der Subtraktion bedeutet der
Übertragseingang "kein Borgen". Probieren Sie **7 − 5**, dann **5 − 7**.

Der Chip subtrahiert durch Addieren: A − B = A + (NICHT B) + Cn. Mit Cn = 1 ist das A + (NICHT B + 1) -
das **Zweierkomplement** von B (B4). Also ergibt 5 − 7 `1110` = E, und das ist −2 im
4-Bit-Zweierkomplement, und Cn+4 = 0 sagt "ich musste borgen".

## 5. Logik, vier Bits auf einmal

Stecken Sie die Steuerkabel auf **XOR (1 0 0)**, **ODER (1 0 1)** und **UND (1 1 0)** um. Stellen Sie
A = 12 (`1100`) und B = 10 (`1010`) ein und notieren Sie F für jede Operation - vorher vorhersagen, Bit
für Bit. Dann CLEAR und PRESET ausprobieren.

Jedes Bit von A trifft dasselbe Bit von B: vier Gatter nebeneinander, eins pro Bit. Genau das tun die
Befehle `AND`, `ORA` und `EOR` einer CPU (B3, B10) - nur mit acht.

## 6. Übertrag oder Überlauf?

Vier Bits können 0 ... 15 bedeuten (**vorzeichenlos**) oder −8 ... 7 (**vorzeichenbehaftet**,
Zweierkomplement). Die ALU weiß nicht, was Sie meinen, also meldet sie beides:

- **Cn+4** (Übertrag hinaus): Das vorzeichenlose Ergebnis passte nicht in 4 Bits.
- **OVR** (Überlauf): Das vorzeichenbehaftete Ergebnis passte nicht in −8 ... 7.

Zurück zu A plus B, Cn = 0. Stellen Sie 5 + 4 und 15 + 1 ein und schauen Sie auf D4 und D5.

## Übungen

1. **Vier Summen.** Erst rechnen, dann am Board: 3 + 2, 9 + 8, 15 + 1, 7 + 1. Schreiben Sie jeweils F,
   Cn+4 und OVR auf und begründen Sie, warum Übertrag oder Überlauf 0 oder 1 ist.
2. **Übertrag hinein.** Legen Sie bei A plus B Cn auf +5 V. Was ändert sich? Wozu braucht man einen
   Übertrag **hinein**? (Denken Sie an 8 Bits und zwei ALU-Chips.)
3. **Das Borgen.** Legen Sie bei A minus B Cn auf GND und probieren Sie 7 − 5 und 3 − 3. Was bewirkt
   Cn = 0? Der 6502 hat für `SBC` dieselbe Regel: Warum schreiben 6502-Programme `SEC` vor eine
   Subtraktion?
4. **Masken.** Rechnen Sie für A = 12, B = 10 UND, ODER und XOR binär auf Papier aus, dann prüfen Sie am
   Board. Welche Operation **löscht** Bits, welche **setzt** Bits, welche **dreht** Bits um (B3)?
5. **Zwei Subtraktionen.** Warum hat der Chip B minus A und A minus B? Stellen Sie bei B minus A A = 12,
   B = 10 ein: Was zeigen F und Cn+4?
6. **Noch einmal D3.** Ihr 2-Bit-Addierer aus D3 brauchte 7 Gatter. Was bekommen Sie mit der ALU in
   einem Chip? Wie würden Sie aus zwei 74LS382 einen **8-Bit**-Addierer bauen?
7. **Simulator oder Labortisch?** Entfernen Sie das Kabel von ALU Cn und stellen Sie 3 + 2 ein. Was zeigt
   der Simulator? Was würde ein echter 74LS382 mit offenem Cn tun (D1)? (Auch ein Punkt für den Autor.)

## Fragen

- Was kann eine ALU, was ein einzelner Gatterchip nicht kann?
- Warum können dieselben vier Ausgangsbits gleichzeitig −2 und 14 sein?
- Woher kommen in einer CPU die Steuereingänge S0-S2? (B5: der Befehl.)
- Warum liegen die Flags einer CPU (Carry, Overflow, Zero, Negative) direkt neben ihrer ALU?

Beispielschaltungen (Projekt → Datei importieren): `digital/projects/d5-alu-add.json`,
`d5-alu-sub.json` - verdrahten Sie zuerst Ihre eigenen.
