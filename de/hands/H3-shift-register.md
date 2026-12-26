# H3: Weniger Leitungen - das Schieberegister 74HC595

Acht LEDs brauchten in H1 acht Pins. Mit zwei Anzeigen in H4 wären es sechzehn - mehr, als der Uno übrig
hat. Ein **Schieberegister** löst das: Das Byte wandert über **eine** Leitung, Bit für Bit, und ein Chip
setzt es an acht Ausgängen wieder zusammen. Sie lesen sein Datenblatt (B8), verdrahten es und sehen mit
dem Logikanalysator, wie die Bits wandern.

Antworten in `notes/H3.md`, Lösungen in `hands/answers.md`, Abschnitt H3. Nach H1 und B8 (Datenblätter);
der Analysator-Teil nach B11.

## 1. Was Sie brauchen

| Teil | Anzahl |
|---|---|
| die LEDs aus H1 | 8 |
| **74HC595** | 1 |
| Widerstände **1 kΩ** (nicht 330 Ω - Aufgabe 2) | 8 |
| Kondensator 100 nF | 1 |
| der Logikanalysator, auf 5 V | für Abschnitt 5 |

Nehmen Sie die LEDs und Widerstände von D2-D9 ab: Ab jetzt steuert sie der 595.

## 2. Wie ein Schieberegister arbeitet

Im 74HC595 stecken zwei Reihen aus je 8 Flipflops (Speicherzellen für je ein Bit):

```
DS (data) ──►[ shift register: 8 bits ]──► Q7' (to the next chip, H4)
                  ▲ SH_CP: each rising edge moves everything one place on and takes DS in
                  │
             [ storage register: 8 bits ]──► Q0 ... Q7 (the outputs)
                  ▲ ST_CP: a rising edge copies the shift register here (the "latch")
```

Ein Byte senden: Für jedes seiner 8 Bits das Bit an **DS** legen, dann eine steigende Flanke an
**SH_CP**. Nach 8 Flanken sitzt das Byte im Schieberegister. Eine steigende Flanke an **ST_CP** kopiert
es an die Ausgänge - alle 8 auf einmal, so zeigen die LEDs die Bits nie, während sie unterwegs sind.

## 3. Die Schaltung

Der 74HC595 im 16-poligen Gehäuse (die Kerbe oben, Pin 1 links davon):

```
         ┌───U───┐
    Q1  1│       │16 VCC  ── 5 V
    Q2  2│       │15 Q0
    Q3  3│       │14 DS   ── D11 (data)
    Q4  4│       │13 /OE  ── GND (outputs on)
    Q5  5│       │12 ST_CP ── D10 (latch)
    Q6  6│       │11 SH_CP ── D13 (clock)
    Q7  7│       │10 /MR  ── 5 V (no reset)
   GND  8│       │ 9 Q7'  (free for now)
         └───────┘
```

- **VCC (16) an 5 V, GND (8) an GND**, und der 100-nF-Kondensator direkt zwischen Pin 16 und 8: Er hält
  die Versorgung ruhig, wenn Ausgänge schalten.
- **/OE (13) an GND und /MR (10) an 5 V.** Der Strich bedeutet *active low* (B2): /OE = „output enable"
  wirkt, wenn er LOW ist; /MR = „master reset" löscht alles, wenn er LOW ist - also muss er HIGH sein.
- **Q0-Q7** jeweils über 1 kΩ an eine LED, nach GND: Q0 = Bit 0 (rechts), Q7 = Bit 7 (links).
- Die drei Leitungen zum Uno: **D11 → DS, D13 → SH_CP, D10 → ST_CP.** Das sind die SPI-Pins des Uno
  (MOSI, SCK, SS): Der Analysator kann den Verkehr als SPI dekodieren.

## 4. Der Sketch

`arduino/h3_shift/h3_shift.ino`:

```cpp
void loop() {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, n);               // 8 bits, the highest first
  digitalWrite(LATCH, HIGH);                        // rising edge: the 8 bits appear on Q0-Q7
  Serial.println(n, BIN);
  n++;
  delay(500);
}
```

`shiftOut()` gehört zur Arduino-Bibliothek. `arduino/h3_myshift/h3_myshift.ino` macht dasselbe von Hand,
damit Sie sehen, was drinsteckt:

```cpp
void send(byte value) {
  digitalWrite(LATCH, LOW);
  for (int i = 7; i >= 0; i--) {                    // bit 7 first: it ends up on Q7
    digitalWrite(DATA, (value >> i) & 1);           // put the bit on the data line ...
    digitalWrite(CLOCK, HIGH);                      // ... the rising clock edge takes it in
    digitalWrite(CLOCK, LOW);
  }
  digitalWrite(LATCH, HIGH);                        // copy the 8 shifted bits to the outputs
}
```

Das zuerst gesendete Bit wird noch siebenmal weitergeschoben: Es landet am weitesten hinten, an Q7.
Deshalb bringt `MSBFIRST` (Bit 7 zuerst) Bit 7 an Q7.

## 5. Mit dem Logikanalysator

Drei Kanäle: D11 (Daten), D13 (Takt), D10 (Latch), Masse an GND, 5 V. Trigger auf die steigende Flanke
des Latch, Abtastrate 4 MHz oder mehr. Sie sehen acht Taktimpulse, die Datenleitung, die zwischen ihnen
wechselt, und am Ende den Latch, der auf HIGH geht. Fügen Sie einen **SPI-Decoder** hinzu: MOSI = D11,
Takt = D13, CS = D10 (active low), Mode 0, MSB zuerst. Er schreibt das Byte in Hex über die Spur.

## Aufgaben

1. **Die festen Pins.** Was passiert mit /OE an 5 V? Mit /MR an GND? Mit /MR gar nicht angeschlossen?
2. **Der Strom.** Das Datenblatt (NXP 74HC595) erlaubt insgesamt **70 mA** über VCC oder GND, 35 mA pro
   Ausgang. Mit 330 Ω bräuchte jede LED etwa 9 mA - wie viel bei 255? Und mit 1 kΩ?
3. **Andersherum.** Erst vorhersagen, dann ausprobieren: `LSBFIRST` statt `MSBFIRST`. Was zeigen die LEDs
   bei 1, 2, 3?
4. **Ohne Latch.** Verbinden Sie ST_CP mit SH_CP (beide an D13) und lassen Sie D10 frei. Was ändert sich?
   Genau hinschauen, auch auf dem Analysator.
5. **Wie lange?** Mit dem Analysator: Wie lange dauert ein Byte mit `shiftOut()`, und mit `h3_myshift`?
   Warum ist `h3_myshift` (990 Bytes) weniger als halb so groß wie `h3_shift` (2094 Bytes)?

## Fragen

- Was tut das Schieberegister, und was tut das Speicherregister?
- Warum landet das zuerst gesendete Bit an Q7?
- Was bedeutet der Strich in /OE und /MR?
- Zwei Chips hintereinander: Wofür ist Q7'?
