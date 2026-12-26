# P3: Assembler und C - das Beispielprogramm von Hand, und was der Compiler daraus gemacht hat

B10 hat Ihnen die Befehle des 6502 beigebracht. Jetzt wird das Beispielprogramm aus P1 und P2 ein drittes
Mal geschrieben, in Assembler - und dann schauen Sie in die C-Version hinein: Welche Befehle hat cc65
erzeugt, warum ist sie langsamer als Ihre, und wie arbeiten C und Assembler zusammen? Am Ende vergleichen
Sie alle drei.

Antworten in `notes/P3.md`, Lösungen in `programming/answers.md`, Abschnitt P3. Setzt B10, P1 und P2 voraus.

## 1. Das Beispielprogramm in Assembler

`prog/fillasm.s` (die ganze Datei hat zu jeder Zeile einen Kommentar; hier ihr Kern):

```
start:  lda     #0              ; the clock to 0
        sta     RTCLOK+2
        sta     RTCLOK+1
        lda     #1
        sta     pass
next:   lda     pass            ; border colour: pass * 16 + 6
        asl
        asl
        asl
        asl
        ora     #6
        sta     COLOR4
        lda     pass            ; the screen code: pass + 32
        clc
        adc     #32
        jsr     fill
        inc     pass
        lda     pass
        cmp     #5
        bne     next
        ...                     ; read the clock, clear the screen, show the time in hex

fill:   ldx     SAVMSC          ; ptr = start of the screen
        stx     ptr
        ldx     SAVMSC+1
        stx     ptr+1
        ldx     #3              ; 3 whole pages of 256 bytes
        ldy     #0
page:   sta     (ptr),y
        iny
        bne     page            ; 256 times, until Y wraps round to 0
        inc     ptr+1
        dex
        bne     page
rest:   sta     (ptr),y         ; and the last 192 bytes: 960 = 3 x 256 + 192
        iny
        cpy     #192
        bne     rest
        rts
```

`* 16` sind vier Verschiebungen nach links (B3). Der 6502 hat keinen 16-Bit-Zähler, also zählt `fill` in
**Seiten** (Pages): Y läuft durch 256 Bytes, dann steigt das hohe Byte des Zeigers um eins. Drei Befehle
pro Byte: `STA`, `INY`, `BNE`.

```sh
tools/a8.sh build prog/fillasm.s        # 165 Bytes; Listing sandbox/asm/fillasm.lst
tools/a8.sh shot  prog/fillasm.s 200    # die Zeit, in Hex: sandbox/asm/fillasm.png
```

## 2. Zu schnell zum Messen

Das Ergebnis ist `0002`: zwei Jiffies, 1/25 s. Die Uhr zählt nur ganze Bilder, also kann 2 alles von
knapp über 1 bis knapp unter 3 bedeuten. Um etwas so Schnelles zu messen, macht man es viele Male: In
Übung 1 lassen Sie den Bildschirm 100-mal füllen.

## 3. Was der Compiler gemacht hat: `sandbox/asm/fill.c.s`

`tools/a8.sh build prog/fill.c` schreibt auch den Assembler von cc65, mit der C-Zeile über jedem Teil.
Die innere Schleife `for (i = 0; i < 960; ++i) screen[i] = p + 32;` wurde zu (gekürzt):

```
L0006:  ldy     #$03            ; i < 960?  the high byte of i ...
        lda     (c_sp),y
        cmp     #$03
        ...                     ; ... then the low byte, against $C0 (960 = $03C0)
        ldy     #$03            ; screen + i: a 16-bit addition
        jsr     ldaxysp         ;   (a call into cc65's library)
        ...
        sta     ptr1
        ...
        lda     (c_sp),y        ; p
        ldy     #$20
        jsr     incaxy          ; + 32 (another call)
        ldy     #$00
        sta     (ptr1),y        ; the one store that matters
        ldy     #$02            ; ++i
        ldx     #$00
        lda     #$01
        jsr     addeqysp        ; (and another)
        jmp     L0006
```

Etwa 30 Befehle und drei Unterprogrammaufrufe für jedes Byte, wo `fillasm.s` drei Befehle braucht. Die
Gründe:

- **Lokale Variablen liegen auf einem Stack im Speicher.** Der eigene Stack des 6502 hat nur 256 Bytes,
  also führt cc65 einen zweiten, `c_sp`, und erreicht jede lokale Variable darüber: `lda (c_sp),y`. Das
  ändert `-Cl` (P2, Übung 3): Statische lokale Variablen bekommen feste Adressen.
- **`i` hat 16 Bit**, und der 6502 arbeitet mit 8: Jeder Vergleich und jede Addition wird zweimal
  gemacht.
- **`p + 32` wird für jedes Byte neu ausgerechnet.** Der Compiler merkt nicht, dass es sich in der
  Schleife nie ändert. (P1, Übung 4b: BASIC auch nicht.)

cc65 ist ein einfacher Compiler: Er erzeugt korrekten Code, aber keinen schlauen. Große Compiler für
moderne Prozessoren tun viel mehr.

## 4. C und Assembler zusammen

Der übliche Weg: C für den Rahmen - die Logik, die Ausgabe - und Assembler nur dort, wo die Zeit
verbraucht wird. `prog/fillfn.s` ist die `fill`-Schleife als C-Funktion:

```
; void __fastcall__ fill(unsigned char code);
        .export _fill
        .importzp ptr1
_fill:  ldx     SAVMSC
        stx     ptr1
        ...                     ; the same loop as in fillasm.s, with cc65's ptr1
        rts
```

- **Der Name:** Cs `fill` heißt in Assembler `_fill`; `.export` macht ihn für den Linker sichtbar.
- **Das Argument:** Mit `__fastcall__` (Standard bei cc65) kommt das letzte Argument in **A** an (und in
  X das hohe Byte eines 16-Bit-Werts). Ein Byte, ein Register: nichts vom Stack zu holen.
- **`ptr1`** ist einer der Hilfszeiger von cc65 in der Zero Page: Eine Funktion darf ihn frei benutzen.

`prog/fillmix.c` deklariert sie mit `void __fastcall__ fill(unsigned char code);` und ruft
`fill(p + 32);` auf. Beide Dateien zusammen bauen:

```sh
tools/a8.sh shot prog/fillmix.c+prog/fillfn.s 300
```

## 5. Alle fünf im Vergleich

| Version | Jiffies (1/50 s) | Bytes |
|---|---|---|
| P1: Atari BASIC | 1686 | das Programm im Speicher von BASIC |
| P2: C (cc65 -O) | 28 | 3175 |
| P2: C mit `-Cl` | 14 | 3133 |
| P3: C + `fill` in Assembler | 2 | 3125 |
| P3: Assembler | 2 (100 Durchgänge: 47) | 165 |
| P2, Übung 4: C mit `memset` | 1 | 3209 |

Gemessen am 2026-12-10 im Emulator des Atari-Kits (PAL). Die meisten Bytes der C-Versionen sind `printf`
und der Startcode von cc65, nicht die Schleife.

## Übungen

1. **100-mal.** Kopieren Sie `prog/fillasm.s` nach `sandbox/fill100.s` und ändern Sie `cmp #5` in
   `cmp #101`: 100 Durchgänge. Messen Sie. Wie lange dauert ein Füllen? Und vier?
2. **Takte zählen.** `STA (zp),Y` braucht 6 Takte, `INY` 2, `BNE` 3, wenn es springt. Wie viele Takte
   sind 4 x 960 Bytes? Bei 1,77 MHz, wie viele Jiffies? Vergleichen Sie mit Übung 1. Warum ist der echte
   Atari langsamer als Ihre Summe? (Denken Sie daran, wer den Speicher sonst noch liest: ANTIC, S1.)
3. **Den Compiler lesen.** Öffnen Sie `sandbox/asm/fill.c.s` (nach `tools/a8.sh build prog/fill.c`).
   Finden Sie die Zeile `screen[i] = p + 32;`. Welche Bibliotheksroutinen ruft sie auf? Dann mit
   `CFLAGS=-Cl` bauen und vergleichen: Was ist verschwunden?
4. **`memset` schlägt Sie.** `memset` von cc65 (P2, Übung 4) braucht 1 Jiffy, `fill` 2. Sein Quelltext
   liegt im Kit: `src/cc65/libsrc/common/memset.s`. Finden Sie seine innere Schleife. Was macht sie pro
   Durchlauf, was `fill` nicht macht?
5. **Ihre Wahl.** Nehmen Sie eine eigene Programmidee - eine Schleife, die zeichnet, zählt oder füllt.
   Schreiben Sie sie zuerst in BASIC, dann entscheiden Sie: Welchen Teil würden Sie nach C verlegen,
   welchen nach Assembler, und warum?

## Fragen

- Warum ist Assembler schneller als die C-Version - was genau macht der Compiler mehr?
- Was bedeutet `__fastcall__`, und wo steht das Argument, wenn `fill` beginnt?
- Wann ist BASIC die richtige Wahl, wann C, wann Assembler?
- Warum benutzen die Projekte in diesem Kurs C mit etwas Assembler und nicht nur Assembler?
