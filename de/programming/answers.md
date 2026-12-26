# Lösungen zum Programmieren (P1-P3)

Erst versuchen, dann vergleichen. Alle Zeiten wurden am 2026-12-10 im Emulator des Atari-Kits gemessen
(ein 800XL, PAL: 50 Jiffies pro Sekunde) und in VICE aus dem C64-Kit.

## P1 - BASIC

1. 4 x 960 = 3840 `POKE`s in den Bildschirm (dazu 4 für den Rahmen und 2 für die Uhr). 1686 Jiffies =
   33,7 s; 33,7 s / 3840 = etwa **8,8 ms** pro Durchlauf der inneren Schleife - für `NEXT`, eine Addition,
   ein `POKE` und noch eine Addition. In dieser Zeit läuft der 6502 etwa 15.000 Takte: mehrere tausend
   Befehle.
2. Eine Adresse hat 16 Bit, ein Byte nur 8: Die Adresse steht in zwei Bytes, das **niedrige Byte zuerst**
   (bei 88), das hohe danach (bei 89). Mit BASIC im Atari: 64 + 156 x 256 = **40000** (`$9C40`).
   `PEEK(88)+PEEK(89)` = 220: eine Adresse in der Zero Page - das Programm würde die Variablen des
   Betriebssystems überschreiben und abstürzen.
3. Inverse Buchstaben: Bit 7 eines Bildschirmcodes (+128) heißt „invertiert darstellen" (B3). Helle
   Buchstaben auf dunklem Grund werden zu dunklen Buchstaben in hellen Kästchen.
4. a) Die Schleife in einer Zeile: **1648** Jiffies, etwa 2 % schneller. b) `C=P+32` vor der Schleife:
   **1491**, etwa 12 % schneller. b) hilft mehr: Das Original rechnet `P+32` 3840-mal, und in Atari BASIC
   ist jede Addition eine Gleitkomma-Addition in BCD (6 Bytes) über die langsamen Rechenroutinen des
   Betriebssystems. a) spart BASIC nur den Schritt von einer Zeile zur nächsten.
5. Atari: 1686 / 50 = **33,7 s**. C64: 1291 / 60 = **21,5 s** - für 4000 `POKE`s, nicht 3840. Gründe für
   die Langsamkeit des Atari: Atari BASIC rechnet alles in BCD-Gleitkomma über die Rechenroutinen des
   Betriebssystems, die langsam sind; und ANTIC nimmt der CPU einen Teil ihrer Zeit, um den Bildschirm zu
   holen (S1), sodass die 1,77 MHz nicht alle beim Programm ankommen. Der C64 verliert viel weniger an
   seinen VIC-II.

## P2 - C

1. 1686 / 28 = etwa **60-mal** schneller. In BASIC hieß jedes `POKE S+I,P+32`: die Tokens lesen, S, I und
   P nachschlagen, zwei Gleitkomma-Additionen, das Ergebnis in eine Ganzzahl umwandeln, und erst dann das
   Schreiben. In C war all das einmal entschieden, vom Compiler.
2. cc65 warnt: **„Result of comparison is always true"**: Ein `unsigned char` kann 960 nie erreichen,
   also wird `i < 960` nie falsch. `i` läuft 0 ... 255, springt auf 0 zurück und beginnt von vorn: Das
   Programm füllt die ersten 256 Bytes des Bildschirms für immer mit `A`, mit dem Rahmen von Durchgang 1,
   und gibt nie eine Zeit aus. Das Programm schrumpft auf **620 Bytes**: Der Compiler weiß, dass nach der
   Endlosschleife nichts mehr laufen kann, und lässt `printf` weg.
3. **14** Jiffies, doppelt so schnell. Ohne `-Cl` geht jeder Zugriff auf `i`, `p` oder `screen` über den
   Software-Stack von cc65; mit `-Cl` liegen sie an festen Adressen (P3, Abschnitt 3).
4. **1** Jiffy. `memset` kommt aus der Bibliothek von cc65: von den Entwicklern von cc65 in
   **Assembler** geschrieben, und sorgfältig (P3, Übung 4).
5. `printf`. Ohne es - z. B. `POKE(1536, t);` statt der `printf`-Zeile, die Zeit steht dann an Adresse
   1536 - hat das Programm **1182 Bytes** statt 3175: `printf` bringt 2 KB Code mit, um `%u` und
   Verwandte zu verstehen. Eine Routine, die die Ziffern selbst in den Bildschirmspeicher schreibt,
   kostet ein paar Dutzend Bytes.

## P3 - Assembler und C

1. 100 Durchgänge: `002F` = **47 Jiffies**: 0,47 pro Füllen, etwa **1,9** für vier. Die `0002` aus
   Abschnitt 2 stimmten, aber nur, weil die Uhr zufällig zweimal tickte.
2. Pro Byte 6 + 2 + 3 = 11 Takte; 4 x 960 x 11 = **42.240** Takte (die letzten 192 jedes Füllens
   brauchen je 2 mehr für `CPY`, etwa 1500 mehr). Bei 1,77 MHz (PAL: 1.773.447 Hz) sind das 0,024 s =
   **1,2 Jiffies**. Gemessen: 1,9. Der Unterschied ist **ANTIC**: Um den Textbildschirm zu zeichnen,
   liest er Bildschirmspeicher, Zeichensatz und Display List über denselben Bus, und der 6502 muss
   warten - in diesem Modus etwa ein Drittel aller Takte.
3. Die Zeile ruft `ldaxysp` auf (einen 16-Bit-Wert vom Stack von cc65 laden), `incaxy` (Y addieren: das
   + 32) und für `++i` `addeqysp` (zu einem Wert auf dem Stack addieren). Mit `-Cl` liegen die Variablen
   an festen Adressen (`M0001` bis `M0003`): `ldaxysp` und `addeqysp` sind weg, `++i` wird zu
   `inc M0003`; nur `incaxy` bleibt.
4. `memset` teilt den Bereich in zwei Hälften und füllt beide gleichzeitig mit zwei Zeigern (`ptr1`,
   `ptr2`), und seine Schleife ist ausgerollt: pro Durchlauf `STA (ptr1),Y`, `STA (ptr2),Y`, `INY`,
   zweimal, dann ein `BNE`. Das sind vier Bytes pro `BNE` statt einem: pro Byte etwa 8 Takte statt 11,
   und die Seiten werden nur halb so oft gezählt.
5. Offen. Eine gute Antwort: die Logik und die Ausgabe in BASIC oder C, und nur die innere Schleife - der
   Teil, der tausende Male läuft - in Assembler. So sind die Projekte in diesem Kurs gebaut.
