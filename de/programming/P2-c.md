# P2: C - die Sprache der Kits

Jedes Kit in diesem Kurs baut einen C-Compiler, und die Projekte - FujiNet-Bibliotheken, Spiel-Clients,
die Netzwerktests - sind in C geschrieben. Diese Lektion schreibt das Beispielprogramm aus P1 noch
einmal in C, übersetzt es mit **cc65** aus dem Atari-Kit und misst es. Dann sehen Sie, was ein Compiler
gewinnt und wo er Bytes kostet.

Antworten in `notes/P2.md`, Lösungen in `programming/answers.md`, Abschnitt P2.

## 1. Was C ist

- **C** entstand um **1972** bei Bell Labs, von **Dennis Ritchie**, um damit das Betriebssystem Unix zu
  schreiben. Es ist klein, nah an der Maschine und läuft fast überall: Linux, der Kern von Windows, der
  ESP32 in einem FujiNet - alles C.
- C wird **übersetzt** (kompiliert): Bevor das Programm läuft, übersetzt ein Compiler alles in
  Maschinencode, einmal. Der Atari führt dann 6502-Code aus, genau als hätten Sie ihn in Assembler
  geschrieben (B10). Kein Interpreter liest Ihre Zeilen, während es läuft.
- **cc65** ist ein C-Compiler für 6502-Rechner (Atari, C64, Apple II, ...). Seine Teile: `cc65` (C nach
  Assembler), `ca65` (Assembler), `ld65` (Linker). `cl65` ruft alle drei auf.

## 2. Vom Text zum Programm

```
prog/fill.c --cc65--> Assembler --ca65--> Objektdatei --ld65--> fill.xex (+ Bibliothek von cc65)
```

```sh
tools/a8.sh build prog/fill.c          # -> sandbox/asm/fill.xex, und sandbox/asm/fill.c.s
tools/a8.sh shot  prog/fill.c 300      # ohne Fenster 300 Bilder lang laufen lassen: sandbox/asm/fill.png
tools/a8.sh win   prog/fill.c          # mit Fenster, angehalten bei main; im Monitor läuft es mit CONT weiter (B10)
```

`.xex` ist das Programmformat des Atari: DOS (oder der Emulator) lädt es und springt an seinen Anfang.
Die Assembler-Ausgabe des Compilers, `sandbox/asm/fill.c.s`, ist für P3.

## 3. C in fünf Minuten

```c
#include <stdio.h>               /* die Deklarationen von printf, putchar, ... holen */

int main(void)                   /* hier beginnt das Programm */
{
    unsigned char p;             /* jede Variable hat einen Typ, vor der Benutzung deklariert */
    unsigned int i;
    for (i = 0; i < 960; ++i) {  /* Start; Bedingung; Schritt */
        ...
    }
    return 0;
}
```

| Typ in cc65 | Größe | Bereich |
|---|---|---|
| `unsigned char` | 8 Bit, 1 Byte | 0 bis 255 |
| `unsigned int` | 16 Bit, 2 Bytes | 0 bis 65535 |
| `int` | 16 Bit | -32768 bis 32767 |
| `long` | 32 Bit | etwa ±2 Milliarden |

Auf Ihrem PC hat ein `int` 32 Bit; auf dem 6502 nimmt cc65 16. Der 6502 selbst kennt nur 8: Jede
16-Bit-Zahl kostet zwei Bytes und doppelte Arbeit (B10, Übung 5).

## 4. Zeiger: eine Adresse in einer Variablen

In BASIC schreiben Sie `POKE 712,70`. In C:

```c
*(unsigned char *)712 = 70;      /* das Byte an Adresse 712 wird 70 */
POKE(712, 70);                   /* dasselbe, als Makro aus <peekpoke.h> */
```

`(unsigned char *)712` sagt: 712 ist die Adresse eines Bytes. Der `*` davor heißt „das Byte dort". Eine
Variable kann so eine Adresse halten - ein **Zeiger** (Pointer):

```c
unsigned char *screen = *(unsigned char **)88;   /* die 2-Byte-Adresse, die bei 88/89 steht */
screen[5] = 33;                                  /* das Byte bei screen + 5 wird 33 (A) */
```

Zeile 1 ist P1s `S=PEEK(88)+256*PEEK(89)` in einem Zug: Der 6502 speichert Adressen mit dem niedrigen
Byte zuerst, und cc65 auch.

## 5. Das Beispielprogramm

`prog/fill.c`:

```c
#include <stdio.h>
#include <peekpoke.h>

int main(void)
{
    unsigned char *screen = *(unsigned char **)88;   /* SAVMSC: where the screen starts */
    unsigned char p;
    unsigned int i, t;

    POKE(20, 0); POKE(19, 0);                         /* the clock to 0 */
    for (p = 1; p <= 4; ++p) {
        POKE(712, p * 16 + 6);                        /* border colour */
        for (i = 0; i < 960; ++i)
            screen[i] = p + 32;                       /* screen code: A, B, C, D */
    }
    t = PEEK(19) * 256 + PEEK(20);
    putchar(125);                                     /* clear the screen */
    printf("%u\n", t);
    for (;;)
        ;
}
```

Zeile für Zeile dasselbe wie P1. Zwei Unterschiede: `i` ist ein `unsigned int`, weil 959 nicht in ein
Byte passt, und das Programm endet in einer Endlosschleife - sonst kehrte es zu DOS zurück, und der
Bildschirm wäre weg.

## 6. Ausprobieren

```sh
tools/a8.sh build prog/fill.c
tools/a8.sh shot prog/fill.c 300
```

Öffnen Sie `sandbox/asm/fill.png`: Die Zahl oben links ist die Zeit in Jiffies. `build` sagt Ihnen auch,
wie viele Bytes das Programm hat.

## Übungen

1. **Wie viel schneller?** Vergleichen Sie Ihre Zeit mit der aus P1. Wie viel mal schneller ist C? Wo
   ging die Zeit in BASIC hin?
2. **Ein Byte zu klein.** Vorhersagen, dann ausprobieren: Machen Sie `i` zu einem `unsigned char`
   (`unsigned char i;` und `unsigned int t;`). Was sagt der Compiler? Was macht das Programm? Und wie groß
   ist es jetzt - warum?
3. **Ein Schalter.** `CFLAGS=-Cl tools/a8.sh shot prog/fill.c 300` übersetzt mit `-Cl`: Lokale Variablen
   werden *statisch* (sie bekommen eine feste Adresse statt eines Platzes auf dem Stack von cc65).
   Messen Sie. P3 zeigt, warum es hilft.
4. **Die Bibliothek.** Ersetzen Sie die innere Schleife durch einen Aufruf:
   `memset(screen, p + 32, 960);` (mit `#include <string.h>`). Messen Sie. Wer hat `memset` geschrieben,
   und in welcher Sprache?
5. **Die Bytes.** Das Programm hat über 3000 Bytes. Welche Zeile zieht die meisten davon herein?
   Probieren Sie es: Ersetzen Sie `printf("%u\n", t);` durch etwas Kleineres, z. B. die Zahl selbst in
   den Bildschirm schreiben.

## Fragen

- Was macht ein Compiler, was ein Interpreter nicht macht, und wann arbeitet jeder von beiden?
- Was ist ein Zeiger? Schreiben Sie `POKE 712,70` auf zwei Arten in C.
- Warum hat ein `int` in cc65 16 Bit und auf Ihrem PC 32?
- Warum endet das C-Programm mit `for (;;);`?
