# D7: Eine Ampel - Ihr erster Zustandsautomat

Eine Ampel rechnet nichts. Sie muss nur wissen, **wo sie gerade ist** in ihrem Ablauf, und die richtigen
Lampen einschalten. Das ist ein **Zustandsautomat**: Ein Zähler merkt sich den Zustand, ein paar Gatter
machen aus dem Zustand die Ausgänge. Waschmaschinen, Aufzüge, die Bus-Abläufe einer CPU - alle sind so
gebaut. Heute wird der DigiTrainer eine deutsche Ampel: Rot, Rot-Gelb, Grün, Gelb.

Antworten in `notes/D7.md`, Lösungen in `digital/answers.md`, Abschnitt D7. Nach D4 (der Zähler); die
Gatter und De Morgan aus D2 werden ständig gebraucht.

## 1. Der Ablauf

Acht Schritte, einer pro Takt, dann beginnt es von vorn:

| Zustand | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Lampen | rot | rot | rot | rot + gelb | grün | grün | grün | gelb |

Bei 1 Hz sind das 4 s Rot (die letzte davon mit Gelb), 3 s Grün, 1 s Gelb. Der Zustand ist der Zähler aus
D4: **QA, QB, QC** = Bits 0, 1, 2 - also 0 ... 7.

## 2. Von der Tabelle zu den Formeln

Schreiben Sie die Zustände binär und markieren Sie die Lampen:

| Zustand | QC QB QA | Rot | Gelb | Grün |
|---|---|---|---|---|
| 0 | 0 0 0 | 1 | 0 | 0 |
| 1 | 0 0 1 | 1 | 0 | 0 |
| 2 | 0 1 0 | 1 | 0 | 0 |
| 3 | 0 1 1 | 1 | 1 | 0 |
| 4 | 1 0 0 | 0 | 0 | 1 |
| 5 | 1 0 1 | 0 | 0 | 1 |
| 6 | 1 1 0 | 0 | 0 | 1 |
| 7 | 1 1 1 | 0 | 1 | 0 |

Suchen Sie jetzt, was die Zeilen mit einer 1 gemeinsam haben:

- **Rot** leuchtet in den Zuständen 0-3: genau dort, wo **QC = 0** ist. Rot = **NICHT QC**.
- **Gelb** leuchtet in 3 und 7: Beide haben **QA = 1 und QB = 1**, QC ist egal. Gelb = **QA UND QB**.
- **Grün** leuchtet in 4, 5, 6: QC = 1, **aber nicht** in 7, wo QA und QB beide 1 sind.
  Grün = **QC UND NICHT (QA UND QB)** = QC UND NAND(QA, QB).

Drei Lampen, vier Gatter. Weil die Ausgänge nur vom Zustand abhängen, heißt diese Art Automat
**Moore-Automat**.

## 3. Die Verdrahtung

| Von | Nach | Was |
|---|---|---|
| CLK Ausgang → Zähler CK A, Zähler QA → CK B, GND → RO 1 und RO 2 | | der Zähler (D4) |
| Zähler QA, QB, QC → B/7S 1, 2, 4; GND → B/7S 8 und E | | der Zustand auf der Anzeige |
| +5 V, GND | IC 1, IC 2, IC 4: Buchsen 16 und 7 | Versorgung für NICHT, UND, NAND |
| Zähler QC | IC 1 Buchse 1 | NICHT QC ... |
| IC 1 Buchse 2 | **D 7** | ... = **rot** |
| Zähler QA, QB | IC 2 Buchsen 1, 2 | QA UND QB ... |
| IC 2 Buchse 3 | **D 6** | ... = **gelb** |
| Zähler QA, QB | IC 4 Buchsen 1, 2 | NAND(QA, QB) |
| IC 4 Buchse 3, Zähler QC | IC 2 Buchsen 4, 5 | UND mit QC ... |
| IC 2 Buchse 6 | **D 5** | ... = **grün** |

D7, D6, D5 sind Rot, Gelb, Grün - die Farben müssen Sie sich denken; auf dem Board sind alle LEDs rot.

STOP unten: Gehen Sie alle acht Zustände von Hand durch und vergleichen Sie mit der Tabelle. Dann STOP
oben bei 1 Hz - und sehen Sie zu, wie sie läuft wie eine echte Ampel.

## Übungen

1. **Jede Zeile prüfen.** Rechnen Sie für jeden Zustand 0-7 NICHT QC, QA UND QB und QC UND NAND(QA, QB)
   auf Papier aus und vergleichen Sie mit der Tabelle aus Abschnitt 2 und mit dem Board.
2. **Warum NAND?** Grün ließe sich auch aus einem NICHT und einem UND für "NICHT (QA UND QB)" bauen. Warum
   schafft das NAND es mit einem Gatter weniger? Und warum braucht Rot überhaupt kein UND?
3. **Fußgänger.** Fügen Sie eine Fußgängerampel hinzu: **Fußgänger-Grün auf D 0** nur in den Zuständen
   0-2, **Fußgänger-Rot auf D 1** die übrige Zeit. Finden Sie die Formel aus der Tabelle und verdrahten
   Sie sie mit den freien Gattern. Warum müssen Fußgänger schon in Zustand 3 Rot sehen?
4. **Längere Phasen.** Nehmen Sie **QD** dazu: 16 Zustände, 7 s Rot, 1 s Rot-Gelb, 7 s Grün, 1 s Gelb.
   Schreiben Sie die neuen Formeln für Rot, Gelb und Grün. Lassen sie sich mit den Gattern auf dem Board
   bauen?
5. **Nachtbetrieb.** Mit **S0 = 1** geht die Ampel in den Nachtbetrieb: Rot und Grün aus, Gelb blinkt
   (2 s an, 2 s aus). Mit S0 = 0 läuft alles wie vorher. Tipp: "UND NICHT S0" schaltet eine Lampe ab; für
   Gelb brauchen Sie ein ODER - denken Sie an NAND-NAND aus D2. Passt es in die Gatter von IC 2 und IC 4?
6. **Hardware oder Software?** An einem Mikrorechner wäre dieselbe Ampel ein kleines Programm: eine Tabelle mit acht
   Bytes, ein Schreiben auf einen Ausgabeport, eine Wartezeit, das nächste Byte. Was müssten Sie in jeder Version ändern, damit
   Grün länger dauert? Was ist einfacher, was schneller, was braucht keine CPU?

## Fragen

- Was ist der "Zustand" einer Ampel, und wo ist er hier gespeichert?
- Warum genügen ein Zähler und Gatter für einen Ablauf, der sich wiederholt?
- Wo in einem Rechner gibt es einen Zustandsautomaten? (Denken Sie an D6: Was passiert zwischen zwei
  Befehlen?)
- Was bräuchten Sie für eine Ampel, die auf einen Fußgänger-Taster wartet?

Beispielschaltungen (Projekt → Datei importieren): `digital/projects/d7-traffic.json` (Abschnitt 3),
`d7-pedestrian.json`, `d7-long.json`, `d7-night.json` (Übungen 3-5) - versuchen Sie zuerst Ihre eigenen.
