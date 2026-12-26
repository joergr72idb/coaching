# B11: Der Logikanalysator

Ein Multimeter zeigt eine Spannung, die stillsteht. Die Signale eines Computers ändern sich
millionenfach pro Sekunde: Der Takt des CPC tickt alle 250 ns (B5), und ein ganzer Speicherzugriff
ist in weniger als einer Mikrosekunde vorbei. Um sie zu sehen, braucht man ein Gerät, das viele
Leitungen gleichzeitig aufzeichnet, sehr schnell, und sie untereinander anzeigt: einen
**Logikanalysator**. Diese Lektion erklärt, wie er arbeitet, was seine Zahlen bedeuten und wie man
den des Trainers benutzt - zuerst an einem langsamen, ungefährlichen Signal, dann (mit dem Trainer)
am CPC.

Setzt B5 (Bus, Takt), B7 (Logikpegel) und B9 (die Regeln am Tisch) voraus. Antworten in
`notes/B11.md`, Lösungen in `answers.md`, Abschnitt B11.

## 1. Drei Messgeräte, drei Fragen

| Gerät | Zeigt | Gut für | Blind für |
|---|---|---|---|
| Multimeter | eine Spannung, gemittelt | "Liegen 5 V an?", "Läuft der Takt?" (B9: etwa 2,5 V) | alles, was sich schneller als etwa eine Zehntelsekunde ändert |
| Oszilloskop | die echte Spannung über die Zeit, auf 2-4 Kanälen | die *Form* eines Signals: langsame Flanken, Überschwingen, ein Pegel, der "fast" high ist | die Reihenfolge von Ereignissen auf 10 Leitungen gleichzeitig |
| Logikanalysator | 0 oder 1 über die Zeit, auf 8-24 Kanälen | *Reihenfolge und Zeitverhalten* vieler digitaler Signale: Busse, Protokolle | Spannungen: eine Leitung mit 1,9 V erscheint als saubere 0 oder 1 |

Der Logikanalysator vertraut den Logikpegeln (B7). Das ist seine Stärke - er kann einen ganzen Bus
beobachten - und seine Schwachstelle: Ist ein Pegel schlecht, zeichnet er trotzdem eine saubere 0
oder 1. Wenn etwas unmöglich aussieht, prüfen Sie die Pegel mit einem Oszilloskop oder einem
Multimeter.

## 2. Wie er arbeitet: Abtasten

Der Analysator beobachtet die Leitungen nicht ununterbrochen. In einem festen Takt nimmt er eine
**Abtastung** (engl. *sample*): Er liest alle Eingänge im selben Moment und speichert ein Bit pro
Kanal. Danach zeichnet er die gespeicherten Abtastungen als Zeitdiagramm.

- **Abtastrate**, in Abtastungen pro Sekunde: 200 MS/s ("Mega-Samples") = 200 Millionen Abtastungen
  pro Sekunde.
- **Abtastperiode** = 1 / Abtastrate: bei 200 MS/s **5 ns** zwischen zwei Abtastungen.

```
Signal       ____/‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾\______
Abtastungen   |    |    |    |    |    |      eine alle 5 ns
gespeichert   0    1    1    1    1    0
              ^ irgendwo hier war die Flanke: der Analysator weiß nur "zwischen zwei Abtastungen"
```

Daraus folgen drei Regeln:

1. **Jede Flanke ist um eine Abtastperiode unsicher.** Bei 5 ns pro Abtastung heißt eine gemessene
   Zeit von 40 ns in Wirklichkeit "zwischen 35 und 45 ns".
2. **Ein Puls, der kürzer als die Abtastperiode ist, kann ganz verschwinden:** Er fällt zwischen
   zwei Abtastungen. Ein 3-ns-Störpuls bei 5 ns Abtastung wird mal gesehen, mal nicht.
3. **Zwei Flanken, die näher als eine Abtastperiode beieinander liegen, lassen sich nicht ordnen.**
   Landen sie in derselben Abtastung, sehen sie gleichzeitig aus.

Faustregel: Tasten Sie **mindestens 4-mal** pro kürzestem Puls ab, den Sie sehen wollen, und **10-mal
oder öfter**, wenn Sie seine Länge messen wollen.

## 3. Speicher: wie lange man aufzeichnen kann

Jede Abtastung braucht Speicher. Der Analysator speichert eine feste Zahl von Abtastungen, also:

> Aufzeichnungsdauer = Zahl der Abtastungen / Abtastrate

Bei 200 MS/s reichen 30.000 Abtastungen 150 µs lang. Bei 1 MS/s reichen dieselben 30.000 Abtastungen
30 ms. Sie **wählen also die langsamste Rate, die noch zeigt, was Sie brauchen** - schnell für einen
Buszyklus, langsam für eine serielle Leitung. Eine zu schnelle Rate füllt den Speicher, bevor etwas
Interessantes passiert.

## 4. Der Trigger: wann aufgezeichnet wird

Der Speicher ist klein, und der interessante Moment ist kurz. Der **Trigger** legt fest, wann
aufgezeichnet wird:

- **Flankentrigger:** Start, wenn ein Kanal steigt (0 nach 1) oder fällt (1 nach 0).
- **Mustertrigger:** Start, wenn mehrere Kanäle gleichzeitig eine gewählte Kombination zeigen, z. B.
  "`/RD` = 0 und A15 = 1 und A14 = 1" - ein Lesezugriff auf das obere ROM des CPC.
- **Abtastungen vor dem Trigger (Pre-Trigger):** Der Analysator zeichnet ständig in einen
  Ringspeicher auf und behält einige Abtastungen von *vor* dem Trigger. Das zeigt, was zu dem
  Ereignis geführt hat - oft der interessanteste Teil.
- **Abtastungen nach dem Trigger (Post-Trigger):** wie viel danach aufgezeichnet wird.
- **Burst / wiederholte Aufzeichnungen:** Manche Analysatoren schärfen sich nach jeder Aufzeichnung
  neu und zeichnen dasselbe Ereignis mehrmals auf, um zu sehen, ob es immer gleich ist.

Löst der Trigger nie aus, ist auch das eine Information: Das Ereignis, auf das Sie gewartet haben,
ist nie eingetreten (oder Ihre Sonde sitzt am falschen Pin).

## 5. Anschließen: Masse, Pegel, Leitungen

1. **Zuerst die Masse.** Der Analysator misst jeden Eingang gegen seine eigene Masse (GND). Verbinden
   Sie seine Masse mit der Masse der Schaltung, **bevor** Sie irgendeine Signalsonde anschließen -
   ohne gemeinsame Masse sind die Messwerte Unsinn, und Strom kann sich einen Weg durch die Eingänge
   suchen.
2. **Die Eingangsspannung muss passen.** Ein nackter Analysator-Chip an 3,3 V verträgt **nur
   3,3-V-Signale**. Ein 5-V-Rechner (der CPC, der C64, der Atari) braucht einen **Puffer**
   dazwischen - einen Pegelwandler, dessen Eingänge 5 V vertragen (B7, B8): entweder einen, der auf
   der Analysator-Platine schon eingebaut ist, oder einen eigenen 74LVC245A an 3,3 V. 5 V direkt an
   3,3-V-Eingängen beschädigen den Chip, manchmal schleichend. **Hat der Analysator einen
   Spannungsschalter, stellen Sie ihn ein, bevor Sie irgendetwas anschließen** (Abschnitt 6).
3. **Reihenfolge beim Einschalten:** zuerst der Analysator, dann die Schaltung; beim Ausschalten
   zuerst die Schaltung, zuletzt der Analysator. Ein Chip ohne Versorgung, an dessen Eingängen
   Signale liegen, kann *über* diese versorgt werden (B7, Abschnitt 3).
4. **Kurze Leitungen**, und bei hoher Geschwindigkeit eine Masseleitung pro Bündel von Signalen. Ein
   20 cm langes, frei hängendes Kabel fängt die Flanken seiner Nachbarn ein (Übersprechen) und zeigt
   Störpulse, die es in der Schaltung nicht gibt.
5. **Nicht angeschlossene Kanäle** zeigen Zufallswerte - oder eine feste 0, wenn die Eingänge
   Pull-down-Widerstände haben, wie bei der Platine des Trainers. Ignorieren Sie sie, oder schalten
   Sie sie in der Software ab.

## 6. Der Analysator des Trainers: die V2-Platine des gusmanb LogicAnalyzer mit einem Pico 2

Ein Raspberry Pi Pico 2 (eine RP2350-Platine für ein paar Euro) mit freier Open-Source-Firmware und
einem Desktop-Programm, beides von Agustín Gimenez Bernad:
[github.com/gusmanb/logicanalyzer](https://github.com/gusmanb/logicanalyzer).
Der des Trainers ist die **V2-Platine** des Projekts: Der Pico 2 ist auf eine Trägerplatine mit
Pegelwandlern, einer langen zweireihigen Eingangsleiste und einem Spannungsschalter gelötet.

| | |
|---|---|
| Kanäle | 24 (mehrere Geräte lassen sich für mehr verketten) |
| Abtastrate | bis 100 MS/s auf dem ursprünglichen Pico; die Pico-2-Firmware (Release 6) wird mit bis zu 200 MS/s beworben, und 400 MS/s in einem kurzen "Blast"-Modus |
| Speicher | laut Wiki des Projekts für den ursprünglichen Pico: mehr Abtastungen bei weniger Kanälen (8 / 16 / 24 Kanäle: bis etwa 131.000 / 65.000 / 32.000 Abtastungen nach dem Trigger); der Pico 2 hat mehr RAM, laut Autor etwa dreimal so viel |
| Trigger | Flanke (ein Kanal, steigend oder fallend); Muster (bis 16 Kanäle, aus Kanal 1-16); ein schnelles Muster auf bis zu 5 Kanälen; Burst-Modus mit dem Flankentrigger |
| Eingänge | ein nackter Pico 2: die Pins des RP2350, nur **3,3 V**. Die V2-Platine: sechs Pegelwandler TXU0104 davor, Eingänge **0-5,5 V**, ein Schalter mit drei Stellungen für die Eingangsseite (EXT / 3V3 / 5V0) |
| Software | "LogicAnalyzer" für Windows, macOS und Linux; Kanalnamen, ein Messdialog (Abtastungen, Dauer, Frequenz), CSV-Export für PulseView, Decoder für seriell, I2C und SPI, und seit Release 6 die Protokolldecoder von sigrok |

**Lesen Sie die echten Zahlen an Ihrem eigenen Gerät ab.** Die Tabelle stammt aus dem Wiki und dem
README des Projekts, die der Autor selbst "etwas veraltet" nennt, und die Grenzen ändern sich mit der
Firmware. Wenn der Analysator angeschlossen ist, öffnen Sie die Aufzeichnungseinstellungen und
schreiben Sie auf, was *Ihre* Version anbietet: höchste Abtastrate pro Modus, höchste Zahl von
Abtastungen vor und nach dem Trigger. Das ist Übung 1.

**Die V2-Platine** (geprüft an ihren Konstruktionsdateien und am Datenblatt des TXU0104 von TI):

- **Signale kommen nur an die lange Leiste** - Reihen `24|1` bis `13|12`, jede mit zwei Pins (Kanal 1
  und Kanal 24 teilen sich Reihe `1`), danach die Reihen 3V3, 5V0, VREF und GND. Nie an die eigenen
  Pins des Pico: Die liegen hinter den Pegelwandlern.
- **Der Schalter legt die Spannung der Eingangsseite fest:** L = EXT (vom VREF-Pin der Leiste),
  C = 3V3, R = 5V0. **Auf L, ohne etwas an VREF, liest jeder Kanal 0** - egal, was angeschlossen ist.
  Der Trainer hat genau damit einen Abend verloren.
- **Für den CPC (und andere 5-V-Rechner mit TTL/NMOS): C, 3V3.** Die Eingänge vertragen in jeder
  Stellung bis 5,5 V, 5-V-Signale sind also sicher. Bei 3,3 V gilt ein Pegel ab etwa 1,9 V als 1 und
  unter etwa 0,9 V als 0 (ein Schmitt-Trigger: zwei Schwellen, B7) - passend für TTL, dessen 1 nur
  ab 2,4 V zugesagt ist. Auf R (5V0) steigt die Schwelle für die 1 auf 2,7-3,3 V, und schwache
  2,4 V vom Z80 werden vielleicht als 0 gelesen.
- **Jeder Eingang hat einen schwachen Pull-down** (5 MOhm): Ein offener Kanal liest eine feste 0, und
  der Analysator belastet die Schaltung kaum.
- **Jeder Kanal läuft durch einen Pegelwandler-Chip** mit ein paar ns Verzögerung (bis etwa 12 ns).
  Vier Kanäle teilen sich einen Chip (1-4, 5-8, ...) und passen am besten zueinander (etwa 3 ns).
  Flanken, deren *Reihenfolge* zählt, gehören auf denselben Chip.

**An einem nackten Pico 2** (ohne Platine) ist es anders: 3,3-V-Eingänge ohne Schutz (am CPC nur auf
der 3,3-V-Seite der FujiNet-Platine oder hinter einem Sondenpuffer 74LVC245A), und **RP2350-Erratum E9**: Ein Eingang, der auf high getrieben und dann offen gelassen
wurde, kann bei etwa 2 V hängen bleiben und weiter 1 lesen (der README-Beitrag "Pico 2: born dead").

## 7. Eine erste Aufzeichnung: eine serielle Leitung

Das ungefährlichste Signal für den Anfang ist eine **serielle 3,3-V-Leitung**: langsam, einfach, und
sie sagt etwas, das man nachprüfen kann.

Ein serielles (UART-)Byte mit 9600 Baud, 8 Datenbits, keine Parität, 1 Stoppbit ("8N1"):

- Die Leitung ruht auf **1** (Ruhezustand).
- **Startbit:** 0, eine Bitzeit lang.
- **8 Datenbits, das niedrigste zuerst.**
- **Stoppbit:** 1.
- Eine Bitzeit = 1 / 9600 s = **104,17 µs**; ein Byte = 10 Bits = etwa 1,04 ms.

```
Ruhe  Start  b0 b1 b2 b3 b4 b5 b6 b7  Stopp  Ruhe
‾‾‾‾‾‾\____/‾‾...                     ‾‾‾‾‾‾‾‾‾‾‾‾      das Zeichen "U" = $55 = %01010101
```

`U` ist das klassische Testzeichen: `$55`, mit dem niedrigsten Bit zuerst gesendet, ist 1,0,1,0,1,0,1,0
- mit Start- und Stoppbit wechselt die Leitung einfach hin und her, ein Rechtecksignal, das man
messen kann (Übung 3).

**Der Aufbau** (mit dem Trainer):

1. Ein USB-Seriell-Adapter mit **3,3 V** (Jumper oder Aufschrift prüfen: viele haben 5 V!) oder ein
   zweiter Pico mit einem kleinen Programm, das über seinen UART sendet. Nur TX und GND werden
   gebraucht.
2. Masse des Analysators an die Masse des Adapters, Kanal 1 des Analysators an TX.
3. Zuerst der Analysator: an den PC anstecken, das Programm LogicAnalyzer öffnen, das Gerät wählen.
4. Aufzeichnungseinstellungen: Kanal 1 heißt `TX`, eine Abtastrate von **1 MS/s** (etwa 104
   Abtastungen pro Bit), einige hundert Abtastungen vor dem Trigger, einige tausend danach;
   **Flankentrigger, Kanal 1, fallend** - das Startbit.
5. Aufzeichnung starten, dann vom PC ein Zeichen senden. Unter Linux zum Beispiel:

   ```sh
   stty -F /dev/ttyUSB0 9600 raw
   printf 'U' > /dev/ttyUSB0
   ```

6. Messen, dann den seriellen Decoder (9600 Baud, 8N1) hinzufügen und ihn das Byte lesen lassen.

## 8. Einen Bus lesen: der ROM-Zugriff des CPC (mit dem Trainer)

Dafür wurde der Analysator gekauft: Stufe 5 der Inbetriebnahme des FujiNet CPC
des Trainers. Zehn Kanäle, direkt vom Erweiterungsport des CPC an die Leiste
der Platine, Schalter auf **C (3V3)**. `/RD`, `/ROMEN`, ROMDIS und CLOCK kommen auf die Kanäle 1-4 -
ein Pegelwandler-Chip, damit ihre Flanken ihre Reihenfolge behalten:

| Kanal | Signal | Was es sagt |
|---|---|---|
| CLOCK | die 4 MHz des Z80 | das Zeitraster: 250 ns pro Takt |
| `/M1` | Befehl holen | die CPU liest einen Befehl |
| `/RD` | lesen | die CPU will ein Byte |
| `/ROMEN` | ROM-Auswahl des Gate Array | "jetzt soll ein ROM antworten" |
| ROMDIS | von der Platine | "das eigene ROM des CPC: still sein" |
| `/DRIVE` | von der Platine | die Platine legt ihr Byte auf den Datenbus |
| D0 | Datenbit 0 | das Byte selbst (ein Bit davon) |
| ROMSEL | GPIO der Platine | "unser ROM ist ausgewählt" |
| A15, A14 | Adresse | oberes ROM (beide 1) oder nicht |

Die Frage, die die Aufzeichnung beantwortet: **Geht ROMDIS hoch, bevor `/ROMEN` runtergeht?** Wenn ja,
treibt das eigene ROM des CPC den Bus nie, während die Platine es tut. Laut Modell kommt ROMDIS etwa
2 ns nach `/RD` - näher als eine Abtastung bei 200 MS/s (Abschnitt 2, Regel 3). Deshalb ist hier der
Blast-Modus (400 MS/s, 2,5 ns) wichtig.

Sie müssen nicht jede Zeile des Inbetriebnahmeplans verstehen. Sie müssen das Bild lesen können: einen
ROM-Zugriff finden, `/RD` nach unten folgen, sehen, welche Leitung sich als Nächste bewegt.

## Übungen

**1. Kennen Sie Ihr Gerät** (mit angeschlossenem Analysator, sonst nichts)

a) Öffnen Sie die Aufzeichnungseinstellungen. Schreiben Sie die höchste Abtastrate auf, und die
   höchste Zahl von Abtastungen vor und nach dem Trigger mit 8, 16 und 24 Kanälen. Passen sie zur
   Tabelle in Abschnitt 6?
b) Mit 24 Kanälen und der größten Zahl nach dem Trigger, die Sie gefunden haben: Wie lange kann er
   bei der schnellsten Rate aufzeichnen? Bei 1 MS/s?

**2. Erst auf Papier: Abtastraten**

a) Wie groß ist die Abtastperiode bei 24 MS/s, 100 MS/s, 200 MS/s und 400 MS/s?
b) Der Takt des CPC hat eine Periode von 250 ns. Wie viele Abtastungen pro Taktperiode sind es bei
   jeder der vier Raten?
c) Der ROM-Zugriff der FujiNet-Platine hat im ungünstigsten Fall 40 ns Reserve. Welche der vier
   Raten kann eine Lücke von 40 ns überhaupt zeigen? Welche kann sie auf 10 % genau messen?
d) Zwei Flanken liegen tatsächlich 3 ns auseinander. Bei welchen Raten kann der Analysator ihre
   Reihenfolge erkennen - immer, manchmal, nie?

**3. Die serielle Leitung** (Abschnitt 7, mit dem Trainer)

a) **Vorhersage** vor der Aufzeichnung: Wie lang ist ein Bit von `U` bei 9600 Baud? Wie lang ist es
   von der fallenden Flanke des Startbits bis zur steigenden Flanke des Stoppbits? Welche Frequenz
   hat das Rechtecksignal?
b) Aufzeichnen, und alle drei mit dem Messdialog messen. Wie nah liegen Sie?
c) Senden Sie jetzt `A` (`$41`). **Zeichnen** Sie die Leitung zuerst auf Papier (Ruhe, Start, 8 Bits
   das niedrigste zuerst, Stopp), dann aufzeichnen und vergleichen.
d) Schalten Sie den Decoder ein. Zeigt er `U` und `A`? Ändern Sie seine Baudrate auf 4800: Was
   decodiert er jetzt, und warum?

**4. Die Einstellungen wählen**

a) Zeichnen Sie `U` noch einmal mit 100 MS/s auf. Was passiert mit der Aufzeichnungsdauer? Sehen Sie
   noch das ganze Byte?
b) Jetzt mit 50 kS/s (falls die Software es erlaubt). Wie viele Abtastungen pro Bit? Ist der Decoder
   noch zufrieden? Wo liegt die Grenze (Abschnitt 2, Faustregel)?
c) Ohne Trigger (oder mit dem Trigger auf dem falschen Kanal): Was bekommen Sie?

**5. Pre-Trigger**

Stellen Sie die Abtastungen vor dem Trigger auf 0 und zeichnen Sie `U` auf. Dann auf 2.000. Was sehen
Sie in der zweiten Aufzeichnung, das der ersten fehlt? Wann wäre genau dieser Teil der wichtigste?

**6. Denkfragen**

a) Der Analysator zeigt eine saubere 1 auf einer Leitung, an der das Multimeter 2,1 V misst. Ist die
   Leitung in Ordnung? (B7: Welche Pegel garantiert ein 5-V-NMOS-Chip, welche braucht ein
   3,3-V-Eingang?)
b) Warum muss die Masse des Analysators vor allen seinen Eingängen angeschlossen werden?
c) Eine Aufzeichnung zeigt einen 4-ns-Puls auf `/RD`, den der Z80 nicht erzeugen kann. Nennen Sie
   zwei mögliche Ursachen (Abschnitt 2 und Abschnitt 5).
d) Warum kommen `/RD`, `/ROMEN`, ROMDIS und CLOCK auf die Kanäle 1-4 und nicht verteilt über die
   Leiste? (Abschnitt 6.)
e) Der Draht geht von Kanal 1 an die Reihe 3V3, und trotzdem liest jeder Kanal 0. Was prüfen Sie
   zuerst, als Zweites und als Drittes?
