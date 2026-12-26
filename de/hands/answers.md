# Lösungen zu den Praxis-Lektionen (H1-H4)

Erst versuchen, dann vergleichen. Alle Sketche wurden am 2026-12-10 für den Uno übersetzt (arduino-cli,
arduino:avr 1.8.8) und ihre Logik in einer Simulation auf dem PC geprüft: Pins, die 595-Kette, ein
prellender Taster. Zeiten an echter Hardware messen Sie selbst: Wo eine Lösung eine Zahl vom Labortisch
nennt, steht das dabei.

## H1 - Binär zählen

1. Jeder Schritt dauert 0,5 s. Bit 0 wechselt bei jedem Schritt: 0,5 s an, 0,5 s aus, eine Periode von
   **1 s**. Bit 1 wechselt alle 2 Schritte: **2 s**. Bit i: **2^i s**; Bit 7: **128 s** (64 s an, 64 s
   aus). Jedes Bit ist halb so schnell wie das rechts daneben - das ist ein Binärzähler.
2. 127 = `0111 1111`, dann 128 = `1000 0000`: Sieben LEDs gehen aus, eine geht an. 255 = `1111 1111`,
   dann **0**: `n` ist ein `byte`, 8 Bits; 256 bräuchte ein neuntes, also geht es verloren - das Byte
   *läuft über* (B4).
3. Acht LEDs: 8 x 9 mA = **72 mA** - in Ordnung: unter 20 mA pro Pin und unter den 200 mA für den ganzen
   Chip. Mit 100 Ω: 3 V / 100 Ω = **30 mA** pro Pin - über der Arbeitsgrenze von 20 mA, nahe am absoluten
   Grenzwert von 40 mA; die LED hält es vielleicht aus, der Pin altert.
4. Zum Beispiel:
   ```cpp
   for (int i = 7; i >= 0; i--)
     Serial.print((n >> i) & 1);
   Serial.println();
   ```
5. a) Die Schleife von `h1_fast` wird zu 30 Takten übersetzt (gezählt im übersetzten Code: `in`, `lds`,
   `mul`, `andi`, `or`, `out`, ... und der Rücksprung): ein Zählschritt = 30 / 16 MHz = **1,875 µs**.
   Bit 0 wechselt bei jedem Schritt: Die Periode an D2 ist **3,75 µs**, etwa **267 kHz**. Alle 1,024 ms
   braucht der Timer-Interrupt des Uno (der hinter `millis()`) ein paar µs: Dort sehen Sie einen etwas
   längeren Schritt.
   b) Mit acht `digitalWrite()` dauert ein Zählschritt um ein Vielfaches länger: Jeder Aufruf sucht Port
   und Bit des Pins in Tabellen und prüft, ob ein Timer (PWM) an dem Pin hängt. Messen Sie es an Ihrem Uno
   und teilen Sie durch 8: Das ist ein `digitalWrite()`. (Für diesen Kurs noch nicht an Hardware gemessen
   - tragen Sie Ihre Zahl hier ein.) Die Lehre ist die aus P1-P3: Der bequeme Weg kostet Zeit.

## H2 - Bits und ein Taster

1. Offen: **HIGH** (der Pull-up). Gedrückt: **LOW** (der Pin ist mit GND verbunden). Ohne Pull-up, offen:
   unbestimmt - der Eingang schwebt und kann HIGH oder LOW lesen oder von selbst wechseln, z. B. wenn eine
   Hand in die Nähe kommt.
2. Vom Labortisch, nicht von hier: typischerweise ein paar Flanken, über deutlich unter einer
   Millisekunde bis zu einigen Millisekunden, bei jedem Druck anders und oft auch beim Loslassen. Billige
   Taster prellen länger. Deshalb sind 20 ms eine sichere Wartezeit. (In der PC-Simulation ließ ein Prellen
   mit 4 Flanken den ersten Sketch für einen Druck **4** zählen und `h2_debounce` **1**.)
3. 20 ms sind länger als das Prellen und kürzer als ein menschlicher Druck (etwa 100 ms oder mehr). Mit
   2 ms können noch Preller durchkommen. Mit 500 ms gehen schnelle Drücke verloren: Der Taster muss eine
   halbe Sekunde ruhig sein, bevor er zählt.
4. Zum Beispiel, mit `byte light = 1;` statt des Zählers:
   ```cpp
   if (stable == LOW) {
     light = light << 1;          // one place to the left
     if (light == 0) light = 1;   // bit 7 was shifted out: start at bit 0
     show(light);
   }
   ```
   (`(light << 1) | (light >> 7)` macht dasselbe in einer Zeile: nach links rotieren.)
5. In `setup()`: `pinMode(A0, INPUT_PULLUP);`, und eine zweite Kopie des Entprell-Codes für A0 mit eigenen
   `last`, `stable`, `changed`, die `n--` macht. Nach 0 kommt **255** (`1111 1111`): Das Byte läuft nach
   unten über, umgekehrt wie in H1, Aufgabe 2.

## H3 - Das Schieberegister

1. /OE an 5 V: Die Ausgänge sind abgeschaltet (hochohmig): Alle LEDs bleiben dunkel, die Daten werden
   trotzdem geschoben. /MR an GND: Das Schieberegister wird gelöscht gehalten - nichts kann
   hineingeschoben werden. /MR offen: Er schwebt (ein CMOS-Eingang, B7) und kann den Chip zufällig
   zurücksetzen: Lassen Sie nie einen Eingang offen.
2. 330 Ω: 8 x 9 mA = **72 mA** - über den 70 mA des 595 insgesamt. 1 kΩ: 3 V / 1 kΩ = 3 mA, 8 x 3 mA =
   **24 mA**: gut im Rahmen. Die LEDs sind dunkler, aber gut zu sehen.
3. `LSBFIRST` sendet Bit 0 zuerst, also landet es an Q7: Das Muster ist **gespiegelt**. 1 lässt die LED
   ganz links (Q7) leuchten, 2 die zweite von links (Q6), 3 beide.
4. Mit beiden Takten an einer Leitung übernimmt das Speicherregister bei jeder Taktflanke den Inhalt des
   Schieberegisters - den von *vor* dieser Flanke: Es ist immer **einen Schritt hinterher** (das Datenblatt
   SN74HC595 von TI sagt das auch). Nach 8 Impulsen zeigen die LEDs die Zahl **um eins nach rechts
   geschoben**, und links das niedrigste Bit der vorigen Zahl: Bei n = 2 sehen Sie `1000 0001`, bei 3
   `0000 0001` (in einer Simulation geprüft). Auf dem Analysator: Die Ausgänge wechseln bei jedem
   Taktimpuls, nicht einmal.
5. Vom Labortisch, nicht von hier: `shiftOut()` benutzt für jedes Bit `digitalWrite()`, also dauert ein
   Byte einige Dutzend µs (16 Aufrufe von `digitalWrite` für Daten und Takt, dazu die Schleife);
   `h3_myshift` tut dasselbe und ist etwa gleich schnell. Die Größe: `h3_myshift` hat **kein `Serial`** -
   allein die serielle Bibliothek ist über 1 KB groß. Vergleichen Sie `h3_shift` ohne seine
   `Serial`-Zeilen.

## H4 - Hex auf zwei Anzeigen

1. Ihre: Notieren Sie den Typ und die Pinbelegung, die Sie gefunden haben.
2. `2` = a b d e g = Bits 0, 1, 3, 4, 6 = 1 + 2 + 8 + 16 + 64 = **0x5B**. `F` = a e f g = 1 + 16 + 32 + 64
   = **0x71**. H = b c e f g = **0x76**; L = d e f = **0x38**; P = a b e f g = **0x73**; U = b c d e f =
   **0x3E**.
3. Die Zehner sind `n / 10`, die Einer `n % 10` (der Rest) - B4. Zum Beispiel:
   ```cpp
   show(DIGIT[n / 10], DIGIT[n % 10]);
   n++;
   if (n > 99) n = 0;
   ```
4. Das Byte der **linken** Ziffer kommt zuerst: Es wird durch U1 hindurch in U2 geschoben, und U2 steuert
   die linke Ziffer. Andersherum gesendet, tauschen die Ziffern: 1F erschiene als F1. (In der Simulation
   geprüft: Alle 256 Zahlen erscheinen mit dem oberen Nibble links.)
5. Nehmen Sie `loop()` und die Pin-Einrichtung aus `h2_debounce` und ersetzen Sie dessen `show(n)` durch
   `show(DIGIT[n >> 4], DIGIT[n & 0x0F])` mit `show()` und Tabelle aus `h4_hex`.
