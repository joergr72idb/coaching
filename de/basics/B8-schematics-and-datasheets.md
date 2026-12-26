# B8: Schaltpläne, Pinbelegungen und Datenblätter lesen

Hardware wird auf drei Arten dokumentiert: **Schaltpläne** (wie die Teile verbunden sind),
**Pinbelegungen** (welcher Pin welcher ist) und **Datenblätter** (was ein Bauteil kann und was nicht).
Diese Lektion bringt Ihnen bei, alle drei zu lesen - mit einem echten Chip und dem Erweiterungsport
des CPC.

Antworten in `notes/B8.md`, Lösungen in `answers.md`, Abschnitt B8.

## 1. Schaltzeichen

```
 Widerstand    ──┤▭├──    oder  ──/\/\/──
 Kondensator   ──┤├──
 LED           ──▷|──     (Strom fließt in Pfeilrichtung; der Strich ist die Kathode, -)
 Masse         ──┴── mit ⏚ darunter, oder "GND"
 Versorgung    beschriftet mit +5V, +3V3, VCC
 ein Knotenpunkt    ──●──   (ein Punkt = verbunden; Kreuzungen ohne Punkt sind NICHT verbunden)
 Gatter:  AND  ═D─    OR  ═)─    ein kleiner Kreis ○ an einem Ein- oder Ausgang = invertiert (NOT)
```

Schaltpläne zeichnen oft nicht jede Leitung: Zwei Leitungen mit **demselben Namen** (ein "Netzname")
sind verbunden, sogar auf verschiedenen Seiten. `A15` hier und `A15` dort sind eine Leitung.

## 2. Pinnummern

Ein Chip im DIP- oder SOIC-Gehäuse: Suchen Sie die **Kerbe** oder den **Punkt** - das ist das Ende mit
Pin 1. Pins werden von oben gesehen **gegen den Uhrzeigersinn** gezählt: die linke Seite hinunter,
dann die rechte Seite hinauf.

```
          Kerbe
       ┌───U───┐
   1 ──┤       ├── 20
   2 ──┤       ├── 19
   .   │ Sicht │   .
   .   │ oben  │   .
  10 ──┤       ├── 11
       └───────┘
```

Steckverbinder wie der 50-polige Platinenstecker des CPC haben zwei Reihen: ungerade Pins auf der
einen Seite, gerade auf der anderen. Prüfen Sie immer **durch Messen**, welche Seite welche ist, bevor
Sie etwas einstecken (B9) - Pinbelegungen im Internet widersprechen sich, wie das FujiNet-CPC-Projekt
herausgefunden hat.

## 3. Das Datenblatt

Jeder Chip hat eins, meist vom Hersteller (kostenloses PDF). Die Teile, die Sie am häufigsten
brauchen:

| Abschnitt | Was er Ihnen sagt |
|---|---|
| **Features / description** (Seite 1) | was es ist, der Versorgungsbereich, die Schlüsseleigenschaft ("Eingänge vertragen bis 5,5 V") |
| **Pin configuration** | die Pinbelegung, Pinnamen, welcher Pin Pin 1 ist |
| **Function table** | eine Wahrheitstabelle (B2) der Steuerpins |
| **Absolute maximum ratings** | die Grenzen: **überschreiten Sie sie, kann der Chip sterben**. Kein Arbeitsbereich! |
| **Recommended operating conditions** | der Arbeitsbereich: Versorgungsspannung, Eingangsspannungen, Temperatur |
| **Electrical characteristics** | VIH, VIL, VOH, VOL (B7), Ströme |
| **Switching characteristics** | wie schnell: Laufzeit in ns (B5, Übung 5) |

## 4. Ein echtes Beispiel: der 74LVC245A

Die Funktionstabelle (vereinfacht):

| /OE | DIR | Was passiert |
|---|---|---|
| L | L | B-Daten auf den A-Bus |
| L | H | A-Daten auf den B-Bus |
| H | X | getrennt (beide Seiten hochohmig) |

`L` = low, `H` = high, `X` = egal. "Hochohmig" (Hi-Z) heißt, der Ausgang ist abgeschaltet - als wäre
der Pin nicht angeschlossen.

Pins (20-poliges Gehäuse): 1 = DIR, 2-9 = A1-A8, 10 = GND, 11-18 = B8-B1, 19 = /OE, 20 = VCC.

## 5. Der Erweiterungsport des CPC (ein Teil)

| Pin | Signal | | Pin | Signal |
|---|---|---|---|---|
| 2 | GND | | 27 | +5 V |
| 43 | ROMDIS | | 49 | GND |
| 50 | CLOCK (4 MHz) | | | |

(Die vollständige Tabelle: *Das Schneider CPC Systembuch* von Günther Woigk, "Der Expansion-Port", S. 224.)

## Übungen

**1. Schaltzeichen**

Zeichnen Sie einen Schaltplan: eine 5-V-Versorgung, ein 300-Ω-Widerstand und eine LED nach GND.
Markieren Sie die Kathode der LED.

**2. Pins zählen**

a) Welcher Pin liegt in einem 14-poligen DIP gegenüber von Pin 1? Gegenüber von Pin 3?
b) Welche Pins sind beim 74LVC245A VCC und GND? Viele Chips der 74er-Reihe setzen sie in die Ecken:
   in welche?

**3. Funktionstabelle**

a) Am Datenbus der FujiNet-CPC-Platine ist A die Seite des RP2350 und B die Seite des CPC. Der CPC
   liest von der Platine: Welche Werte müssen /OE und DIR haben?
b) Was ist der sichere Zustand, solange noch niemand weiß, was der CPC tut - und welcher Pin
   entscheidet das?
c) Vergleichen Sie mit B2, Übung 5: Welcher Gatterausgang treibt DIR, welcher /OE?

**4. Absolute Maximalwerte gegen empfohlene Werte**

Das Datenblatt sagt: Versorgungsspannung "absolute maximum -0.5 V to 6.5 V", "recommended 1.65 V to
3.6 V". a) Sind 5 V an VCC erlaubt? Ist das eine gute Idee? b) Warum gibt es zwei verschiedene
Tabellen?

**5. Selbst finden**

Laden Sie das Datenblatt des 74LVC245A herunter (Suche: "74LVC245A datasheet"; Nexperia und Texas
Instruments stellen ihn beide her). Finden Sie:

a) die maximale Eingangsspannung, b) VIH bei VCC = 3,3 V, c) die Laufzeit bei 3,3 V,
d) was "Ioff" bedeutet und warum das für das FujiNet-CPC-Projekt wichtig ist (B7, Abschnitt 3).

**6. Netznamen**

In einem Schaltplan ist eine Leitung auf Seite 1 mit `ROMSEL` beschriftet und ein Pin auf Seite 3 mit
`ROMSEL`. Es gibt keine Linie zwischen ihnen. Sind sie verbunden? Wie prüfen Sie das an der echten
Platine? (B9.)
