# D2: Vier Gatter auf einmal - und ein Board ohne ODER

In B2 wurden Wahrheitstabellen auf Papier ausgefüllt, und es hieß, NAND allein könne alles bauen. Hier
prüfen Sie beides auf dem DigiTrainer: Vier Chips nebeneinander liefern vier Wahrheitstabellen auf
einmal. Dann stellen Sie fest, dass dem Board ein Gatter fehlt - und bauen es selbst, auf drei
verschiedene Arten.

Antworten in `notes/D2.md`, Lösungen in `digital/answers.md`, Abschnitt D2. Nach D1; B2 (Abschnitt 3,
De Morgan) und B8 (Pins zählen) helfen.

## 1. Vier Chips, zwei Belegungen

In den Sockeln 0, 2, 3 und 4 steckt je ein Chip mit **vier Gattern mit zwei Eingängen**. Wie in D1
haben die Chips 14 Pins in einem Sockel mit 16 Buchsen: Buchse = Pin für die Pins 1-7, Buchse = Pin + 2
für die Pins 8-14. VCC liegt auf Buchse 16, GND auf Buchse 7 - bei allen.

| Gatter | Sockel 2 UND (74LS08), 3 XOR (74LS86), 4 NAND (74LS00) | Sockel 0 NOR (74LS02) |
|---|---|---|
| 1 | Eingänge Buchsen 1, 2 → Ausgang **3** | Ausgang **1** ← Eingänge Buchsen 2, 3 |
| 2 | Eingänge 4, 5 → Ausgang **6** | Ausgang **4** ← Eingänge 5, 6 |
| 3 | Eingänge 11, 12 → Ausgang **10** | Ausgang **12** ← Eingänge 11, 10 |
| 4 | Eingänge 14, 15 → Ausgang **13** | Ausgang **15** ← Eingänge 14, 13 |

Schauen Sie zweimal auf die rechte Spalte: Beim **74LS02 kommen die Ausgänge zuerst**. Drei Chips
derselben Familie stimmen überein, der vierte nicht - deshalb liest man das Datenblatt (B8), auch wenn
man den Chip zu "kennen" glaubt. Prüfen Sie es mit der Maus: Der Simulator benennt jede Buchse.

## 2. Ein Aufbau, vier Wahrheitstabellen

**S0 ist A, S1 ist B.** Trainer aus, dann:

1. **Versorgung** für die Sockel 0, 2, 3 und 4: +5 V → Buchse 16, GND → Buchse 7 an jedem. Acht Kabel.
   (Jede +5-V- und jede GND-Buchse geht; sie sind alle verbunden.)
2. **Die Eingänge.** Eine Buchse kann mehrere Kabel aufnehmen. Verdrahten Sie S 0 → IC 2 Buchse 1, dann
   IC 2 Buchse 1 → IC 3 Buchse 1 → IC 4 Buchse 1 → IC 0 Buchse 2. Ebenso für S 1: IC 2 Buchse 2 → IC 3
   Buchse 2 → IC 4 Buchse 2 → IC 0 Buchse 3.
3. **Die Ausgänge:** IC 2 Buchse 3 → D 0 (UND), IC 3 Buchse 3 → D 1 (XOR), IC 4 Buchse 3 → D 2 (NAND),
   IC 0 Buchse 1 → D 3 (NOR).

Einschalten, Debug ankreuzen, die vier Kombinationen von S0 und S1 durchgehen und die Tabelle in Ihren
Notizen ausfüllen. **Sagen Sie jede Zeile zuerst vorher** - B2 kennt die Antworten, aber Ihre Finger
sollen sie finden.

Speichern Sie die Schaltung: Sie ist die Grundlage für Übung 2.

## 3. Der Schaltplan

Klicken Sie auf **Schaltplan**. Der Simulator zeichnet Ihre Verdrahtung als Schaltplan: Eingänge links,
Gatter in der Mitte, LEDs rechts. Nehmen Sie das Häkchen bei **IEC 60617** weg, und die Kästen werden
zu den amerikanischen Formen aus B2. Wieder ankreuzen: `&` = UND, `=1` = XOR, `≥1` = ODER, und ein
kleiner Kreis am Ausgang bedeutet NICHT.

+5 V und GND fehlen in der Zeichnung - wie in den meisten echten Schaltplänen: Jeder Chip bekommt
Versorgung, also zeichnet sie niemand. Und doch haben Sie in Abschnitt 6 von D1 gesehen, was passiert,
wenn sie fehlt.

## 4. Das fehlende Gatter

Schauen Sie noch einmal auf die sechs Sockel: NOR, NICHT, UND, XOR, NAND, CMOS-NICHT. **Es gibt kein
ODER.** Sie brauchen eins - bauen Sie es. Drei Wege, alle gleichzeitig auf dem Board (Sie brauchen die
Sockel 0, 1 und 4, versorgt):

**a) NOR, dann NICHT.** ODER ist NICHT NOR. S 0 und S 1 → ein NOR-Gatter von IC 0, sein Ausgang → ein
Inverter von IC 1, dessen Ausgang → D 0.

**b) De Morgan.** `A ∨ B = ¬(¬A ∧ ¬B)`: Ein NAND mit **invertierten** Eingängen ist ein ODER. Das Board
liefert invertierte Schalter gratis: S 0 NOT und S 1 NOT → ein NAND von IC 4 → D 1.

**c) Nur NAND.** Diesmal keine `S NOT`-Buchsen. Ein NAND mit zusammengelegten Eingängen ist ein NICHT
(B2, Übung 3a). Also: ein NAND macht ¬A, eins macht ¬B, ein drittes verknüpft sie → D 2. Das sind drei
der vier NANDs in IC 4.

Prüfen Sie alle drei gegen die ODER-Spalte der Tabelle in B2. Dann öffnen Sie den Schaltplan: drei
Schaltungen, die verschieden aussehen und dasselbe tun.

## Übungen

1. **Vier Tabellen.** Schreiben Sie die vier Wahrheitstabellen aus Abschnitt 2 auf. Welche Gatter
   geben nur in einer Zeile eine 1? Welches in drei? Welche zwei Gatter sind in jeder Zeile genau
   entgegengesetzt?
2. **Der Schalter mit Kniff.** Lassen Sie in Ihrer Schaltung aus Abschnitt 2 S1 stehen und legen Sie
   nur S0 um. Beobachten Sie D1 (XOR): Was tut D1 bei S1 = 0? Und bei S1 = 1? Beschreiben Sie XOR in
   einem Satz als "ein Schalter, der ...". Wo könnte das nützlich sein?
3. **Welches ODER würden Sie bauen?** Zählen Sie für a), b) und c) aus Abschnitt 4: wie viele Gatter,
   wie viele verschiedene Chips? Auf einer echten Platine haben Sie einen 74LS00 mit drei freien
   Gattern und keinen anderen freien Chip - welcher Weg ist es, und warum achten echte Entwickler auf
   "freie Gatter"?
4. **XOR aus vier NANDs.** IC 4 hat genau vier NANDs - genug für ein XOR:
   - NAND 1: A und B → nennen wir es N
   - NAND 2: A und N
   - NAND 3: B und N
   - NAND 4: die Ausgänge von NAND 2 und NAND 3 → D 0

   Verdrahten Sie es (die Buchsen stehen in der Tabelle von Abschnitt 1), legen Sie das echte XOR von
   IC 3 auf D 1 und vergleichen Sie in allen vier Zeilen. Dann prüfen Sie den Schaltplan. Warum wird N
   zweimal gebraucht?
5. **Das faule NICHT.** Bauen Sie ein NICHT aus einem NAND, indem Sie nur **einen** Eingang mit S0
   verbinden und den anderen offen lassen. Funktioniert es im Simulator? Warum? Würden Sie das auf einer
   echten Platine machen? (D1, Abschnitt 6.)

## Fragen

- Warum legen der 74LS08 und der 74LS02 ihre Gatter auf verschiedene Pins, und was bedeutet das für
  Sie, wenn Sie einen Chip gegen einen anderen tauschen?
- Was lässt der Schaltplan weg, und warum kann man das weglassen - auf dem Papier?
- Warum heißt NAND ein "universelles" Gatter? Nennen Sie ein zweites.
- In Abschnitt 4 b) kamen die invertierten Eingänge von den Schaltern. Woher kämen sie in einer echten
  Schaltung?

Beispielschaltungen zu dieser Lektion (Import über Projekt → Datei importieren): `digital/projects/` -
aber bauen Sie zuerst Ihre eigenen.
