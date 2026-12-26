# D1: Erste Kabel - Schalter, LEDs, Versorgung und das erste Gatter

In B2 standen Gatter auf Papier. Hier bekommen sie echte Kabel, aber im Browser: Der **DigiTrainer**
ist ein Simulator des TEL Digi-Trainer 2, eines alten Schul-Trainers für Digitaltechnik, aufgebaut aus
Fotos des echten Geräts. Sie stecken Patchkabel zwischen Buchsen, schalten ein, betätigen Schalter und
beobachten LEDs - und der Simulator sagt Ihnen, wann Sie am echten Tisch etwas verbrannt hätten.

Antworten in `notes/D1.md`, Lösungen in `digital/answers.md`, Abschnitt D1. Nach B2; B7 hilft bei
Abschnitt 6.

## 1. Den DigiTrainer öffnen

**<https://manibecker.github.io/DigiTrainer/>** - ein Browser genügt, auf dem PC oder dem Tablet.
Diese Lektion wurde mit Version **v0.70** geschrieben. Der Simulator wächst noch: Wenn etwas anders
aussieht, notieren Sie es.

Fahren Sie mit der Maus über eine Buchse, dann erscheint ihr Name.

**Goldene Regel: nur im ausgeschalteten Zustand verdrahten.** Solange der Trainer an ist, lässt der
Simulator kein Kabel zu (die Statuszeile zeigt "Power ON - Wiring disabled") - genau wie am echten
Tisch, wo man eine Schaltung nie unter Spannung umbaut.

| Was | Wie |
|---|---|
| Kabel stecken | von einer Buchse zur anderen ziehen |
| Kabel entfernen | anklicken zum Markieren, dann **Entf** - oder Rechtsklick |
| rückgängig | **Strg+Z** oder die Schaltfläche **↶** |
| zoomen | Mausrad, oder **+** / **−** |
| Pegel sehen | **Debug** ankreuzen (rot = 1, hellblau = 0, grau = unbestimmt) |
| Schaltung speichern | **Projekt** - im Browser oder als JSON-Datei |

## 2. Ein Rundgang über das Board

Finden Sie jedes dieser Teile auf dem Board, bevor Sie weiterlesen:

- **Hauptschalter** (oben links) mit seiner roten Betriebsanzeige.
- **+5-V- und GND-Buchsen**: je zwölf, über das Board verteilt. Alle +5-V-Buchsen sind intern
  verbunden, alle GND-Buchsen ebenso.
- **Schalter S0-S7** (unten): Jeder hat **zwei** Buchsen - `S n` liefert den Pegel des Schalters,
  `S n NOT` das Gegenteil.
- **LEDs D0-D7** (unten rechts): Jede leuchtet, wenn ihre Buchse `D n` eine 1 bekommt.
- **L0-L4**: fünf passive Schienen mit je vier Buchsen - nur untereinander verbunden, sonst nichts.
  Praktisch als Verteiler.
- **IC-Sockel 0-5** mit echten Chips: 74LS02 (NOR), 74LS04 (NOT), 74LS08 (AND), 74LS86 (XOR),
  74LS00 (NAND) und ein CD4069 (CMOS-NOT).
- Für spätere Lektionen: der Taktgenerator, ein 4-Bit-Zähler, die 7-Segment-Anzeige, eine ALU und ein
  A/D-Wandler.

## 3. Ein Schalter, eine LED

Trainer AUS. Ein Kabel: **S 0 → D 0**. Einschalten, S0 umlegen. Dann ein zweites Kabel dazu (vorher
ausschalten!): **S 0 NOT → D 1**.

Kreuzen Sie jetzt **Debug** an. Die Kabel nehmen die Farbe ihres Pegels an, und unter den Schaltern und
LEDs erscheint die 0/1. Legen Sie S0 um und beobachten Sie die Farben.

## 4. Ein ganzes Byte

Verdrahten Sie alle acht: S0 → D0, S1 → D1, ... S7 → D7. Jetzt zeigt das Board ein Byte. Schauen Sie
genau hin, **wo Bit 0 ist** - links oder rechts? (Vergleichen Sie mit H1, falls Sie es gemacht haben.)

Speichern Sie: **Projekt** → Namen geben → im Browser speichern; dann zusätzlich als JSON-Datei
**exportieren**. Öffnen Sie die Datei in einem Texteditor: Was speichert der Simulator?

## 5. Das erste Gatter: ein NOT

Jetzt ein echter Chip: Der **74LS04** in **Sockel 1** hat sechs Inverter. Ein Chip braucht Versorgung,
wie jeder Chip auf jeder Platine: +5 V an seinem VCC-Pin, GND an seinem GND-Pin. Ohne sie tut er
nichts.

Zuerst eine Falle: Der 74LS04 hat **14 Pins**, Sockel 1 aber **16 Buchsen**. Pins 1-7 liegen auf den
Buchsen 1-7; Pins 8-14 liegen auf den Buchsen **10-16**. Zwei Buchsen (8 und 9) sind nicht verbunden.
Das VCC des Chips (Pin 14) liegt also auf **Buchse 16**. Fahren Sie mit der Maus über eine Buchse: Der
Simulator zeigt, was dahinter liegt.

Entfernen Sie die Kabel aus Abschnitt 4 und verdrahten Sie:

| Von | Nach | Was |
|---|---|---|
| +5 V | IC 1 Buchse 16 | VCC |
| GND | IC 1 Buchse 7 | GND |
| S 0 | IC 1 Buchse 1 | Eingang 1A |
| IC 1 Buchse 2 | D 0 | Ausgang 1Y |

Einschalten, S0 umlegen, die Wahrheitstabelle in Ihren Notizen ausfüllen. (Experiment 1 im Handbuch des
DigiTrainers macht dasselbe - diese Lektion geht dann weiter.)

## 6. Wenn nichts leuchtet

Echte Schaltungen versagen auf wenige typische Arten. Probieren Sie jede absichtlich aus, und **sagen
Sie zuerst vorher**, was passiert:

**a) Kein GND.** Ziehen Sie das GND-Kabel von Buchse 7 ab. Einschalten, S0 umlegen.

**b) Ein offener Eingang.** GND wieder anschließen. Jetzt das Kabel S 0 → Buchse 1 entfernen, sodass der
Eingang in der Luft hängt. Mit Debug: Was zeigt D0? Bei echtem TTL (der "LS"-Familie) wirkt ein offener
Eingang wie eine 1.

**c) Dasselbe mit CMOS.** In Sockel 5 steckt ein **CD4069**, der CMOS-Verwandte des 74LS04. Er hat 14
Pins in einem Sockel mit **20** Buchsen: VCC (Pin 14) liegt auf **Buchse 20**, GND auf Buchse 7, der
Eingang des ersten Inverters auf Buchse 1 und sein Ausgang auf Buchse 2. Verdrahten Sie VCC, GND und
Buchse 2 → D 1, lassen Sie Buchse 1 offen. Einschalten.

**d) Zwei Ausgänge auf einer Leitung.** Versuchen Sie, **S 0** mit **S 1** zu verbinden. Dann **+5 V**
mit **GND**.

## Übungen

1. **Ein Byte.** Stellen Sie mit der Verdrahtung aus Abschnitt 4 das Byte `35h` ein. Welche Schalter
   sind oben? Schreiben Sie auf, was Sie auf den LEDs von links nach rechts sehen - und erklären Sie,
   warum es gespiegelt aussieht.
2. **Zweimal NOT.** Schicken Sie S0 durch **zwei** Inverter des 74LS04 (Buchse 2 → Buchse 3, Ausgang auf
   Buchse 4) zu D0. Was tut die Schaltung? Warum sollte jemand sie bauen?
3. **Ohne Gatter.** Die Buchsen `S n NOT` sind auch Inverter. Zeigen Sie S0 und NOT S0 auf zwei LEDs,
   ohne einen Chip zu benutzen. Dann: Was kann der 74LS04, was `S 0 NOT` nicht kann?
4. **Was ging schief?** Schreiben Sie für jeden Fall aus Abschnitt 6 auf: Was zeigte D0 (oder D1),
   welche Farbe gab Debug, und was wäre auf einer echten Platine passiert?
5. **Die Projektdatei.** In Ihrer exportierten JSON-Datei aus Abschnitt 4: Was steht darin, was nicht?
   Ändern Sie ein Kabel **im Texteditor**, importieren Sie die Datei wieder und prüfen Sie.

## Fragen

- Warum muss der Trainer beim Verdrahten aus sein?
- Was ist der Unterschied zwischen Buchsennummer und Pin-Nummer an Sockel 1?
- Eine LED bleibt dunkel. Nennen Sie drei mögliche Gründe.
- Warum wirkt ein offener TTL-Eingang wie eine 1, und warum ist ein offener CMOS-Eingang schlimmer?
