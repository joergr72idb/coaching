# H2: Bits und ein Taster - von Hand zählen, und warum ein Taster lügt

In H1 hat der Uno von selbst gezählt. Jetzt zählen Sie: ein Druck, ein Schritt. Das klingt trivial,
und der erste Versuch geht auf interessante Weise schief - der Logikanalysator zeigt, warum. Danach
ändern Sie einzelne Bits mit den Masken aus B3.

Antworten in `notes/H2.md`, Lösungen in `hands/answers.md`, Abschnitt H2. Nach H1 und B3; B2 hilft
(active low).

## 1. Was Sie brauchen

Die Schaltung aus H1, dazu ein **Taster** und eine Steckbrücke. Den Logikanalysator für Abschnitt 4.

## 2. Ein Eingang mit Pull-up

Der Taster kommt zwischen **D12 und GND** - sonst nichts. In `setup()`:

```cpp
pinMode(BUTTON, INPUT_PULLUP);
```

`INPUT_PULLUP` schaltet einen Widerstand im Chip ein (20-50 kΩ, laut Datenblatt des ATmega328P), vom Pin
nach 5 V. Bei offenem Taster zieht dieser Widerstand den Pin hoch: `digitalRead()` liefert `HIGH`.
Gedrückt verbindet der Taster den Pin direkt mit GND: `LOW`. Also **gedrückt = LOW**: Der Taster ist
*active low* (B2). Der einzige Strom ist der durch den Pull-up: 5 V / 20-50 kΩ, ein Zehntel bis ein
Viertel Milliampere.

Ohne Pull-up „schwebt" ein offener Eingang: Er liest, was er aus der Luft auffängt (B7).

## 3. Der erste Versuch: an der Flanke zählen

`arduino/h2_button/h2_button.ino`:

```cpp
void loop() {
  byte now = digitalRead(BUTTON);
  if (last == HIGH && now == LOW) {                 // falling edge: the button was just pressed
    n++;
    show(n);
    Serial.println(n);
  }
  last = now;
}
```

Zählen, solange der Taster `LOW` ist, würde pro Druck tausende Male zählen - `loop()` läuft sehr
schnell. Deshalb zählt der Sketch die **Flanke**: den Moment, in dem der Pin von `HIGH` nach `LOW` geht.
`show()` ist die Schleife aus H1 mit acht `digitalWrite()`.

Drücken Sie zwanzigmal, langsam, und beobachten Sie den seriellen Monitor. Zählt jeder Druck genau eins?

## 4. Was der Analysator sieht

Kanal 0 an D12, Masse an GND, 5 V. Stellen Sie den **Trigger** auf eine fallende Flanke an Kanal 0, die
Abtastrate auf 1 MHz, und drücken Sie einmal. Zoomen Sie auf den Anfang: Der Pin geht nicht sauber von
`HIGH` nach `LOW`. Eine kurze Zeit springt er hin und her - die Metallkontakte **prellen**, bevor sie
zur Ruhe kommen. Der Uno ist schnell genug, um jeden dieser Sprünge als Druck zu sehen.

## 5. Entprellen

`arduino/h2_debounce/h2_debounce.ino` glaubt dem Taster erst, wenn er 20 ms gleich geblieben ist:

```cpp
void loop() {
  byte now = digitalRead(BUTTON);
  if (now != last) {                                // it moved: start waiting again
    changed = millis();
    last = now;
  }
  if (millis() - changed >= STEADY_MS && now != stable) {
    stable = now;                                   // it has been steady long enough
    if (stable == LOW) {                            // a real press
      n++;
      show(n);
      Serial.println(n);
    }
  }
}
```

`millis()` ist die Uhr des Uno: die Millisekunden seit dem Start (wie die Jiffies des Atari in P1). Jede
Änderung startet die Wartezeit neu; nur ein Zustand, der 20 ms hält, wird übernommen.

## 6. Bits mit Masken

`show()` nimmt jedes beliebige Byte. Mit den Operatoren aus B3 können Sie einzelne Bits von `n` ändern,
bevor Sie es anzeigen:

```cpp
n | 0x01            // sets bit 0
n & 0xFE            // clears bit 0
n ^ 0xFF            // inverts all bits
n << 1              // shifts all bits left by one: times 2
(n >> 4) & 0x0F     // the high nibble, moved down
```

## Aufgaben

1. **Offen und gedrückt.** Was liefert `digitalRead(12)` bei offenem und bei gedrücktem Taster? Was
   würde es ohne Pull-up bei offenem Taster lesen?
2. **Wie lange prellt er?** Mit dem Analysator: Wie viele Flanken macht ein Druck, und wie lange dauert es
   von der ersten bis zur letzten? Drücken Sie zehnmal: immer gleich? Und beim Loslassen?
3. **Die Wartezeit.** Warum 20 ms? Was passiert mit 2 ms? Mit 500 ms - drücken Sie ein paarmal schnell.
4. **Ein Lauflicht.** Ändern Sie `h2_debounce` so, dass jeder Druck **eine** leuchtende LED um eine Stelle
   nach links schiebt, und nach Bit 7 beginnt es wieder bei Bit 0. Nehmen Sie ein Byte mit genau einem
   gesetzten Bit.
5. **Auch abwärts.** Ein zweiter Taster an A0 (A0 ist auch der digitale Pin 14) zählt abwärts. Was zeigt
   die Anzeige nach 0, wenn Sie abwärts zählen - und warum?

## Fragen

- Warum ist ein Taster mit Pull-up active low?
- Was ist eine Flanke, und warum zählt der Sketch Flanken und nicht Zustände?
- Was heißt Prellen, und warum sieht man es erst mit einem schnellen Rechner?
- Nennen Sie zwei Arten zu entprellen: eine in Software, eine in Hardware.
