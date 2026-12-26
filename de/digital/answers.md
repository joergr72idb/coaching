# Lösungen zum Digitallabor (D1-D9)

Erst versuchen, dann vergleichen. Das Verhalten unten wurde am 2026-12-14 aus dem Quelltext des
DigiTrainers gelesen, Version v0.70 (Commit addd46f), und jede Beispielschaltung lief im Code dieses
Simulators selbst (in einem Browser ohne Fenster). Wenn Ihr Simulator neuer ist und etwas anderes
tut, notieren Sie es - und sagen Sie es Ihrem Trainer.

## D1 - Erste Kabel

1. `35h` = `0011 0101`: Schalter **S0, S2, S4 und S5** oben. Auf dem Board ist D0 **links**, also
   lesen sich die LEDs von links nach rechts als `1010 1100` - die Zahl rückwärts. Wir schreiben
   Binärzahlen mit Bit 0 rechts (B1, H1); dieses Board setzt S0 und D0 zuerst, nach links, wie man
   liest. Keins von beiden ist falsch - aber prüfen Sie immer, wo Bit 0 ist, bevor Sie eine LED-Reihe
   ablesen.
2. NOT NOT A = A: D0 folgt S0, wie in Abschnitt 3. Wozu: als **Puffer** - der Ausgang des Chips kann
   mehr Eingänge treiben als ein Schalter; er **frischt** ein schwaches oder langsames Signal zu einer
   sauberen 0 oder 1 **auf**; und auf einer echten Platine kostet jedes Gatter ein paar Nanosekunden,
   zwei Inverter ergeben also eine kleine **Verzögerung**.
3. S 0 → D 0, S 0 NOT → D 1: Die beiden LEDs zeigen immer entgegengesetzte Zustände. `S 0 NOT`
   invertiert nur diesen Schalter. Der 74LS04 invertiert **jedes** Signal - den Ausgang eines anderen
   Gatters, den Takt, ein Zählerbit. Das braucht man, sobald Signale von anderen Chips kommen und nicht
   von Ihren Fingern.
4. a) **Kein GND:** D0 bleibt dunkel, egal was S0 tut; mit Debug ist das Ausgangskabel grau
   (unbestimmt). Der Chip hat keine Versorgung, also treibt er nichts. Auf einer echten Platine kann
   ein Chip mit VCC, aber ohne GND über seine Eingänge teilweise versorgt werden und seltsame Dinge
   tun - das Erste, was man prüft, ist immer die Versorgung, mit dem Multimeter an den Pins des Chips
   selbst (B9).
   b) **Offener TTL-Eingang:** D0 ist **dunkel** und das Ausgangskabel **hellblau** (0). Der offene
   Eingang zählt als 1, und NOT 1 = 0. Buchse 1 treibt niemand - die 1 ist nur, wie der LS-Eingang
   einen offenen Pin liest. Auf einer echten Platine zieht ein LS-Eingang einen offenen Pin von innen
   nach +5 V - aber nur schwach, Störungen können ihn trotzdem kippen. Regel: unbenutzte Eingänge an
   +5 V oder GND legen.
   c) **Offener CMOS-Eingang:** D1 ist dunkel und das Ausgangskabel **grau** - unbestimmt. Ein
   CMOS-Eingang hat innen nichts, das ihn irgendwohin zieht; er schwebt, wohin die Störungen ihn
   tragen. Auf einer echten Platine kann der Ausgang flackern oder in der Mitte hängen, und der Chip
   zieht mehr Strom und wird warm. Einen CMOS-Eingang nie offen lassen.
   d) Der Simulator **verweigert** das Kabel: "Ausgangskonflikt: S0 / S1!" und "Kurzschluss: +5 V und
   GND dürfen nicht verbunden werden!". Auf einer echten Platine: Bei S0 = 1 und S1 = 0 drückt ein
   Ausgang Richtung 5 V, der andere zieht nach GND - ein großer Strom fließt, und einer von beiden wird
   beschädigt. +5 V direkt an GND schließt das Netzteil kurz: Eine Sicherung brennt durch, ein Kabel
   wird heiß, oder das Netzteil schaltet ab. Deshalb sagt der Simulator Nein, auch wenn beide Schalter
   gerade gleich stehen.
5. Die Datei enthält die **Kabel** als Paare von Buchsennamen (zum Beispiel `"from": "S0", "to":
   "D0"`), die Stellungen von S0-S7, des Hauptschalters und der Taktschalter, ob Debug an ist, eine
   Beschreibung, die App-Version und das Datum. Sie enthält **kein** Bild, keine Lage der Kabel auf dem
   Bildschirm und nicht, was in den Chips steckt (den Stand eines Zählers). Die Schaltung ist nur eine
   Liste von Verbindungen - eine **Netzliste**, wie sie echte Schaltungsentwurfsprogramme exportieren.
   Buchsennamen in der Datei: `S0`, `S0_NOT`, `D0`, `vcc4`, `gnd3`, `ic1-pin1` ... Nach dem Import ist
   der Trainer aus.

Eine Lösung zu Abschnitt 4 liegt in `digital/projects/d1-byte.json`: Projekt → Datei importieren.

## D2 - Vier Gatter auf einmal

Die Tabelle aus Abschnitt 2 und Übung 1:

| S0 (A) | S1 (B) | UND (D0) | XOR (D1) | NAND (D2) | NOR (D3) |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 1 | 1 | 0 | 0 | 0 |

1. Nur in einer Zeile eine 1: **UND** (nur 1 1) und **NOR** (nur 0 0). In drei Zeilen: **NAND**. In
   jeder Zeile genau entgegengesetzt: **UND und NAND** - dafür steht das N. (Das Gegenteil von XOR,
   XNOR, gibt es auf dem Board nicht.)
2. Bei S1 = 0 **folgt** D1 dem Schalter S0. Bei S1 = 1 tut D1 das **Gegenteil** von S0. XOR ist "ein
   Schalter, der ein Signal invertiert, wenn der andere Eingang es sagt" - ein steuerbarer Inverter.
   Anwendungen: Bits mit einer Maske umdrehen (B3: `x XOR FFh` invertiert alle acht Bits), zwei Bits
   vergleichen (D1 = 1 heißt "verschieden"), das Summenbit eines Addierers (D3) und das Paritätsbit
   einer seriellen Leitung (7 Datenbits + Parität, wie bei 7E1).
3. a) 2 Gatter, 2 Chips (74LS02 + 74LS04). b) 1 Gatter, 1 Chip - aber nur, weil die invertierten
   Eingänge schon da sind. c) 3 Gatter, 1 Chip. Mit einem 74LS00 mit drei freien Gattern und keinem
   freien Chip kostet c) **nichts**: kein neuer Chip, kein Platz auf der Platine, kein zusätzlicher
   Strom. Entwickler zählen Gehäuse, nicht Gatter - ein Chip hat 4 Gatter, ob man sie nutzt oder nicht,
   also werden freie Gatter als "Glue Logic" verbraucht, bevor jemand einen Chip dazusetzt.
4. D0 und D1 stimmen in allen vier Zeilen überein: `0 1 1 0`. N = ¬(A ∧ B) ist nur 0, wenn beide 1
   sind. NAND 2 liefert dann ¬(A ∧ N): 0 nur bei A = 1, B = 0. NAND 3 liefert ¬(B ∧ N): 0 nur bei
   A = 0, B = 1. NAND 4 ist 1, wenn einer von beiden 0 ist - genau dann, wenn A und B verschieden sind.
   N wird zweimal gebraucht, weil beide Hälften "nicht beide" brauchen; im Schaltplan sehen Sie, wie
   sich seine Leitung teilt. Vier NANDs sind das klassische XOR - der 74LS86 packt es nur in ein
   Gehäuse.
5. Es funktioniert: Der offene Eingang eines TTL-NAND liest sich als 1, und ¬(A ∧ 1) = ¬A. Auf einer
   echten Platine: **nein**. Der offene Eingang kann Störungen auffangen und kippen, und bei CMOS
   ginge es gar nicht (D1, 6c). Legen Sie ihn an den anderen Eingang (wie in Abschnitt 4c) oder an
   +5 V. "Geht im Simulator" heißt nicht "geht am Labortisch".

Beispielschaltungen: `digital/projects/d2-four-gates.json` (Abschnitt 2), `d2-three-ors.json`
(Abschnitt 4), `d2-xor-from-nand.json` (Übung 4).

## D3 - Rechnen mit Gattern

Der Volladdierer aus Abschnitt 3 (S2 = Cin, S1 = B, S0 = A):

| Cin | B | A | Einsen | Summe (D0) | Übertrag hinaus (D1) |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 1 | 0 |
| 0 | 1 | 1 | 2 | 0 | 1 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 2 | 0 | 1 |
| 1 | 1 | 0 | 2 | 0 | 1 |
| 1 | 1 | 1 | 3 | 1 | 1 |

1. Die Tabelle ist die aus Abschnitt 1: Summe = XOR, Übertrag = UND. "Halb", weil er keinen Eingang für
   den Übertrag hat, der aus der Spalte rechts **hereinkommt** - er kann nur die erste Spalte sein. Zwei
   Halbaddierer plus ein ODER ergeben einen Volladdierer, daher der Name.
2. Summe = 1 genau dann, wenn eine **ungerade** Anzahl von Eingängen 1 ist - das ist die **Parität**:
   XOR über alle Bits ist das Paritätsbit (D2, Übung 2). Und Übertrag hinaus = 1, wenn **mindestens
   zwei** Eingänge 1 sind: Der Übertrag des Volladdierers ist eine "Mehrheitsentscheidung". Lesen Sie
   Summe und Übertrag als eine 2-Bit-Zahl, dann erhalten Sie die Anzahl der Einsen: `11` = 3 in der
   letzten Zeile. Ein Volladdierer zählt seine Eingänge.
3. De Morgan: `¬(X ∧ Y) = ¬X ∨ ¬Y`. Mit X = NAND(A, B) = ¬(A ∧ B) und Y = NAND(Cin, P) = ¬(Cin ∧ P):
   `NAND(X, Y) = ¬X ∨ ¬Y = ¬¬(A ∧ B) ∨ ¬¬(Cin ∧ P) = (A ∧ B) ∨ (Cin ∧ P)`. Doppelte Verneinung hebt sich
   auf. Die Regel dahinter: **UND-ODER = NAND-NAND**. Jedes "ODER von UNDs" lässt sich nur aus NANDs
   bauen.
4. a) 2 + 1 = 3 (`011`, D0 und D1 an), 3 + 1 = 4 (`100`, nur D2), 3 + 3 = 6 (`110`). Die Anzeige zeigt
   3, 4, 6. b) 3 + 3 = 6 = `110`: Zwei 2-Bit-Zahlen können zusammen mehr als 3 ergeben, also wird der
   Übertrag hinaus zu Bit 2. Allgemein: n Bits + n Bits brauchen n + 1 Bits. c) Die Anzeige wird
   **dunkel**: Der Simulator zeigt nichts, solange nicht alle vier Eingänge 0 oder 1 sind. Der echte
   MC14495 ist ein CMOS-Chip - ein offener Eingang schwebt (D1, 6c). d) Mit S7 unten (E = 0) folgt die
   Anzeige der Summe. Mit S7 oben (E = 1) **hält** sie den letzten Wert, egal was die Schalter tun.
   Wieder unten: Sie springt auf die aktuelle Summe. Das ist ein **Latch** - ein einstelliger Speicher,
   und der erste Schritt zu D4.
5. a) Bit 0: 2 Gatter, Bits 1-7: 7 x 5 = 35, zusammen **37 Gatter**: 15 XOR (4 Chips 74LS86), 1 UND
   (1 Chip 74LS08), 21 NAND (6 Chips 74LS00) = **11 Chips**. b) Der Übertrag von Bit 0 kommt aus 1 Gatter
   (dem UND); jedes weitere Bit fügt 2 NANDs hinzu (NAND(Cin, P), dann das letzte NAND): 1 + 7 x 2 =
   **15 Gatterlaufzeiten**, etwa **150 ns**, bis der Übertrag aus Bit 7 gültig ist. P ist in jeder Spalte
   früh fertig - der Übertrag ist der langsame Teil: Er **läuft durch** (ripple carry). c) 150 ns passen
   locker in 1000 ns; aber der Addierer ist nur ein Schritt eines Zyklus, und bei 16 oder 32 Bits wird
   er zu langsam. Schnellere Addierer (der 74LS283, die Addierer späterer CPUs) berechnen die Überträge
   parallel: **Carry Look-ahead**.

Beispielschaltungen: `digital/projects/d3-half-adder.json` (Abschnitt 2), `d3-full-adder.json`
(Abschnitt 3), `d3-two-bit-adder.json` (Abschnitt 4).

## D4 - Der Takt und ein Zähler

Die Tabelle aus Abschnitt 2 (CLK Ausgang auf D1, QA auf D0), beginnend mit QA = 0:

| Schritt | Takt (D1) | QA (D0) |
|---|---|---|
| drücken 1 | 1 | 0 |
| loslassen 1 | 0 | **1** |
| drücken 2 | 1 | 1 |
| loslassen 2 | 0 | **0** |

QA ändert sich nur, wenn der Taster **losgelassen** wird.

1. An der **fallenden Flanke** (1 → 0): beim Loslassen. Von 0 bis F braucht es **15** Tastendrücke; der
   16. ergibt wieder **0** - 4 Bits laufen über wie das Byte in H1. Der Zähler zählt modulo 16.
2. QA: **2 s**, QB: **4 s**, QC: **8 s**, QD: **16 s**. Jeder Ausgang hat die halbe Frequenz des
   vorigen: 0,5 Hz, 0,25 Hz, 0,125 Hz, 0,0625 Hz. Das ist wieder die Regel aus H1 (dort dauerte jeder
   Schritt 0,5 s, also hatte Bit 0 eine Periode von 1 s). Ein Zähler **teilt** seine Eingangsfrequenz
   durch 2, 4, 8, 16 - echte Rechner erzeugen ihre langsameren Takte so aus einem Quarz (der 1-MHz-Takt
   der CPU im C64 wird aus einem viel schnelleren Quarz abgeleitet, dieselbe Idee).
3. 6 = `0110`: **QB → RO 1, QC → RO 2**. Er zeigt 0 ... 5 (und im Simulator kurz eine 6, wie das A aus
   Abschnitt 6). Für 1 ... 6 reicht der 74LS293 allein nicht - er kann nur auf 0 zurücksetzen. Auswege:
   vor der Anzeige 1 addieren (ein Addierer, D3), oder ein Zählerchip, der sich mit einem Startwert
   **laden** lässt (der 74LS161 und Verwandte) - oder die Würfelpunkte anders malen.
4. 12 = `1100`: **QC → RO 1, QD → RO 2**. Die Anzeige zeigt 0 ... 9, dann **A** und **b** für 10 und
   11 - der MC14495 zeigt Hex, von Zifferblättern weiß er nichts.
5. **Eine** LED leuchtet, und mit jeder Zählung wandert das Licht einen Platz weiter: D0, D1, ... D7,
   dann wieder D0 (im Simulator geprüft: nach 1 Zählung D1, nach 7 Zählungen D7, nach 8 Zählungen D0).
   **QA, QB, QC** des Zählers (0 ... 7) gehen in die Gatter; QD liegt nur an der Anzeige. Die Gatter (NOR,
   UND, NAND und Inverter) bilden einen **3-zu-8-Decoder**: Das Signal jeder LED ist für genau einen der
   acht Werte 1. Dieselbe Schaltung in einem Chip ist der 74LS138 - jeder Rechner wählt damit aus,
   welcher Speicherchip auf eine Adresse antwortet (B5).
6. Der Simulator **zählt weiter**: Er ignoriert offene Reset-Eingänge. Ein echter 74LS293 würde beide
   offenen R0-Eingänge als 1 lesen (TTL, D1 Abschnitt 6b) und im **Reset** bleiben: Die Anzeige zeigt
   für immer 0. Der Simulator behandelt offene Gattereingänge als 1, offene R0-Eingänge aber nicht - ein
   guter Punkt für einen Testbericht an den Autor. Am Labortisch: unbenutzte Reset-Eingänge an GND.

Beispielschaltungen: `digital/projects/d4-counter.json` (Abschnitt 4), `d4-decade.json` (Abschnitt 6).

## D5 - Die ALU

Alle Werte unten liefen im Simulator (v0.70). A = S0-S3, B = S4-S7; C = Cn+4 (D4), V = OVR (D5).

1. Die einzelnen Summen:
   - **3 + 2 = 5**, C 0, V 0: passt in beiden Lesarten.
   - **9 + 8 → F = 1**, C 1, V 1: vorzeichenlos 17 = 16 + 1, die 16 ging in den Übertrag.
     Vorzeichenbehaftet ist 9 gleich −7 und 8 gleich −8: −15 passt nicht in −8 ... 7.
   - **15 + 1 → F = 0**, C 1, V 0: vorzeichenlos passt 16 nicht (Übertrag). Vorzeichenbehaftet ist es
     −1 + 1 = 0: richtig, kein Überlauf.
   - **7 + 1 → F = 8**, C 0, V 1: vorzeichenlos ist 8 in Ordnung. Vorzeichenbehaftet ist 7 + 1 = 8 > 7:
     Das Ergebnis liest sich als −8, Überlauf.
2. Cn = 1 addiert eins dazu: 3 + 2 → **6**, 15 + 0 → 0 mit Übertrag. Ein Übertrag hinein macht ALUs
   **verkettbar**: Für 8 Bits geht Cn+4 des unteren Chips an Cn des oberen, genau wie der Übertrag
   zwischen den Spalten in D3. Eine CPU macht dasselbe in Software mit `ADC` (Addieren mit Übertrag) für
   Zahlen größer als ein Byte.
3. Cn = 0 zieht eins mehr ab: 7 − 5 → **1**, 3 − 3 → **F** (= −1) mit C 0. Bei der Subtraktion bedeutet
   Cn "kein Borgen"; Cn = 0 heißt "aus dem unteren Teil wurde geborgt". Das Carry-Flag des 6502
   funktioniert bei `SBC` genauso: Carry gesetzt = kein Borgen. Deshalb beginnt eine Ein-Byte-Subtraktion
   mit `SEC`, sonst würde eins zu viel abgezogen. (Der 8085 und der Z80 machen es umgekehrt: Sein Carry-Flag
   **ist** das Borgen.)
4. 12 = `1100`, 10 = `1010`: UND = `1000` = **8**, ODER = `1110` = **E**, XOR = `0110` = **6**. UND mit
   einer Maske **löscht** jedes Bit, wo die Maske 0 ist; ODER **setzt** jedes Bit, wo die Maske 1 ist;
   XOR **dreht** jedes Bit um, wo die Maske 1 ist. CLEAR ergibt 0, PRESET F, egal was A und B sind.
5. Damit jeder der beiden Eingänge der abgezogene sein kann, ohne umzuverdrahten: Kommt A von einem
   Zähler und ist B ein fester Wert, gibt es sowohl "Zähler − 5" als auch "5 − Zähler". B − A mit
   A = 12, B = 10: 10 − 12 = −2 = **E**, Cn+4 = **0** (geborgt).
6. Vier Bits statt zwei, acht Operationen statt einer, dazu Übertrags- und Überlaufflag - in einem
   Gehäuse. Für 8 Bits: zwei 74LS382, dieselben Steuerleitungen und dieselbe A/B-Verdrahtung pro
   Halbbyte, **Cn+4 des unteren Chips → Cn des oberen**. (Schnellere Chips wie der 74LS181 mit einem
   74LS182 berechnen die Überträge parallel - D3, Übung 5.)
7. Der Simulator zeigt **nichts**: Die Anzeige wird dunkel, F0-F3, Cn+4 und OVR sind unbestimmt (grau im
   Debug) - der Simulator rechnet die ALU nur, wenn jeder Eingang 0 oder 1 ist. Ein echter 74LS382 ist
   TTL: Ein offenes Cn liest sich als **1**, also würde 3 + 2 eine **6** zeigen. An anderer Stelle liest
   der Simulator offene LS-Eingänge als 1 (D1, 6b), deshalb ist das eine Notiz an den Autor wert. Am
   Labortisch: Cn nie offen lassen.

Beispielschaltungen: `digital/projects/d5-alu-add.json` (Abschnitt 3), `d5-alu-sub.json` (Abschnitt 4).

## D7 - Eine Ampel

Alle Beispielschaltungen wurden im Simulator (v0.70) durch jeden Zustand getaktet.

1. Jede Zeile stimmt mit der Tabelle überein, zum Beispiel Zustand 5 = `101`: NICHT QC = 0 (Rot aus), QA
   UND QB = 1 UND 0 = 0 (Gelb aus), NAND(QA, QB) = 1 und QC = 1, also Grün = 1. Zustand 7 = `111`:
   NAND(1, 1) = 0, Grün aus; QA UND QB = 1, Gelb an.
2. NICHT (QA UND QB) **ist** NAND(QA, QB): ein Gatter statt UND plus NICHT - und auf diesem Board stecken
   beide in eigenen Chips, es spart also auch Kabel. Rot braucht kein UND, weil ein einziges Bit (QC)
   schon "Zustände 0-3" von "Zuständen 4-7" trennt: NICHT QC genügt.
3. Fußgänger-Grün = Zustände 0-2 = QC = 0 **und** nicht (QA und QB) = **NICHT QC UND NAND(QA, QB)**. Beide
   Teile gibt es schon (IC 1 Buchse 2 und IC 4 Buchse 3), also reicht ein weiteres UND: IC 1 Buchse 2 und
   IC 4 Buchse 3 → IC 2 Buchsen 11, 12, IC 2 Buchse 10 → **D 0**. Fußgänger-Rot = NICHT Fußgänger-Grün:
   IC 2 Buchse 10 → IC 1 Buchse 3, IC 1 Buchse 4 → **D 1**. In Zustand 3 sehen die Autos Rot-Gelb - sie
   fahren gleich los. Die Fußgänger brauchen **vorher** Rot, damit die letzten die Kreuzung räumen
   können: eine **Räumzeit**.
4. Mit QD übernehmen die Zustände 0-7 und 8-15 die Rollen von "QC = 0" und "QC = 1": **Rot = NICHT QD**;
   **Gelb = QA UND QB UND QC** (Zustände 7 und 15); **Grün = QD UND NICHT Gelb**. Es passt: NICHT QD
   (IC 1), UND(QA, QB) und UND(das, QC) = Gelb (IC 2), NAND(UND(QA, QB), QC) = NICHT Gelb (IC 4), UND(QD,
   NICHT Gelb) = Grün (IC 2). Ergebnis: 7 s Rot, 1 s Rot-Gelb, 7 s Grün, 1 s Gelb. Längere Phasen kosten
   ein Zählerbit mehr, keine Lampen.
5. Nachtbetrieb:
   - Rot = NICHT QC **UND NICHT S0** (IC 2, UND 3, mit S 0 NOT);
   - Grün = (QC UND NAND(QA, QB)) **UND NICHT S0** (IC 2, UND 4);
   - Gelb = (QA UND QB UND NICHT S0) **ODER** (QB UND S0). ODER aus NANDs (D2, D3): Gelb =
     NAND( NAND(QA UND QB, NICHT S0), NAND(QB, S0) ) - drei NANDs (IC 4, NAND 2-4).

   Mit S0 = 1 folgt Gelb dem QB: an in den Zuständen 2, 3, 6, 7, aus in 0, 1, 4, 5 - 2 s an, 2 s aus. Es
   braucht **alle vier UNDs und alle vier NANDs** - genau das, was das Board hat. Die Buchse `S 0 NOT`
   spart einen Inverter; ohne sie hat IC 1 noch freie.
6. Hardware: längeres Grün heißt neue Formeln, mehr Zählerbits, neu verdrahten (Übung 4). Software: einen
   Wartewert oder ein paar Bytes in der Tabelle ändern - ohne Löten. Die Hardware-Version läuft **ohne
   CPU**, kann nicht abstürzen und reagiert in Nanosekunden; die Software-Version ist leichter zu ändern
   und zu erweitern (ein Fußgänger-Taster ist ein `IN 12H` und ein Sprung). Heutige Ampeln nutzen
   Mikrocontroller - plus eine eigene Hardware-**Sicherheitsschaltung**, die "Grün für beide Richtungen"
   unmöglich macht.

Beispielschaltungen: `digital/projects/d7-traffic.json` (Abschnitt 3), `d7-pedestrian.json` (Übung 3),
`d7-long.json` (Übung 4), `d7-night.json` (Übung 5).

## D8 - Zahlen vergleichen

Alle drei Beispielschaltungen wurden im Simulator (v0.70) für jede Eingabe geprüft: 256 Paare für die
Gleichheit und den ALU-Vergleicher, 16 für das 2-Bit-"größer".

1. XOR plus NICHT: IC 3 Buchse 3 → IC 1 Buchse 1, XNOR an IC 1 Buchse 2. Nur aus XOR: XOR mit einer
   festen 1 an einem Eingang invertiert (`x XOR 1 = NICHT x`), also ist ein zweites XOR mit +5 V an einem
   Eingang ein NICHT - **XNOR = XOR(XOR(A, B), 1)**, zwei XOR-Gatter.
2. Code 1011 = S3 S2 S1 S0 = 1 0 1 1 (Bh). Mit festem B wird jedes XOR entweder ein Draht (B = 0) oder
   ein NICHT (B = 1), und "alle Bits gleich" wird zu "S0 = 1 und S1 = 1 und S2 = 0 und S3 = 1":
   **UND(UND(S0, S1), UND(S 2 NOT, S3))** - drei UNDs, kein XOR, kein NOR. Mit festem B ist der Vergleich
   nur ein UND der richtigen Schalter oder ihrer NICHTs - genau das, was ein **Adressdecoder** tut (D4;
   eine Karte am Bus antwortet, wenn die Adressbits zu ihrem festen Code passen).
3. Jedes XOR sagt 1 für "verschieden". A = B heißt, **kein** XOR ist 1, und das ist NOR.
   `X0 UND X1 UND X2 UND X3` würde sagen "**alle** Bits verschieden", also A = NICHT B - eine andere
   Frage (A und B sind Komplemente).
4. A > B = A3·¬B3 + E3·A2·¬B2 + E3·E2·A1·¬B1 + E3·E2·E1·A0·¬B0 (Ei = XNOR(Ai, Bi)). Etwa 3 XNORs
   (3 XOR + 3 NICHT), 4 UNDs für Ai·¬Bi (S4-S7 NOT liefern ¬B umsonst), 6 weitere UNDs für die Produkte,
   3 ODER - rund **20 Gatter**. Das Board hat 4 UND, 4 NAND, 4 NOR, 4 XOR: Es passt nicht. Deshalb ist die
   Subtraktion aus Abschnitt 4 (oder ein 74LS85) der praktische Weg.
5. 3 − E: Die ALU rechnet 3 + 1 + ¬E = 5 mit Borgen, also D3 = 1, "3 < 14". Ohne Vorzeichen stimmt das,
   aber als vorzeichenbehaftete Zahlen ist −2 < 3, die Antwort ist also falsch. Für Zahlen mit Vorzeichen
   ist A < B **F3 XOR OVR** (Vorzeichen der Differenz, durch den Überlauf korrigiert): Hier sind F3 = 0
   und OVR = 0, also ist 3 nicht kleiner - richtig. CPUs haben für beides eigene Sprünge (6502 `BCC`
   gegen `BMI`/`BVS`, x86 `JB` gegen `JL`). Der 8085 hat nur die ohne Vorzeichen plus das
   Vorzeichen-Flag; ein Vergleich mit Vorzeichen braucht zusätzliche Befehle.
6. Die Kaskadeneingänge (I A>B, I A=B, I A<B) sagen, was die **niedrigeren** Bits entschieden haben. Ein
   74LS85 nutzt sie nur, wenn seine eigenen vier Bits gleich sind. Für zwei Bytes: Der Chip für das
   niedrige Halbbyte bekommt I A=B = 1, die anderen 0; seine drei Ausgänge gehen an die
   Kaskadeneingänge des Chips für das hohe Halbbyte, dessen Ausgänge das Ergebnis sind. Wie der
   Ripple-Übertrag in D3: Die Entscheidung wandert von den niedrigen Bits zu den hohen.
7. `CMP #$20` zieht 20h von A ab und behält nur die Flags - das ist Abschnitt 4, acht Bits breit; die
   Differenz wird weggeworfen. `BEQ` liest **Z**, Ihre D0 (A = B, "das Zeichen ist ein Leerzeichen").
   Abschnitt 2 würde dieselbe Frage beantworten; Übung 2 ist die Version mit dem festen 20h.

Beispielschaltungen: `digital/projects/d8-equal.json` (Abschnitt 2), `d8-greater.json` (Abschnitt 3),
`d8-alu-compare.json` (Abschnitt 4).

## D9 - Der Multiplexer

Alle drei Beispielschaltungen wurden im Simulator (v0.70) geprüft: der 1-Bit-Mux für alle 8 Eingaben,
der 4-Bit-Mux für alle 512 (16 Schalterwerte × 16 Zählerwerte × S7), die abtastende Version über einen
ganzen Zählerdurchlauf.

Übung 1:

| S | B | A | Y |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |

1. Siehe die Tabelle: Die obere Hälfte kopiert A, die untere Hälfte kopiert B.
2. S = 0: NOR(A, 0) = NICHT A, und NOR(B, 1) = 0. Das letzte NOR ergibt NOR(NICHT A, 0) = A. S = 1:
   NOR(A, 1) = 0, NOR(B, 0) = NICHT B, das letzte NOR ergibt B. Allgemein ist NOR-NOR das Spiegelbild von
   NAND-NAND: Es baut ein **ODER von UNDs** aus invertierten Eingängen - hier sind die invertierten
   Eingänge A und B selbst, und die Invertierung landet genau da, wo sie hingehört.
3. Frei: drei Inverter von IC 1 (Buchsen 11/10, 13/12, 15/14), die vier XORs von IC 3 und die sechs
   CMOS-Inverter von IC 5. Ein fünftes Bit geht nicht: Aus XOR und NICHT lässt sich kein UND machen - was
   man auch daraus kombiniert, das Umlegen eines Eingangs dreht den Ausgang immer oder nie um, und ein
   Mux muss einen Eingang ignorieren. (Und ein fünftes Zählerbit gibt es ohnehin nicht.)
4. Jedes S 7 durch QD und jedes S 7 NOT durch NICHT QD ersetzen (IC 1, Buchse 13 → 12): Bei QD = 0
   (Zustände 0-7) kommen die Schalter durch, bei QD = 1 (8-F) der Zähler. Bei 10 Hz sehen Sie 0,8 s lang
   den Schalterwert, dann 8, 9, A ... F. Schnell genug, und das Auge sähe beides zugleich: So arbeiten
   **gemultiplexte Anzeigen** - mehrere Ziffern teilen sich die Segmentleitungen, immer nur eine Ziffer
   ist eingeschaltet, hunderte Male pro Sekunde (Uhren, Taschenrechner, die Hex-Anzeigen vieler
   Trainerboards).
5. - A = 0, B = X: Y = X UND S.
   - A = X, B = 1: Y = X ODER S.
   - A = X, B = NICHT X: Y = X XOR S.
   - A = 1, B = 0: Y = NICHT S.

   Mit den richtigen festen Eingängen (0, 1, X oder NICHT X) wird ein Mux zu **jeder** Funktion. Ein Mux
   mit vier Eingängen, vier gespeicherten Bits daran und zwei Auswahlleitungen ist eine vollständige
   Wahrheitstabelle mit zwei Eingängen: eine **Lookup-Tabelle**. Ein FPGA besteht im Wesentlichen aus
   tausenden solcher Tabellen plus programmierbarer Verdrahtung.
6. Y0 = D UND NICHT S, Y1 = D UND S - zwei UNDs, mit `S 7 NOT` für NICHT S. Ein Decoder (das Lauflicht
   aus D4: ein Ausgang an, vom Zähler gewählt) ist ein Demultiplexer, dessen Dateneingang fest auf 1
   liegt - oder umgekehrt: Ein Demultiplexer ist ein Decoder mit Freigabeeingang.
7. Die drei `rrr`-Bits wählen eine von acht Quellen (B, C, D, E, H, L, Speicher bei (HL), A) für den
   zweiten Eingang der ALU: gedacht ein **8-zu-1-Mux** für jedes der acht Datenbits. Im echten Z80 sitzen die
   Register an einem internen Bus, und das gewählte wird daraufgeschaltet - die Idee aus Abschnitt 4.

Beispielschaltungen: `digital/projects/d9-mux1.json` (Abschnitt 2), `d9-mux4.json` (Abschnitt 3),
`d9-scan.json` (Übung 4).
