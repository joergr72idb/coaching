# D4: Die Zeit kommt dazu - der Takt und ein Zähler

Alles, was Sie bisher gebaut haben, antwortet sofort: Schalter ändern, der Ausgang folgt. Das ist
**kombinatorische** Logik. Jetzt bekommen die Schaltungen ein Gedächtnis und einen Herzschlag: einen
**Takt**, der tickt, und einen **Zähler**, der sich merkt, wie oft er getickt hat. Damit zählt der
DigiTrainer auf der 7-Segment-Anzeige - natürlich in Hex - und Sie bringen ihm bei, bei 9 aufzuhören.

Antworten in `notes/D4.md`, Lösungen in `digital/answers.md`, Abschnitt D4. Nach D3; H1 (ein Zähler auf
8 LEDs) ist ein schöner Vergleich.

## 1. Der Taktgenerator

Unten links, neben den Schaltern, sitzt der Taktgenerator mit drei Bedienelementen und einer eigenen
LED:

| Bedienelement | Unten | Oben |
|---|---|---|
| **CLK STOP** | angehalten: der Taster **CLK man** macht den Takt von Hand | läuft |
| **CLK 1Hz/10Hz** | 1 Hz | 10 Hz |
| Taster **CLK man** | (mit STOP unten) gedrückt = 1, losgelassen = 0 | |

Er hat zwei Ausgangsbuchsen (mit der Maus darüberfahren): **CLK Ausgang** und **CLK Ausgang negiert**.
Verdrahten Sie sie mit D 0 und D 1. STOP unten: Taster drücken und halten, loslassen. Dann STOP nach
oben, und beide Frequenzen ausprobieren.

## 2. Flanken

Ein Taktsignal hat zwei wichtige Momente: die **steigende Flanke** (0 → 1) und die **fallende Flanke**
(1 → 0). Chips, die zählen oder speichern, reagieren auf **eine** davon, nicht auf den Pegel.

Der Zählerchip auf dem Board ist ein **74LS293**. Seine erste Stufe ist ein einzelnes Flipflop:
Eingang **CK A**, Ausgang **QA**. Verdrahten Sie: CLK Ausgang → Zähler CK A, Zähler QA → D 0, und CLK
Ausgang auch → D 1 (damit Sie beides sehen). STOP unten.

Drücken Sie den Taster langsam: drücken ... warten ... loslassen ... warten. **Wann** ändert sich D0:
beim Drücken oder beim Loslassen? Füllen Sie die Tabelle in Ihren Notizen für vier Tastendrücke aus.

## 3. Der 74LS293

Im Chip stecken zwei Zähler:

- **Stufe A**: 1 Bit - CK A hinein, QA heraus;
- **Stufe B**: 3 Bits - CK B hinein, QB, QC, QD heraus;
- beide zählen an der **fallenden Flanke** ihres Takteingangs;
- **R0(1)** und **R0(2)** (auf dem Board: *Zähler RO 1*, *RO 2*): Sind **beide** 1, springt der ganze
  Zähler sofort auf 0 - ohne auf einen Takt zu warten. Das ist ein **asynchroner Reset**.

Verbinden Sie **QA → CK B**, und die beiden Stufen werden ein 4-Bit-Zähler: Jedes Mal, wenn QA von 1
auf 0 fällt (bei jeder zweiten Zählung), zählt Stufe B eins hoch. Bit 0 treibt Bit 1 - wie der Übertrag
in D3.

**Auf einer echten Platine:** Ein offener R0-Eingang eines LS-Chips liest sich als 1 (D1). Beide offen
heißt "Reset, für immer" - der Zähler bleibt auf 0. Deshalb kommen R0(1) und R0(2) an GND, wenn Sie sie
nicht brauchen.

## 4. Zählen auf der Anzeige

| Von | Nach | Was |
|---|---|---|
| CLK Ausgang | Zähler CK A | der Takt |
| Zähler QA | Zähler CK B | Stufe A treibt Stufe B |
| GND | Zähler RO 1 und RO 2 | kein Reset |
| Zähler QA, QB, QC, QD | D 0, D 1, D 2, D 3 | die vier Bits |
| Zähler QA, QB, QC, QD | B/7S 1, 2, 4, 8 | die Anzeige |
| GND | B/7S E | die Anzeige folgt |

Der Zähler braucht keine Versorgungskabel: Wie die Anzeige und der Takt ist er fest ins Board eingebaut.

STOP unten: Zählen Sie die Tastendrücke. Dann STOP oben bei 1 Hz, dann 10 Hz. Beobachten Sie die vier
LEDs und die Anzeige zusammen.

## 5. Einfrieren

Legen Sie E der Anzeige von GND auf **S 0** um (zum Umstecken Trainer aus). Lassen Sie mit 1 Hz zählen
und legen Sie S0 nach oben: Die Anzeige bleibt stehen, die LEDs zählen weiter. Wieder nach unten. Das
ist die Zwischenzeit-Taste einer Stoppuhr - das Latch aus D3, jetzt an einem laufenden Zähler.

## 6. Bis 9 zählen

Menschen zählen in Zehnern. Lassen Sie den Zähler 0 ... 9, 0 ... 9 laufen: In dem Moment, in dem er
**10** = `1010` erreicht, wird er zurückgesetzt. 10 ist die erste Zahl, bei der QB **und** QD beide 1
sind - also:

- die GND-Kabel von RO 1 und RO 2 entfernen;
- **Zähler QB → RO 1**, **Zähler QD → RO 2**.

Zählen Sie von Hand, langsam, von 8 bis 0. Beobachten Sie die Anzeige nach der 9 genau.

Was Sie im Simulator (v0.70) sehen: Nach der 9 bleibt ein **A** auf der Anzeige, bis sich der Takt das
nächste Mal ändert, dann 0. Auf einer echten Platine folgt der Reset innerhalb einiger Nanosekunden: Die
10 gibt es, aber viel zu kurz für jedes Auge - nicht aber für einen schnellen Chip, der QA-QD liest.
Dieser kurze Impuls heißt **Glitch**, und er ist der Grund, warum Entwickler mit asynchronen Resets
vorsichtig sind.

## Übungen

1. **Welche Flanke?** Aus Abschnitt 2: An welcher Flanke ändert sich QA? Wie viele Tastendrücke bringen
   den 4-Bit-Zähler von 0 auf F, und was kommt nach F?
2. **Teilen.** Wie lang ist bei 1 Hz eine volle Periode von QA, QB, QC und QD? Finden Sie die Regel und
   vergleichen Sie mit H1 (Übung 1), falls Sie es gemacht haben. Warum heißt ein Zähler auch
   **Frequenzteiler**?
3. **Ein Würfel.** Ändern Sie Abschnitt 6 so, dass der Zähler 0 ... 5 läuft. Welche Ausgänge kommen an
   RO 1 und RO 2? Ein echter Würfel zeigt 1 ... 6: Was bräuchten Sie dafür?
4. **Ein Zifferblatt.** Zählen Sie 0 ... 11. Welche Ausgänge an RO 1 und RO 2, und was zeigt die Anzeige
   für 10 und 11?
5. **Die Schaltung eines anderen.** Öffnen Sie **Projekt → Beispielprojekte → Lauflicht D0-D7**, laden
   Sie es, legen Sie **S0 nach oben** (es steuert über S 0 NOT das E der Anzeige), schalten Sie ein,
   STOP nach unten, und takten Sie von Hand. Beschreiben Sie, was die LEDs tun. Öffnen Sie den
   Schaltplan: Welche Ausgänge des Zählers werden benutzt, und was tun die Gatter damit?
6. **Simulator oder Labortisch?** Entfernen Sie beide Kabel von RO 1 und RO 2 Ihrer Schaltung aus
   Abschnitt 4. Was tut der Simulator? Was würde ein echter 74LS293 tun, und warum? (Notieren Sie es
   auch für den Autor des Simulators.)

## Fragen

- Was ist der Unterschied zwischen kombinatorischer Logik (D2, D3) und einem Zähler?
- Warum reagiert ein Zähler auf eine Flanke und nicht auf den Pegel des Takts?
- Der Zähler braucht keine Versorgungskabel, die Gatterchips schon. Warum der Unterschied - auf diesem
  Board?
- Wo in einem Computer gibt es einen Takt, und wo einen Zähler? (B5.)

Beispielschaltungen (Projekt → Datei importieren): `digital/projects/d4-counter.json`,
`d4-decade.json` - bauen Sie zuerst Ihre eigenen.
