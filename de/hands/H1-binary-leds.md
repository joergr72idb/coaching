# H1: Binär zählen - 8 LEDs an einem Arduino Uno

In B1 standen Binärzahlen auf Papier. Hier bekommt ein Byte acht Lichter: Ein Arduino Uno zählt von 0
bis 255, jede LED zeigt ein Bit, und der serielle Monitor zeigt dieselbe Zahl dezimal, hexadezimal und
binär. Am Ende beobachten Sie die acht Leitungen mit dem Logikanalysator - und messen, wie schnell ein
Mikrocontroller wirklich ist.

Antworten in `notes/H1.md`, Lösungen in `hands/answers.md`, Abschnitt H1. Nach B1; B7 hilft bei den
Widerständen.

## 1. Was Sie brauchen

| Teil | Anzahl |
|---|---|
| Arduino Uno mit USB-Kabel | 1 |
| Steckbrett, Steckbrücken | 1 |
| LEDs (rot ist am einfachsten) | 8 |
| Widerstände 330 Ω | 8 |
| der Logikanalysator (B11), auf **5 V** geschaltet | für Abschnitt 6 |

Die Sketche liegen in `arduino/`. Öffnen Sie `arduino/h1_count/h1_count.ino` in der Arduino IDE, wählen
Sie das Board **Arduino Uno** und seinen Port und laden Sie hoch.

## 2. Der Uno in zwei Minuten

Das Herz des Uno ist ein **ATmega328P**: ein 8-Bit-Mikrocontroller mit **16 MHz**, 32 KB Flash (das
Programm), 2 KB RAM und 1 KB EEPROM: ein ganzer Rechner in einem Chip. Seine Pins D0-D13 und A0-A5
können jeweils Eingang oder Ausgang sein. Ein Ausgang liegt entweder auf 0 V (`LOW`) oder auf 5 V
(`HIGH`).

**D0 und D1 bleiben frei:** Sie sind die serielle Leitung zum PC (Hochladen und serieller Monitor).
Deshalb beginnen die LEDs bei D2.

## 3. Die Schaltung

Jede LED bekommt ihren eigenen Widerstand: vom Pin durch den Widerstand zum langen Bein der LED
(Anode), vom kurzen Bein (Kathode) nach GND.

```
D2 ──[330 Ω]──►|── GND      Bit 0 (die LED ganz rechts)
D3 ──[330 Ω]──►|── GND      Bit 1
 ...
D9 ──[330 Ω]──►|── GND      Bit 7 (die LED ganz links)
```

Setzen Sie die LEDs in eine Reihe, **Bit 7 links**, so wie Sie eine Binärzahl schreiben. Warum 330 Ω?
Der Pin liefert 5 V, eine rote LED braucht etwa 2 V, bleiben 3 V für den Widerstand: I = 3 V / 330 Ω ≈
9 mA (B7, ohmsches Gesetz). Der ATmega328P erlaubt 40 mA pro Pin als absoluten Grenzwert (20 mA sind
eine gute Arbeitsgrenze) und insgesamt 200 mA über seine Versorgungspins.

## 4. Der Sketch

`arduino/h1_count/h1_count.ino`:

```cpp
const byte LED_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // LED_PIN[i] shows bit i

byte n = 0;                                         // 8 bits: 0 ... 255, then 0 again

void setup() {
  for (byte i = 0; i < 8; i++)
    pinMode(LED_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (byte i = 0; i < 8; i++)
    digitalWrite(LED_PIN[i], (n >> i) & 1);         // bit i of n: shift it down, mask the rest
  Serial.print(n);                                  // decimal
  Serial.print('\t');
  Serial.print(n, HEX);
  Serial.print('\t');
  Serial.println(n, BIN);
  n++;                                              // after 255 comes 0: the byte overflows
  delay(500);
}
```

Ein Arduino-Programm hat zwei Teile: `setup()` läuft einmal beim Start, `loop()` läuft immer wieder,
endlos. Die Sprache ist C++ - für diese Programme dasselbe wie das C aus P2. `(n >> i) & 1` ist B3: Bit i
an Stelle 0 schieben, dann alles andere wegmaskieren.

Öffnen Sie den seriellen Monitor (Lupen-Symbol, 9600 Baud) und schauen Sie zu:

```
5	5	101
6	6	110
7	7	111
8	8	1000
```

## 5. Beim Zählen zusehen

Schauen Sie auf die LEDs, bevor Sie weiterlesen. Welche blinkt am schnellsten? Welche bewegt sich
kaum? Was passiert bei 127 → 128 und bei 255?

## 6. Mit dem Logikanalysator

Verbinden Sie die Kanäle 0-7 des Analysators mit D2-D9 (Kanal 0 = D2 = Bit 0) und seine Masse mit GND
des Uno. **Stellen Sie den Schalter des Analysators auf 5 V.** Zeichnen Sie ein paar Sekunden mit
niedriger Abtastrate auf (1 kHz reicht bei 500 ms pro Schritt). Sie sehen acht Rechtecksignale, jedes
halb so schnell wie das darüber. Die meisten Analysator-Programme können die acht Kanäle als einen
**Bus** zeigen: eine Zahl pro Zeitpunkt, in Hex.

Dann laden Sie `arduino/h1_fast/h1_fast.ino` hoch: derselbe Zähler **ohne** `delay()` und ohne
`digitalWrite()` - er schreibt die Bits direkt in die Port-Register des Chips:

```cpp
void loop() {
  PORTD = (PORTD & 0x03) | (n << 2);        // bits 0-5 of n -> D2-D7, keep D0 and D1
  PORTB = (PORTB & 0xFC) | (n >> 6);        // bits 6-7 of n -> D8, D9, keep the rest
  n++;
}
```

Die LEDs glimmen jetzt nur noch. Zeichnen Sie mit hoher Abtastrate auf (mehrere MHz) und messen Sie die
Periode an D2.

## Aufgaben

1. **Schnell und langsam.** Mit `delay(500)`: Wie lang ist eine ganze An-Aus-Periode von Bit 0? Von
   Bit 1? Von Bit 7? Finden Sie die Regel.
2. **Überlauf.** Was zeigt der serielle Monitor nach 127 und nach 255? Schreiben Sie beide Schritte
   binär. Warum geht `n` wieder auf 0?
3. **Der Strom.** Eine LED mit 330 Ω braucht etwa 9 mA. Wie viel brauchen alle acht bei 255? Ist das
   erlaubt? Was würden 100 Ω für einen Pin bedeuten?
4. **Führende Nullen.** `Serial.println(n, BIN)` gibt `101` aus, nicht `00000101`. Schreiben Sie eine
   Schleife, die immer alle 8 Bits ausgibt.
5. **Wie schnell?** a) Mit dem Analysator: Welche Periode hat D2 mit `h1_fast`, und wie lange dauert ein
   Zählschritt? Wie viele Takte sind das bei 16 MHz? b) Entfernen Sie `delay()` und die fünf
   `Serial`-Zeilen aus `h1_count` und messen Sie wieder an D2. Wie viel langsamer ist `digitalWrite()`?

## Fragen

- Warum ist die LED ganz rechts Bit 0 und nicht Bit 1?
- Was tun `setup()` und `loop()`?
- Warum bleiben D0 und D1 frei?
- Was schützt der Widerstand, die LED oder den Pin?
