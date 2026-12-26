# H4: Hex auf zwei 7-Segment-Anzeigen

Ein Byte sind zwei Hex-Ziffern (B1): `C8` statt `11001000`. In dieser Lektion zeigt der Uno es so an, auf
zwei 7-Segment-Anzeigen, jede von einem eigenen 74HC595 gesteuert - zwei Schieberegister in einer Kette,
16 Bits über dieselben drei Leitungen. Zuerst finden Sie heraus, wie Ihre Anzeigen gebaut sind, dann
schreiben Sie die Tabelle, die aus einer Zahl Segmente macht.

Antworten in `notes/H4.md`, Lösungen in `hands/answers.md`, Abschnitt H4. Nach H3.

## 1. Was Sie brauchen

| Teil | Anzahl |
|---|---|
| 7-Segment-Anzeigen, je eine Ziffer, beide vom selben Typ | 2 |
| 74HC595 | 2 |
| Widerstände 1 kΩ | 16 |
| Kondensatoren 100 nF | 2 |
| der Logikanalysator, auf 5 V | für Abschnitt 6 |

## 2. Eine 7-Segment-Anzeige

Sieben LEDs in Form einer 8, dazu ein Punkt. Die Segmente haben feste Namen:

```
      aaa
     f   b
      ggg
     e   c
      ddd   dp
```

Alle acht LEDs teilen sich einen Anschluss, den **gemeinsamen** Pin (die meisten Anzeigen haben ihn
zweimal, am mittleren Pin jeder Reihe). Es gibt zwei Sorten:

- **gemeinsame Kathode** (CC, common cathode): Der gemeinsame Pin kommt an **GND**; ein Segment leuchtet,
  wenn sein Pin **HIGH** ist.
- **gemeinsame Anode** (CA, common anode): Der gemeinsame Pin kommt an **5 V**; ein Segment leuchtet,
  wenn sein Pin **LOW** ist - wieder active low (B2).

Die Pinbelegung unterscheidet sich von Typ zu Typ: Schauen Sie ins Datenblatt der Anzeige, oder finden
Sie sie mit einem 1-kΩ-Widerstand und 5 V heraus (gemeinsamer Pin an GND, der Widerstand von 5 V an einen
Pin nach dem anderen; leuchtet gar nichts, den gemeinsamen Pin an 5 V und den Widerstand an GND - B9:
immer mit Widerstand).

## 3. Die Schaltung: zwei 595 in einer Kette

Beide 595 werden wie in H3 verdrahtet (VCC, GND, 100 nF, /OE an GND, /MR an 5 V), mit zwei Änderungen:

- **Die Kette:** Der erste 595 (U1) bekommt DS wie bisher von **D11**. Sein **Q7' (Pin 9)** geht an **DS
  (Pin 14) von U2**. SH_CP und ST_CP beider Chips werden verbunden: D13 und D10.
- **Die Ausgänge:** an jedem Chip **Q0 → a, Q1 → b, ... Q6 → g, Q7 → dp**, jeweils über 1 kΩ. U1 steuert
  die **rechte** Ziffer, U2 die **linke**.
- **Die gemeinsamen Pins:** an GND (gemeinsame Kathode) oder an 5 V (gemeinsame Anode).

```
D11 ──► U1 DS        U1 Q7' ──► U2 DS
D13 ──► SH_CP of U1 and U2
D10 ──► ST_CP of U1 and U2
U1 Q0-Q7 ──[1 kΩ]──► right digit a b c d e f g dp
U2 Q0-Q7 ──[1 kΩ]──► left digit  a b c d e f g dp
```

Jetzt laufen 16 Bits durch die Kette. Die ersten 8 gesendeten werden durch U1 hindurch in U2 geschoben:
Deshalb sendet der Sketch **zuerst die linke** Ziffer, dann die rechte.

## 4. Den Typ finden: `h4_segtest`

`arduino/h4_segtest/h4_segtest.ino` lässt die Segmente a, b, c, d, e, f, g, dp nacheinander auf beiden
Ziffern leuchten, je eine Sekunde, und schreibt in den seriellen Monitor, welches gemeint ist:

- **Es leuchtet immer genau ein Segment,** das, das der Monitor nennt: richtig verdrahtet, und der Typ im
  Sketch (`#define COMMON_ANODE 0`) stimmt.
- **Alle Segmente bis auf eins leuchten:** Ihre Anzeigen haben eine gemeinsame Anode. Setzen Sie
  `#define COMMON_ANODE 1` - der Sketch invertiert dann jedes Byte (`~`), bevor er es sendet.
- **Das falsche Segment leuchtet:** Zwei Leitungen sind vertauscht. Notieren Sie, welche, und korrigieren
  Sie die Verdrahtung.

## 5. Die Tabelle: `h4_hex`

Jede Ziffer 0-F bekommt ein Byte: Bit 0 = a ... Bit 6 = g. Für `1` leuchten nur b und c: `0000 0110` =
`0x06`.

```cpp
const byte DIGIT[16] = {
  0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07,   // 0 1 2 3 4 5 6 7
  0x7F, 0x6F, 0x77, 0x7C, 0x39, 0x5E, 0x79, 0x71    // 8 9 A b C d E F
};

void loop() {
  show(DIGIT[n >> 4], DIGIT[n & 0x0F]);             // high nibble left, low nibble right
  ...
  n++;
  delay(500);
}
```

`b` und `d` sind klein geschrieben: Ein großes B sähe aus wie eine 8, ein großes D wie eine 0. Die Tabelle
ist dieselbe Idee wie `digits` in `puthex` aus B10: Eine Zahl geht als Index hinein, das richtige Muster
kommt heraus. Setzen Sie `COMMON_ANODE` so, wie Sie es herausgefunden haben, laden Sie hoch und sehen Sie
zu, wie es von `00` bis `FF` zählt; der serielle Monitor zeigt dieselbe Zahl dezimal, hex und binär.

## 6. Mit dem Logikanalysator

D11, D13, D10 wie in H3, dazu Q7' von U1 (Pin 9) auf einem vierten Kanal. Trigger auf den Latch. Der
SPI-Decoder zeigt jetzt **zwei** Bytes pro Latch. Auf dem vierten Kanal sehen Sie die Bits U1 in Richtung
U2 verlassen: dieselbe Datenleitung, um acht Taktimpulse verzögert.

## 7. Andere Wege, und was danach kommt

Zwei 595, einer pro Ziffer, sind der einfachste Weg: Jedes Segment hat seinen eigenen Ausgang und leuchtet
ständig (*statisch*). Mit vier oder acht Ziffern wird das groß. Der übliche Trick ist **Multiplexing**:
ein 595 für die Segmente aller Ziffern und ein Transistor pro Ziffer, der ihren gemeinsamen Pin schaltet.
Die Ziffern wechseln sich ab, ein paar hundert Mal pro Sekunde - zu schnell fürs Auge. Fertige Chips wie
der MAX7219 erledigen das für Sie.

Was Sie gebaut haben, ist eine kleine Version dessen, was Adress- und Datenbus eines Rechners tun (B5):
Bits auf Leitungen, ein Takt, der sagt, wann sie gelten, und ein Latch, das das Ergebnis hält. In einem echten
Mikrorechner begegnen Ihnen dieselben Ideen wieder, eine Ebene tiefer: B5 und die Rechner-Lektionen S1-S9.

## Aufgaben

1. **Ihre Anzeigen.** Welcher Typ sind sie? Welche Pins sind a-g, dp und der gemeinsame? Zeichnen Sie die
   Pinbelegung.
2. **Die Bytes.** Berechnen Sie die Bytes für `2` und `F` selbst aus der Zeichnung in Abschnitt 2 und
   vergleichen Sie mit der Tabelle. Dann die Buchstaben H, L, P und U.
3. **Dezimal.** Ändern Sie `h4_hex` so, dass es stattdessen dezimal von `00` bis `99` zählt (nach 99 kommt
   00). Welche zwei Zahlen brauchen Sie aus `n`, und wie bekommen Sie sie?
4. **16 Bits auf dem Analysator.** Welches Byte kommt im SPI-Decoder zuerst, das der linken Ziffer oder
   das der rechten? Warum muss es so herum sein? Was würden Sie sehen, wenn `show()` sie andersherum
   sendete?
5. **Wieder der Taster.** Bauen Sie den entprellten Taster aus H2 ein (D12): Jeder Druck zählt eins,
   angezeigt in Hex.

## Fragen

- Was ist der Unterschied zwischen gemeinsamer Kathode und gemeinsamer Anode, und wie geht der Sketch
  mit beiden um?
- Warum erscheinen `b` und `d` klein?
- Wie kommen 16 Bits über eine Datenleitung zu zwei Chips?
- Was ist Multiplexing, und warum sieht man die Ziffern nicht flackern?
