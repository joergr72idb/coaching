# Lösungen zu den Grundlagen (B1-B11)

Erst versuchen, dann vergleichen. Wo es mehr als einen richtigen Weg gibt, ist einer gezeigt.

## B1 - Zahlensysteme

1. a) 15  b) 128  c) 255  d) 100  e) 65 (der Buchstabe `A` in ASCII, B3)
2. a) `0100 0000`  b) `0110 0100`  c) `0111 1111`  d) `1100 1000`  e) `1111 1111`
3. a) `C0`  b) `7F`  c) `1010 0101`  d) `0011 1100`
4. a) 255  b) 49152  c) 64442  d) 53280
5. a) `$1966`  b) `$7C3` (`$07C3` als 16 Bit)  c) `$17F0`  d) `$D020` - dasselbe wie 4d.
   `40 c=c+1:poke 53280,c and 15` ändert die Rahmenfarbe des C64 immer wieder: 53280 ist
   `$D020`, das Rahmenfarbregister des VIC-II (B5).
6. a) 2^16 = 65.536. Eine 8-Bit-CPU wie der 6502 oder der Z80 hat 16 Adressleitungen, also kann sie
   65.536 Bytes durchnummerieren = 64 × 1024 = 64 KB (B5).
   b) In Hex sind die Grenzen von Speicherbereichen runde Zahlen: `$C000`, `$D000`, `$E000` sind
   dezimal 49152, 53248, 57344. Bereiche sind Zweierpotenzen, und Hex zeigt sie direkt.
   c) `FFF` = 4095, `999` = 999. Jede Hex-Ziffer hat 16 Möglichkeiten statt 10.
   d) `1100 0000`. Eine Markierung muss in einem Strom von Bytes erkennbar sein. Die
   FujiBus-Rahmung (SLIP) garantiert, dass `C0` nie *innerhalb* eines Pakets vorkommt: Ein `C0` in
   den Daten wird durch zwei andere Bytes ersetzt. Also ist jedes `C0` eine Paketgrenze.

## B2 - Boolesche Algebra

1. a)

   | A | B | A ∧ ¬B |
   |---|---|---|
   | 0 | 0 | 0 |
   | 0 | 1 | 0 |
   | 1 | 0 | 1 |
   | 1 | 1 | 0 |

   b) 8 Zeilen (2^3); der Ausgang ist in genau einer Zeile 1, A = B = C = 1.
2. Beide Spalten sind 1, 1, 1, 0 für die Zeilen 00, 01, 10, 11.
3. a) ¬A = NAND(A, A)
   b) A ∧ B = NAND( NAND(A, B), NAND(A, B) )  - ein NAND, gefolgt von einem NOT
   c) A ∨ B = NAND( NAND(A, A), NAND(B, B) )  - nach De Morgan: ¬(¬A ∧ ¬B)
4. a) 8 Zeilen; ROMDIS_EN ist nur in der Zeile ROMSEL = A15 = A14 = 1 gleich 1.
   b) `$C000` = `1100 0000 0000 0000`, `$FFFF` = `1111 1111 1111 1111`: Im ganzen Bereich sind die
   zwei obersten Bits `11`. `$8000` = `1000 0000 0000 0000`: A14 = 0, also kein ROMDIS.
5. a)

   | /RD | /DRIVE | DRIVE | DIR | /OE | Puffer an? | Richtung |
   |---|---|---|---|---|---|---|
   | 1 | 1 | 0 | 0 | 0 | an | CPC → Platine (hört zu) |
   | 1 | 0 | 1 | 0 | 0 | an | CPC → Platine (hört zu) |
   | 0 | 1 | 0 | 0 | 1 | **aus** | - |
   | 0 | 0 | 1 | 1 | 0 | an | **Platine → CPC** |

   b) Zeile 4: Der CPC liest (`/RD = 0`) und die Platine will antworten (`/DRIVE = 0`). Nur dann
   treibt die Platine den Datenbus des CPC - genau richtig.
   c) In Zeile 3 liest der CPC von jemand anderem - RAM oder seinem eigenen ROM. Dieser Chip treibt
   den Datenbus. Würde unser Puffer ihn gleichzeitig treiben, würden zwei Ausgänge gegeneinander
   kämpfen ("Buskonflikt"): Die CPU liest Unsinn, und die Chips können heiß werden oder Schaden
   nehmen.
   d) Ein NOT: NOR(x, x) = ¬(x ∨ x) = ¬x.
6. a) `0000 1010`  b) `1100 1111`  c) `0011 0101`
   d) `& 0000 1111` behält das untere Nibble und löscht das obere; `^ 1111 1111` kippt alle Bits.

## B3 - Bits und Bytes

1. a) `$9B` = `1001 1011`: ja. `$41` = `0100 0001`: nein.
   b) `$9B`: Bit 0 ist 1, ungerade. `$40`: Bit 0 ist 0, gerade.
   c) `$C2` = `1100 0010`: Bits 7, 6 und 1 - Benutzername, Passwort, Clean Session.
2. a) `$1B`  b) `$C1`  c) `$61` = `a` - XOR mit `$20` schaltet zwischen Groß- und Kleinbuchstaben um.
   d) nur unteres Nibble: `$0F`; nur Bit 3: `$08`.
3. a) `$50`  b) `$0F`  c) `($09 & 3) << 8` = `$100` = 256; `| $2C` (44) = **300**.
4. a) Little-Endian `C3 07`, Big-Endian `07 C3`.
   b) `96 02` Little-Endian = `$0296`, die "magische Zahl" von ATR.
   c) Big-Endian (oberes Byte zuerst): `$0007` = 7 - das Topic `AtariXL` hat 7 Buchstaben.
5. a) `43 50 43`  b) `Hello`
   c) Ziffer: `c - '0'` (oder `c - 0x30`, oder `c & 0x0F`). Großbuchstabe: Bit 5 löschen, `c & 0xDF`.
   d) Keine neue Zeile: In ATASCII sind `$0D` und `$0A` Grafikzeichen, keine Zeilenenden. Der Atari
   zeigt zwei kleine Symbole und schreibt in derselben Zeile weiter.
6. a) `9602 8016` ganz am Anfang.
   b) Offset 16 = `0x10`, die zweite Zeile der Ausgabe.
   c) Maschinencode ergibt keine Wörter: Die rechte Spalte zeigt Punkte und zufällige Zeichen. Bei
   Offset 46096 (das DOS-2-Verzeichnis) erscheinen rechts die Dateinamen: `AUTORUN SYS`, `CONFIG  COM`, ...

## B4 - Rechnen

1. a) `0001 0000` (15 + 1 = 16)  b) `0111 1111` (85 + 42 = 127)
   c) 128 + 128 = 256: Es bleibt `0000 0000`, der Übertrag ist 1.
2. a) 260 - 256 = **4**  b) `$0001`  c) 3 - 5 = -2 → 256 - 2 = **254**
   d) 2^24 = 16.777.216 Bilder ÷ 50 = 335.544 s ÷ 86.400 = **3,88 Tage**.
   e) **416** Bilder = 8,32 s. (Ohne `& 0xFFFFFF` wäre das Ergebnis negativ - oder, als Zahl ohne
   Vorzeichen, etwa 4 Milliarden.)
3. a) -1 = `1111 1111` `$FF`; -2 = `1111 1110` `$FE`; -16 = `1111 0000` `$F0`;
   -128 = `1000 0000` `$80`.
   b) `$F6` = -10; `$80` = -128; `$7F` = +127.
   c) -3 = `1111 1101`; `0000 0111 + 1111 1101 = 1 0000 0100` → 8 Bit: `0000 0100` = 4.
   d) 256 Muster: 128 haben Bit 7 = 0 (0 bis 127 - die Null ist eins davon), 128 haben Bit 7 = 1
   (-1 bis -128). Die Null "verbraucht" einen Platz auf der positiven Seite.
4. | A | B | SUM | CARRY |
   |---|---|---|---|
   | 0 | 0 | 0 | 0 |
   | 0 | 1 | 1 | 0 |
   | 1 | 0 | 1 | 0 |
   | 1 | 1 | 0 | 1 |

   SUM = A XOR B, CARRY = A AND B.
5. a) 42 → `$42` = `0100 0010`; 1988 → `19 88` = `0001 1001 1000 1000`.
   b) Nein: Das untere Nibble `A` (10) ist keine Dezimalziffer.
   c) 2026.
6. Der Punktestand springt von 255 auf **0**. Vermeiden lässt sich das mit einem 16-Bit-Punktestand
   (zwei Bytes, Übertrag ins obere Byte), mit Anhalten bei 255, oder mit einer Prüfung vor dem
   Addieren.

## B5 - Wie ein Computer arbeitet

1. | PC | Opcode | Befehl | A | Carry | `$0600` |
   |---|---|---|---|---|---|
   | `$C000` | `A9` | `LDA #$05` | 5 | ? | ? |
   | `$C002` | `18` | `CLC` | 5 | 0 | ? |
   | `$C003` | `69` | `ADC #$03` | 8 | 0 | ? |
   | `$C005` | `8D` | `STA $0600` | 8 | 0 | **8** |

   8 Bytes gelesen: 2 + 1 + 2 + 3. (Die CPU *schreibt* am Ende außerdem ein Byte.)
2. Little-Endian: zuerst das untere Byte `00`, dann das obere Byte `06`.
3. a) `LDA #$0F` - `STA $D020`
   b) `$D020`, das Rahmenfarbregister des VIC-II: Der Rahmen bekommt Farbe 15 (hellgrau).
   c) `POKE 53280,...` - BASICs `POKE Adresse,Wert` macht dasselbe wie `STA`: ein Byte an eine Adresse
   schreiben.
4. a) `$D000` = `1101 0000 0000 0000`, `$DFFF` = `1101 1111 1111 1111`: Die obersten vier Leitungen
   A15-A12 sind im ganzen Bereich `1101`. Ein Dekoder muss nur diese vier prüfen.
   b) `$1000` = 4096 Adressen.
5. a) 1 / 4.000.000 s = 250 ns.
   b) Etwa **ein** Z80-Takt (255 ns ÷ 250 ns).
   c) 250 MHz → 4 ns pro Takt: etwa **63** Takte. In dieser Zeit muss der RP2350 die Adresse sehen,
      entscheiden, das ROM-Byte holen und den Bus treiben - in Software. Hardware mit einem Programm
      nachzuahmen braucht einen Chip, der um ein Vielfaches schneller ist als der nachgeahmte.
6. a) Der Videochip liest den Bildschirmspeicher (`$0400`...) für jedes Bild, das er zeichnet. Ändert
   man den Speicher, zeigt es das nächste Bild.
   b) Aus den Bytes im Bildschirmspeicher selbst: In der niedrigen Auflösung ist jedes Nibble eines
   Bytes die Farbe eines Blocks. Um eine Farbe zu ändern, schreibt das Programm die Bytes neu
   (Einheit 15).
   c) Code und Daten teilen sich denselben Speicher (die "Von-Neumann"-Bauweise). Nützlich: Lader,
   die ein Programm entpacken, schnelle Tricks, die einen Befehl abändern. Gefährlich: Ein Fehler,
   der an die falsche Adresse schreibt, kann das Programm selbst zerstören.

## B6 - Netzwerke

1. a) `curl` zeigt nur den Inhalt; `nc` zeigt die ganze Antwort: Statuszeile, Kopfzeilen, leere
   Zeile, Inhalt. `curl` spricht HTTP für Sie - mit `nc` sprechen Sie es selbst.
   b) `HTTP/1.0 200 OK`: Erfolg. `/nothing.txt` liefert `404 File not found`.
   c) Eine Zeile pro Anfrage: die Adresse des Clients, die Zeit, die Anfragezeile, der Statuscode.
   d) `curl` = `m4_http_get` (das M4 macht HTTP für den CPC); `nc` mit `printf` = der rohe
      TCP-Socket, bei dem das Programm die Anfrage selbst schreibt.
2. a) `0d 0a` = CR LF, das Zeilenende von HTTP (und der meisten Internetprotokolle).
   b) Nach dem ersten `0d 0a 0d 0a` - eine leere Zeile beendet den Kopf.
3. a) Ja, als `127.0.0.1:18080`: Nur Programme auf diesem Computer können sich verbinden. `0.0.0.0`
   heißt alle Netzwerkschnittstellen - auch andere Computer im Netz könnten sich verbinden.
   b) Die Zeile ist weg.
4. a) Jede Abfrage ist eine ganz neue HTTP-Anfrage: mehr Bytes, mehr Warten, und eine Richtung kommt
   erst mit der nächsten Abfrage an (Einheit 9 hat 70-300 ms gemessen). Es wurde gemacht, weil die
   Netzwerkerweiterungen von C64 und CPC aus BASIC heraus keinen TCP-Socket zuverlässig offen halten
   konnten.
   b) UDP wartet nie darauf, dass ein verlorenes Paket neu gesendet wird: Bei schnellen Spielen ist
   eine verlorene Aktualisierung besser als eine verspätete. Hier war TCP einfacher: wenig Daten, ein
   lokales Netz, das selten Pakete verliert, und TCP ist das, was die Retro-Netzwerkerweiterungen
   anbieten.
   c) 2^32 ≈ 4,3 Milliarden - weniger als die Geräte auf der Welt heute. Daher Router, die eine
   Adresse zwischen vielen Geräten teilen (NAT), und das neuere IPv6 mit 128-Bit-Adressen.

## B7 - Spannung und Logikpegel

1. a) 3,3 V / 10.000 Ω = 0,33 mA.
   b) R = 3 V / 0,010 A = **300 Ω** (der nächste Normwert: 330 Ω - etwas weniger Strom).
   c) 1,3 V / 0,010 A = 130 Ω (Normwert 150 Ω).
   d) 5 V × 0,15 A = 0,75 W.
2. a) 0,3 V = 0; 1,4 V = undefiniert; 2,6 V = 1; 4,9 V = 1.
   b) Ja: 2,4 V ≥ 2,0 V, Abstand 0,4 V. (Untere Seite: 0,4 V ≤ 0,8 V, Abstand 0,4 V.)
   c) Nein: 2,4 V liegt weit unter 3,5 V - die 1 des Z80 kann als 0 oder undefiniert gelesen werden.
   d) Ja: 2,62 V ≥ 2,0 V.
3. a) Der CPC ist an, während die Platine noch unversorgt ist (Toleranz nur "solange versorgt"); und
   die Pins, die überhaupt nicht 5 V tolerant sind (beim RP2350B GPIO 40-47).
   b) Seine Eingänge vertragen bis 5,5 V sogar ohne Versorgung, und seine Ausgänge sind dann aus
   (Ioff), also sieht der RP2350 die 5 V des CPC nie, egal, was zuerst eingeschaltet wird.
4. a) 3,3 V / 10 kΩ = 0,33 mA - kein Problem; der Ausgang kann mehrere mA aufnehmen.
   b) Zufallswerte (Störungen, oder was an Ladung übrig ist). Ein offenes `/DRIVE`, das nach low
   driftet, würde die Platine den Datenbus während des Lesens eines anderen treiben lassen -
   Buskonflikt (B2, Übung 5c).
5. Der Eingang eines Wandlers auf der 3,3-V-Seite braucht VIH 2,0 V, und das erfüllt das VOH min des
   NMOS-Z80 von 2,4 V. Ein mit 5 V versorgter Wandler (CMOS) bräuchte 0,7 × 5 V = 3,5 V - mehr, als der
   Z80 garantiert.

## B8 - Schaltpläne und Datenblätter

1. `+5V ── 300 Ω ── ▷| ── GND`: Der Strich der LED (Kathode, das kürzere Bein, die abgeflachte Seite
   des Gehäuses) zeigt zu GND.
2. a) Gegenüber von Pin 1 liegt Pin 14; gegenüber von Pin 3 liegt Pin 12 (in einem n-poligen DIP liegt
   gegenüber von p der Pin n + 1 - p). b) Pin 20 = VCC (oben rechts), Pin 10 = GND (unten links):
   diagonal gegenüberliegende Ecken.
3. a) Die Platine treibt von A (RP) nach B (CPC): `/OE = L`, `DIR = H`.
   b) `/OE = H`: Beide Seiten getrennt, egal, was DIR ist. `/OE` entscheidet.
   c) DIR = NOR(/RD, /DRIVE), /OE = NOR(/RD, DRIVE) - und Zeile 4 der Tabelle aus B2 (DIR = 1,
   /OE = 0) ist genau 3a.
4. a) 5 V zerstören ihn nicht (unter 6,5 V), liegen aber außerhalb des empfohlenen Bereichs, also
   gelten die Zeiten und Pegel des Datenblatts nicht mehr. Keine gute Idee. b) Absolute Maximalwerte:
   wo Schäden beginnen. Empfohlen: wo der Chip wie angegeben arbeitet. Dazwischen: kein Schaden, aber
   auch keine Garantie.
5. a) 5,5 V (empfohlene Eingangsspannung; 6,5 V absolutes Maximum). b) 2,0 V. c) ein paar
   Nanosekunden - je nach Hersteller etwa 6-7 ns maximal bei 3,3 V: prüfen Sie Ihr PDF. d) Ioff
   ("partial power-down"): Bei VCC = 0 sind die Ausgänge aus und durch die Eingänge fließt kein Strom
   - der Chip ist unversorgt sicher und harmlos. Deshalb übersteht die Platine beide Reihenfolgen
   beim Einschalten.
6. Ja, gleicher Netzname = gleiches Netz. An der Platine: Durchgangsprüfung zwischen den zwei Punkten,
   Strom aus (B9).

## B9 - Praxis

1. a) In die Buchse "V Ω" (COM für Schwarz). In der Buchse "A" ist das Messgerät fast ein Kurzschluss:
   Über einer Versorgung brennt seine Sicherung durch (oder Versorgung/Platine nehmen Schaden).
   b) Etwa 1,5-1,6 V; vertauscht dasselbe mit Minuszeichen - kein Schaden, das Messgerät zeigt nur die
   Richtung.
2. a) Innerhalb der aufgedruckten Toleranz (goldener Ring = 5 %, brauner = 1 %). b) Bei angestecktem
   Kabel würde der Piepser auch Wege durch die Schaltung finden - und der Prüfstrom des Messgeräts
   fließt in den Computer.
3. a) Etwa 5 V (4,75-5,25 V ist normal). b) Etwa 2,5 V: Das Messgerät mittelt eine schnelle
   Rechteckwelle, die die Hälfte der Zeit high ist. Um 2,5 V heißt "da ist ein Takt"; 0 V oder 5 V
   hieße, er hängt fest.
4. a) Mit 5 V, 1 kΩ und einer LED, an der etwa 2 V abfallen: (5 - 2) / 1000 = etwa 3 mA. b) U am
   Widerstand / 1 kΩ. c) Sie sollten auf ein paar Prozent übereinstimmen (Toleranz von Messgerät und
   Widerstand).
5. a) Frei: 3,3 V. An GND: 0 V. b) 0,33 mA. c) Der Widerstand begrenzt den Strom auf einen winzigen
   Wert - genau dafür ist ein Pull-up da: ein schwacher Standardwert, den jeder Treiber überstimmen
   kann.
6. a) Der Schaden wächst mit der Zeit (Wärme), und Ausstecken dauert eine Sekunde. Nachdenken kann
   Minuten dauern. b) Abschnitt 3 (unversorgte Eingänge): Messen Sie die Versorgung und die Signale
   auf der Platine, während der CPC an und die Platine noch aus ist - welche Pins sehen schon
   Spannung?

## B10 - Assembler

(Im Emulator geprüft. Takt- und Zeilennummern am Anfang jeder Monitorzeile können sich von Lauf zu
Lauf unterscheiden - das Programm startet zu einem etwas anderen Zeitpunkt.)

1. 1. Dieselben Bytes: `A9 05 18 69 03 8D 00 06`, dann `00` für `BRK`.
   2. A wird 5, 5, 8, 8; `$0600` = `08`.
   3. `LDA #`, `CLC`, `ADC #`: je 2 Takte; `STA $0600`: **4** - drei Bytes zu lesen (Opcode + zwei
      Adressbytes) und eins zu schreiben.
   4. Gleich nach dem `BRK` (PC = `$2E09`): Das Skript hat "bei BRK anhalten" eingeschaltet.
2. 1./2. `$FF + $01`: A = `$00`, **Z** und **C** gesetzt: Das Ergebnis ist 0 und ein Übertrag ging
      hinaus - 256 passt nicht in 8 Bit.
   3. A = `$80`, **N** und **V** gesetzt. Mit Vorzeichen: 127 + 1 = -128 - eine positive plus eine
      positive Zahl ergab eine negative. V sagt "das vorzeichenbehaftete Ergebnis ist falsch".
   4. A = `$FE` (-2); C ist **gelöscht**: Es musste geborgt werden (5 < 7). N ist gesetzt.
   5. Nur die Rechenbefehle (`ADC`, `SBC`), `BIT`, `CLV` und `PLP` ändern V; Ladebefehle und `SEC`
      nicht. Ein Flag behält seinen alten Wert bis zu einem Befehl, der es setzt - prüfen Sie ein Flag
      direkt nach dem Befehl, um den es Ihnen geht.
3. 1. `00 01 02 ... 0F`.
   2. 15-mal (16 Runden, in der letzten geht es geradeaus weiter). `F7` = -9: von `$2E0B` (der Adresse
      nach dem BNE) zurück nach `$2E02`, dem `TXA` bei `loop`.
   3. Zum Beispiel:

      ```
      start:  ldx     #15
      loop:   txa
              sta     $0600,x
              dex
              bpl     loop          ; until X goes below 0 (BNE would skip X = 0)
              brk
      ```

      (Der Kommentar: bis X unter 0 fällt - BNE würde X = 0 auslassen. Mit `BNE` hört die Schleife
      *vor* dem Schreiben bei X = 0 auf - ein klassischer Um-eins-daneben-Fehler.)
   4. 256 Bytes, `$0600-$06FF` = `00 ... FF`; `$0700` unverändert. X zählt bis `$FF`, `INX` läuft über
      auf `$00` (B4), erst dann ist X = 0 und `BNE` geht geradeaus weiter.
4. 1. Grüner Rahmen: `lda #$C4` (oder `$C6`, `$C8` ...) vor `sta COLOR4`.
   2. ATASCII `$20-$5F` sind die Bildschirmcodes `$00-$3F` (`$20` abziehen); der Zeichensatz von ANTIC
      ist anders geordnet als ATASCII.
   3. `M 58` beginnt mit `40 BC`: Der Bildschirm liegt bei `$BC40` (auf einem 64-KB-XL mit
      abgeschaltetem BASIC). `MS BC40` zeigt den Text.
   4. Eine Endlosschleife: Das Programm endet nie, also bleibt der Bildschirm, wie er ist. Ohne sie
      würde die CPU in die Bytes danach laufen - die Textdaten - und sie als Befehle ausführen.
5. 1. `19C0`.
   2. `0100`: Das `ADC num2+1` für die oberen Bytes addiert den Übertrag aus dem `ADC` der unteren
      Bytes.
   3. `STACK` zeigt `01FA: 20 2E` = `$2E20`, Little-Endian. `JSR` legt die Adresse seines eigenen
      letzten Bytes ab; `RTS` holt sie und addiert 1 - so macht es der 6502.
   4. Nach vier `LSR`: `$01`; nach `AND #$0F` (auf die vom Stapel geholte Kopie): `$09`.
   5. Keine Änderung - das Carry ist zufällig gelöscht, wenn das Programm startet (`SHOW` bei
      `start`: kein `C`). Der Fehler ist unsichtbar, bis das Programm von einer Stelle aus aufgerufen
      wird, die C gesetzt lässt; dann ist jedes Ergebnis um 1 zu groß. Fehler, die "funktionieren",
      sind die teuersten.
6. ```
   start:  lda     #23
           asl                     ; x2
           sta     $0601
           asl                     ; x4
           asl                     ; x8
           clc
           adc     $0601           ; x8 + x2
           sta     $0600
           brk
   ```

   Mit 30 ist das Ergebnis 300: A = `$2C` (300 - 256 = 44) und **C ist gesetzt** nach dem `ADC` - das
   Flag sagt Ihnen, dass das Ergebnis nicht gepasst hat. (Bei größeren Zahlen kann schon ein `ASL`
   eine 1 ins C hinausschieben.)

Kontrollfragen: 1. `#$10` lädt die Zahl 16; `$10` lädt das Byte an Adresse `$10`. 2. Z (war es null /
gleich), C (Übertrag, Überlauf ohne Vorzeichen, Borgen), N (Bit 7, negativ). 3. Die Rücksprungadresse
minus 1, zwei Bytes, das obere Byte zuerst abgelegt (so liegt sie Little-Endian im Speicher); `RTS`
holt sie, addiert 1 und springt dorthin. 4. `ADC` addiert immer C. Ist C von früherem Code übrig, ist
die Summe um 1 zu groß - manchmal.

## B11 - Der Logikanalysator

1. a) Die Zahlen Ihrer Firmware. Die aus dem Wiki (ursprünglicher Pico): mit 8 / 16 / 24 Kanälen bis
   zu 98.303 / 49.151 / 24.576 Abtastungen vor und 131.069 / 65.533 / 32.765 nach dem Trigger, bei
   bis zu 100 MS/s. Ein Pico 2 mit Release 6 sollte von beidem mehr bieten. b) Aufzeichnungsdauer =
   Abtastungen / Rate. Mit den 32.765 aus dem Wiki bei 100 MS/s: 327,65 µs; bei 1 MS/s: 32,8 ms.
2. a) 41,7 ns, 10 ns, 5 ns, 2,5 ns.
   b) 6, 25, 50 und 100 Abtastungen pro 250 ns.
   c) "Überhaupt" (mindestens 4 Abtastungen, Abschnitt 2): 100, 200 und 400 MS/s - bei 24 MS/s ist
      eine Lücke von 40 ns kürzer als eine Abtastung und kann verschwinden. Auf 10 % genau (± 4 ns):
      nur 400 MS/s (± 2,5 ns); 200 MS/s ergibt ± 5 ns = 12,5 %, 100 MS/s ± 10 ns = 25 %.
   d) 400 MS/s: **immer** - 3 ns sind mehr als eine Periode (2,5 ns), also fällt immer eine Abtastung
      zwischen die beiden Flanken. 200 MS/s: manchmal (in etwa 3 von 5 Fällen), 100 MS/s: etwa 3 von
      10, 24 MS/s: etwa 7 von 100. "Manchmal" heißt: Wiederholen Sie die Aufzeichnung, bevor Sie einer
      Reihenfolge glauben.
3. a) Ein Bit: 1 / 9600 s = 104,17 µs. Von der fallenden Flanke des Startbits bis zur steigenden des
      Stoppbits: Start + 8 Datenbits = 9 Bits = 937,5 µs (das letzte Datenbit von `U` ist 0, die
      Leitung steigt also erst beim Stoppbit). Das Rechtecksignal: eine Periode = 2 Bits = 208,3 µs,
      also **4800 Hz**.
   b) Innerhalb einer Abtastperiode (1 µs bei 1 MS/s) plus dem Baudratenfehler des Adapters (meist
      unter 1-2 %).
   c) `$41` = `%01000001`, das niedrigste Bit zuerst: 1,0,0,0,0,0,1,0. Die Leitung: Ruhe 1, Start 0,
      dann 1, 0, 0, 0, 0, 0, 1, 0, Stopp 1.
   d) Bei 4800 erwartet der Decoder doppelt so lange Bits. Er tastet an den falschen Stellen ab und
      zeigt falsche Zeichen oder einen Rahmenfehler (keine 1, wo er das Stoppbit erwartet). Eine
      falsche Baudrate ist die häufigste Ursache für Zeichensalat auf einer seriellen Leitung.
4. a) Der Speicher reicht 100-mal kürzer. Mit den 32.765 Abtastungen aus dem Wiki (24 Kanäle) sind
   das 327 µs - nicht einmal ein Drittel des Bytes. Mit 8 Kanälen (131.069 Abtastungen) passt es
   gerade (1,31 ms).
   b) 50 kS/s: 20 µs pro Abtastung, etwa 5 Abtastungen pro Bit - der Decoder funktioniert meist noch,
   aber jede Flanke ist nur auf ± 20 µs bekannt. Unter etwa 4 Abtastungen pro Bit (etwa 38 kS/s)
   wird das Decodieren unzuverlässig; bei 2 pro Bit scheitert es.
   c) Entweder zeichnet er sofort auf, was gerade auf der Leitung liegt (hier: eine ruhende 1), oder
   er wartet ewig auf eine Flanke, die nie kommt. Beides heißt "der Trigger ist falsch, nicht das
   Signal" - zuerst den Triggerkanal prüfen.
5. Mit Abtastungen vor dem Trigger sehen Sie die ruhende Leitung (1) vor dem Startbit. Am wichtigsten
   ist das, wenn Sie eine *Ursache* suchen: was kurz vor dem Fehler, dem Störpuls oder dem Absturz
   passiert ist.
6. a) Nicht in Ordnung: Der Z80 garantiert mindestens 2,4 V für eine 1 (B7). 2,1 V heißt, dass etwas
   die Leitung herunterzieht - ein zweiter Treiber, zu viel Last, oder niemand treibt sie überhaupt.
   Der Eingang des Analysators (Schalter auf 3V3: eine 1 ab etwa 1,9 V) liest noch 1, aber nur knapp; ein anderer Chip
   vielleicht nicht. Der Analysator kann das nicht zeigen - nur das Multimeter oder ein Oszilloskop.
   b) Ohne gemeinsame Masse werden die Eingänge gegen nichts Definiertes gemessen, und die 5-V-Signale
   suchen sich einen Rückweg zu ihrer Masse - durch die Eingänge und Schutzdioden des Analysators.
   c) Übersprechen auf einer langen Leitung neben einem belebten Signal, eine fehlende oder lange
   Masseleitung, eine langsame Flanke, die die Schwelle zweimal kreuzt, oder die Trigger- bzw.
   Rateneinstellung des Analysators selbst (eine Abtastung genau auf einer Flanke kann 0, 1, 0
   zeigen). Echte Störpulse gibt es auch - aber zuerst die Verkabelung prüfen.
   d) Jeder Weg durch einen Pegelwandler-Chip hat eine Verzögerung (ein paar ns). Vier Kanäle auf
   demselben Chip werden um etwa gleich viel verzögert, und die *Reihenfolge* ihrer Flanken bleibt
   richtig. Verteilt auf verschiedene Chips, könnte der Analysator ein paar ns Unterschied zeigen, die
   es in der Schaltung nicht gibt - genau in der Größe dessen, was Stufe 5 messen will.
   e) 1. Der Spannungsschalter: Auf L (EXT), ohne etwas an VREF, liest jeder Kanal 0 - auf C (3V3)
   stellen. 2. Der Pin: Steckt der Draht in Reihe `1` der Leiste (nicht an den eigenen Pins des
   Pico), und das andere Ende in Reihe 3V3? 3. Die Software: der richtige Kanal und ein Trigger, der
   auslösen kann (ein "steigender" Trigger auf einer Leitung, die nie high wird, wartet ewig).
