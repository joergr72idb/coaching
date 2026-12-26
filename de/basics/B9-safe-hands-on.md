# B9: Praxis - sicherer Umgang, das Multimeter, Reihenfolge beim Einschalten

Echte Hardware verzeiht viele Fehler und ein paar wenige gar nicht. Diese Rechner sind 40 Jahre alt
und lassen sich nicht im Laden ersetzen. Diese Lektion ist die praktische: mit dem Trainer, am Tisch,
mit einem echten Computer, einem Multimeter und einem Steckbrett.

Antworten in `notes/B9.md`, Lösungen in `answers.md`, Abschnitt B9.

## 1. Die Regeln am Tisch

1. **Ein- und ausstecken nur, wenn alles aus ist.** Erweiterungen, Joysticks an alten Rechnern,
   Diskettenlaufwerke, Flachbandkabel: zuerst auf **beiden** Seiten ausschalten. Stecken unter Strom
   ist die häufigste Art, einen 40 Jahre alten Chip zu zerstören.
2. **Eine Änderung nach der anderen**, dann testen. Wenn etwas kaputtgeht, wissen Sie, was es war.
3. **Stoppregeln:** ein Geruch, irgendetwas, das sich warm anfühlt, ein höherer Strom als erwartet -
   **erst ausstecken, dann nachdenken.** (Der Inbetriebnahmeplan des FujiNet CPC: über 300 mA zuerst
   USB raus, dann den CPC aus.)
4. **Statische Elektrizität (ESD):** Berühren Sie etwas Geerdetes (ein Metallgehäuse eines
   angeschlossenen Geräts, eine ESD-Matte), bevor Sie Chips und Platinen anfassen. Halten Sie
   Platinen an den Kanten, nicht an den Pins.
5. **Alte Netzteile:** nie öffnen. Originale C64-Netzteile fallen bekanntermaßen aus und liefern dann
   zu viel Spannung; der Trainer prüft sie vor der Benutzung.
6. **Prüfen Sie die Ausrichtung eines Steckers zweimal.** Platinenstecker und Flachbandkabel lassen
   sich oft verkehrt herum oder um einen Pin versetzt einstecken.

## 2. Das Multimeter

| Einstellung | Zeichen | Misst | Wie es angeschlossen wird |
|---|---|---|---|
| Gleichspannung | V⎓ | Spannung zwischen zwei Punkten | **parallel**: schwarz an GND, rot an den Punkt |
| Widerstand | Ω | Widerstand | Schaltung **stromlos**, Bauteil am besten ausgebaut |
| Durchgang | ))) (Piepser) | "sind diese zwei Punkte verbunden?" | stromlos; es piept unter ein paar Ohm |
| Gleichstrom | A⎓ | Strom durch eine Leitung | **in Reihe**: die Leitung wird aufgetrennt, das Messgerät in die Lücke |

**Der klassische Fehler:** das Messgerät auf Strom (A) gestellt und dann wie eine Spannung über eine
Versorgung gemessen. Im Strommodus ist das Messgerät fast ein Kurzschluss: Die Sicherung brennt durch -
oder Schlimmeres. **Prüfen Sie immer die Einstellung und die Buchse der roten Leitung, bevor Sie
irgendetwas berühren.**

Für Strom ist ein **USB-Strommessgerät** (ein kleiner Stecker zwischen PC und Platine) bei Platinen
mit USB-Versorgung der einfache und sichere Weg.

## 3. Reihenfolge beim Einschalten

Wenn zwei Dinge mit verschiedener Versorgung verbunden werden, ist es wichtig, welches zuerst angeht
(B7, Abschnitt 3). Die Fragen, die man stellen muss:

- Was passiert mit einem Eingang eines **unversorgten** Chips, wenn die andere Seite schon an ist?
- Gibt es einen Zustand, in dem beide Seiten dieselbe Leitung treiben?
- Welche Pull-Widerstände halten alles sicher, während ein Mikrocontroller noch startet?

Bei der FujiNet-CPC-Platine wurde die Antwort gleich mit eingebaut: Die 74LVC-Bauteile vertragen 5 V,
während sie aus sind, und Pull-Widerstände halten Datenbus und ROMDIS freigegeben. Also sind beide
Reihenfolgen sicher - trotzdem hält sich die Platine bei der Inbetriebnahme an eine feste
Reihenfolge, damit jede Messung vom selben Zustand ausgeht.

## 4. Inbetriebnahme: von "kein Strom" bis "es läuft"

Eine neue Schaltung wird in Stufen eingeschaltet, jede mit einer Prüfung:

```
1. Strom AUS:   Durchgangsprüfung jeder Leitung gegen die Liste; kein Kurzschluss zwischen Versorgung und GND
2. Strom AN:    Strom über ein Messgerät - unter dem erwarteten Wert? nach 5 Minuten nichts warm?
3. Versorgung:  die richtige Spannung am VCC-Pin jedes Chips
4. statisch:    die Signale, die stillhalten sollen (Pull-ups, Pull-downs), haben den richtigen Pegel
5. dynamisch:   dann Takte, Busse, Firmware - mit einem Logikanalysator
```

So ist der Inbetriebnahmeplan des Trainers für die FujiNet-CPC-Platine aufgebaut.

## 5. Der Logikanalysator (ein Ausblick)

Ein Multimeter zeigt eine Spannung, die sich nicht ändert. Bussignale ändern sich Millionen Mal pro
Sekunde (B5: 250 ns pro Z80-Takt). Ein **Logikanalysator** zeichnet viele Signale gleichzeitig als 0/1
über die Zeit auf und zeigt sie als Zeitdiagramm. Er "triggert" - beginnt die Aufzeichnung -, wenn
sich ein gewähltes Signal ändert. Der Analysator des Trainers ist ein Raspberry Pi Pico 2 mit freier
Firmware auf der V2-Platine von gusmanb: Der Pico 2 allein verträgt nur 3,3 V, deshalb setzt die
Platine Pegelwandler davor (B7), die den 5-V-CPC vertragen - mit dem Spannungsschalter auf 3V3. Alles dazu
in [B11](B11-logic-analyser.md).

## Übungen (am Tisch, mit dem Trainer)

**1. Bevor Sie irgendetwas berühren**

a) Stellen Sie das Multimeter auf Gleichspannung. In welche Buchse gehört die rote Leitung? Was würde
   passieren, wenn sie in der Buchse "A" steckte?
b) Messen Sie eine frische 1,5-V-Batterie. Vertauschen Sie dann die Leitungen. Was zeigt die Anzeige?

**2. Widerstand und Durchgang**

a) Messen Sie einen Widerstand mit Farbringen und lesen Sie dann seine Ringe (schlagen Sie den
   Farbcode nach). Stimmen beide überein? Welche Toleranz ist aufgedruckt (der letzte Ring)?
b) Finden Sie mit der Durchgangsprüfung heraus, welche Pins eines Flachbandkabel-Steckers zu Ader 1
   (der farbigen Kante) gehören. Warum muss das Kabel dabei ausgesteckt sein?

**3. Einen echten Rechner messen** (der Trainer schaltet ihn ein)

Am Erweiterungsport des CPC 6128 mit einem Adapter, nichts eingesteckt:
a) Messen Sie zwischen Pin 27 und Pin 2. Was erwarten Sie (B8, Abschnitt 5)? Was messen Sie?
b) Messen Sie zwischen Pin 50 und Pin 2. Der Pin führt einen 4-MHz-Takt - was zeigt ein Multimeter
   für ein Signal, das je die Hälfte der Zeit 0 und 5 V ist? Warum ist das als Prüfung nützlich?

**4. Das ohmsche Gesetz, gemessen**

Bauen Sie auf einem Steckbrett: 5 V (oder 3,3 V von einer USB-Platine), einen 1-kΩ-Widerstand, eine LED
nach GND.
a) Sagen Sie den Strom voraus (B7, Übung 1b). b) Messen Sie die Spannung am Widerstand und berechnen
Sie den Strom mit dem ohmschen Gesetz. c) Messen Sie den Strom direkt, in Reihe. Stimmen b und c
überein?

**5. Pull-up**

Steckbrett: ein 10-kΩ-Widerstand von 3,3 V zu einer freien Reihe, ein Draht aus dieser Reihe, den Sie
an GND halten können.
a) Messen Sie die Reihe: Draht frei, dann Draht an GND. b) Berechnen Sie den Strom, wenn er an GND
liegt. c) Warum geht nichts kaputt, obwohl Sie die Leitung nach GND "kurzschließen"?

**6. Denkfragen**

a) Warum ist "erst ausstecken, dann nachdenken" besser als andersherum?
b) Eine Platine funktioniert, wenn der CPC zuerst eingeschaltet wird, aber nicht andersherum. Welchen
   Abschnitt von B7 würden Sie zuerst lesen, und was würden Sie messen?
