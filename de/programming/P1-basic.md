# P1: BASIC - die Sprache im ROM

Jeder Rechner in diesem Kurs begrüßt Sie mit BASIC: einschalten, und wenige Sekunden später können Sie
ein Programm tippen. Diese Lektion lehrt das BASIC, das Sie in S1-S8 schon getippt haben, und benutzt es
dann für das **Beispielprogramm**, das P2 (C) und P3 (Assembler) noch einmal schreiben: den Bildschirm
viermal füllen und messen, wie lange es dauert. Am Ende von P3 können Sie alle drei vergleichen.

Antworten in `notes/P1.md`, Lösungen in `programming/answers.md`, Abschnitt P1.

## 1. Was BASIC ist

- **BASIC** („Beginner's All-purpose Symbolic Instruction Code") entstand **1964** am Dartmouth College,
  von John Kemeny und Thomas Kurtz, damit auch Studierende programmieren konnten, die keine
  Naturwissenschaftler waren.
- In den Heimcomputern der 80er saß es im **ROM**: keine Diskette nötig, kein Compiler, nichts zu
  installieren. Die meisten Rechner hatten ein BASIC von **Microsoft** (BASIC V2 im C64, Applesoft im
  Apple); das des Atari schrieb Shepardson Microsystems, das des CPC Locomotive Software, das des
  Spectrum Nine Tiles.
- BASIC wird **interpretiert**: Das Programm bleibt als Text (als Tokens) im Speicher, und der
  Interpreter liest und führt eine Anweisung nach der anderen aus, bei jedem Lauf aufs Neue. Leicht zu
  ändern und auszuprobieren - und langsam, wie Sie messen werden.

## 2. Zeilen, RUN und LIST

Eine Zeile mit einer **Nummer** vorne wird als Teil des Programms gespeichert; eine Zeile ohne läuft
sofort (*Direktmodus*):

```
PRINT 6*7                 läuft sofort: 42
10 PRINT "HELLO"          gespeichert als Zeile 10
20 GOTO 10                gespeichert als Zeile 20
LIST                      zeigt das Programm, sortiert nach Zeilennummer
RUN                       führt es aus (BREAK hält es an)
NEW                       löscht das Programm
```

Um eine Zeile zu ändern, tippen Sie sie mit derselben Nummer neu. Um sie zu löschen, tippen Sie nur die
Nummer. Nummern in Zehnerschritten lassen Platz für Zeilen dazwischen.

## 3. Die Sprache in zehn Wörtern

| Anweisung | Macht | Beispiel |
|---|---|---|
| `A=5` (`LET`) | speichert eine Zahl in einer Variablen | `S=PEEK(88)+256*PEEK(89)` |
| `PRINT` | zeigt Zahlen und Text | `PRINT "TIME ",T` |
| `INPUT` | fragt nach einer Zahl | `INPUT N` |
| `IF ... THEN` | führt den Rest der Zeile nur aus, wenn die Bedingung stimmt | `IF N>10 THEN PRINT "BIG"` |
| `GOTO` | springt zu einer Zeile | `GOTO 100` |
| `FOR ... NEXT` | zählt eine Variable von einem Start bis zu einem Ende | `FOR I=0 TO 959 ... NEXT I` |
| `GOSUB ... RETURN` | ruft ein Unterprogramm auf und kehrt zurück | `GOSUB 1000` |
| `REM` | eine Bemerkung, wird übergangen | `REM FILL THE SCREEN` |
| `PEEK(A)` | liest das Byte an Adresse A | `PEEK(20)` |
| `POKE A,V` | schreibt das Byte V an Adresse A | `POKE 712,70` |

Mehrere Anweisungen passen mit `:` dazwischen in eine Zeile. In Atari BASIC ist jede Zahl eine
Gleitkommazahl aus 6 Bytes, sogar ein Schleifenzähler; Text braucht vorher `DIM A$(20)`.

## 4. PEEK und POKE: BASIC fasst den Speicher an

`PEEK` und `POKE` sind die Tür von BASIC zur Maschine (B5): jede Adresse, jedes Byte. Das
Beispielprogramm benutzt vier Stellen im Speicher des Atari:

| Adresse | Was | |
|---|---|---|
| 88, 89 | SAVMSC: wo der Textbildschirm beginnt, niedriges Byte zuerst | `PEEK(88)+256*PEEK(89)` |
| 712 | COLOR4: die Rahmenfarbe (16 x Farbton + Helligkeit) | `POKE 712,70` |
| 19, 20 | die Uhr des Betriebssystems: 20 zählt bei jedem Bild hoch (50-mal pro Sekunde bei einem PAL-Atari), 19 zählt die Überläufe von 20 | `POKE 20,0:POKE 19,0` |
| Bildschirm + 0 ... 959 | die 40 x 24 Zeichen, als Bildschirmcodes (`A` = 33, B3) | `POKE S+I,33` |

Ein Takt der Uhr ist ein **Jiffy**: 1/50 s auf einem PAL-Rechner.

## 5. Das Beispielprogramm

`prog/fill.bas`:

```
10 REM FILL THE SCREEN 4 TIMES
20 S=PEEK(88)+256*PEEK(89)
30 POKE 20,0:POKE 19,0
40 FOR P=1 TO 4
50 POKE 712,P*16+6
60 FOR I=0 TO 959
70 POKE S+I,P+32
80 NEXT I
90 NEXT P
100 T=PEEK(19)*256+PEEK(20)
110 PRINT CHR$(125):PRINT T
```

Zeile 20 findet den Bildschirm, Zeile 30 stellt die Uhr auf 0. Vier Durchgänge (Zeile 40): Jeder bekommt
eine neue Rahmenfarbe (50) und schreibt seinen Buchstaben - A, B, C, D - in alle 960 Stellen des
Bildschirms (60-80). Dann wird die Uhr gelesen (100), der Bildschirm gelöscht (`CHR$(125)` ist das
Löschzeichen des Atari) und die Zeit ausgegeben: in Jiffies.

## 6. Ausprobieren

```sh
tools/machine.sh atari
```

Atari BASIC startet (`READY`). Tippen Sie das Programm Zeile für Zeile, `LIST`en Sie es, dann `RUN`.
Sehen Sie zu, wie sich der Bildschirm Buchstabe für Buchstabe füllt. Notieren Sie die Zahl am Ende.

Ohne Tippen: `tools/a8.sh bas prog/fill.bas 4500` tippt es ohne Fenster in einen Atari und speichert
den letzten Bildschirm als `sandbox/asm/fill.bas.png` (das dauert etwa 1,5 Minuten).

**Dasselbe auf dem C64** (`prog/fill64.bas`, starten mit `tools/machine.sh c64`): BASIC V2 hat kein
`PEEK(88)`: Der Bildschirm liegt immer bei 1024, und er hat 25 Zeilen, also 1000 Bytes. Der
Bildschirmcode von `A` ist 1, der Rahmen liegt bei 53280, und die Uhr ist die Variable `TI` (sie zählt
1/60 s, auf jedem C64).

```
10 REM FILL THE SCREEN 4 TIMES
20 S=1024
30 TI$="000000"
40 FOR P=1 TO 4
50 POKE 53280,P
60 FOR I=0 TO 999
70 POKE S+I,P
80 NEXT I
90 NEXT P
100 T=TI
110 PRINT CHR$(147);T
```

## Übungen

1. **Zählen.** Wie viele `POKE`s macht das Atari-Programm insgesamt? Aus Ihrer Zeit: Wie lange dauert ein
   Durchlauf der inneren Schleife (Zeilen 60-80) in Millisekunden?
2. **Zwei Bytes.** Warum liest Zeile 20 zwei Adressen und multipliziert eine mit 256? Was ergäbe
   `PEEK(88)+PEEK(89)`?
3. **Invers.** Vorhersagen, dann ausprobieren: Zeile 70 wird zu `70 POKE S+I,P+32+128`. Wie sehen die
   Buchstaben aus? (B3: Bit 7 eines Bildschirmcodes.)
4. **Schnelleres BASIC.** Ändern Sie das Programm auf zwei Arten, nacheinander, und messen Sie jede:
   a) die innere Schleife in einer Zeile: `60 FOR I=0 TO 959:POKE S+I,P+32:NEXT I` (70 und 80 löschen);
   b) zurück zum Original, dann `55 C=P+32` und `70 POKE S+I,C`.
   Was hilft mehr, und warum?
5. **Atari gegen C64.** Der Prozessor des C64 ist langsamer (0,98 MHz gegen 1,77 MHz), aber sein BASIC
   füllt den Bildschirm schneller. Rechnen Sie beide Zeiten in Sekunden um. Was könnte Atari BASIC so
   langsam machen?

## Fragen

- Was ist der Unterschied zwischen einer Zeile mit Nummer und einer ohne?
- Was bedeutet „interpretiert", und was kostet es?
- Was machen `PEEK` und `POKE`, und warum sind sie gefährlich?
- Warum misst das Programm die Zeit mit der Uhr des Betriebssystems und nicht mit einer Stoppuhr?
