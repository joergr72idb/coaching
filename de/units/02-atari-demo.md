# Einheit 2: Die Atari-Demo - Display List, DLI, VBI, POKEY

Die Demo im Atari-Kit: ein Regenbogen-Logo, Rasterbalken, ein feiner Scroller, eine vierstimmige
POKEY-Melodie und die Temperatur in Celle, die sich der Atari selbst über FujiNet holt. Einheit 1 hat
gezeigt, wie man das ohne Bildschirm *sieht*; in dieser Einheit geht es darum, wie es *funktioniert*.

Code: `../development-kit-atari-xl-and-fujinet/samples/demo.c` (130 Zeilen: Netzwerk + Texte) und
`samples/demo.s` (520 Zeilen: alles, was sich bewegt). Antworten kommen nach `notes/02.md`.

## Die Idee: C bereitet vor, die Interrupts spielen

```
main() in demo.c                         einmal, am Anfang
  fetch_temperature()   N1:HTTPS + JSON über FujiNet  -> "3.4"
  füllt logo[], panel[], scroll_buf[]    (Bildschirmcodes, nicht ASCII)
  demo_start()          in demo.s: Display List, DLI-Vektor, VBI, POKEY an
  for (;;) ;            und dann: nichts. Die CPU wartet nur.

jedes Bild (50 pro Sekunde, PAL)
  ANTIC liest die Display List           -> welche Art von Zeile wohin kommt
  VBI (vertical blank)  scrollen, die Farbtabellen zeichnen, einen Schritt Musik spielen
  DLI A, DLI B          eine Farbe pro Bildzeile schreiben, im Takt mit dem Strahl
```

Das Hauptprogramm endet in einer Endlosschleife. **Alles, was Sie sich bewegen sehen, passiert in
Interrupts.** Das ist das klassische Muster einer Atari-Demo, und es funktioniert genauso wie 1983.

## Teil 1: die Display List (das Programm von ANTIC)

ANTIC, der Videochip des Atari, hat keinen festen Bildschirm. Er führt ein kleines Programm aus, die
**Display List**, die Zeile für Zeile sagt, was zu zeigen ist. Aus `demo.s`:

```
dlist:  .byte   $70,$70,$F0             ; 24 blank lines, DLI A on the last one
        .byte   $47                     ; mode 7 + LMS
        .word   _logo
        .byte   $07
        .byte   $70,$70,$70,$70,$70     ; 40 lines for the bars
        .byte   $42                     ; mode 2 + LMS
        .word   _panel
        .byte   $02,$02,$02,$02,$02,$02,$82     ; last panel line: DLI B
        .byte   $70,$70,$70,$70
        .byte   $57                     ; mode 7 + LMS + HSCROL
dl_scr: .word   _scroll_buf             ; the VBI moves this along the text
        .byte   $70
        .byte   $41                     ; jump and wait for vertical blank
        .word   dlist
```

(Die Kommentare im Code: 24 leere Zeilen mit DLI A in der letzten; 40 Zeilen für die Balken; letzte
Panelzeile mit DLI B; der VBI schiebt dies den Text entlang; springen und auf die vertikale
Austastlücke warten.)

So lesen Sie ein Byte:

| Bits | Bedeutung |
|---|---|
| untere 4 Bits | der Modus: `0` = leere Zeilen, `2` = Text mit 40 Spalten (8 Bildzeilen), `7` = großer Text (16 Bildzeilen) |
| bei Modus 0: Bits 4-6 | wie viele leere Zeilen minus 1: `$70` = 8 leere Zeilen |
| `$40` (Bit 6) | **LMS**: "load memory scan" - die nächsten zwei Bytes sind die Adresse der Daten dieser Zeile |
| `$10` (Bit 4) | **HSCROL**: diese Zeile lässt sich mit dem Register `HSCROL` seitlich verschieben |
| `$80` (Bit 7) | **DLI**: am Ende dieser Zeile die CPU unterbrechen |
| `$41` | zum Anfang zurückspringen und auf das nächste Bild warten |

## Übung 1 - die Bildzeilen zählen (Papier)

1. Entschlüsseln Sie jedes Byte oben in "wie viele Bildzeilen, welcher Modus". Zählen Sie sie
   zusammen. Der Kommentar oben in `demo.s` sagt 24 + 32 + 40 + 64 + 32 + 16 + 8. Kommen Sie auf
   dasselbe?
2. `$F0` = `$80 + $70`. Welche zwei Dinge sagt es?
3. `demo.s` legt `LINES_A = 72` und `LINES_B = 48` fest. DLI A feuert am Ende der 24 leeren Zeilen und
   färbt jede Zeile, bis das Panel beginnt. Welche Zeilen sind diese 72? Dasselbe für die 48 von DLI B.

## Teil 2: DLI und WSYNC - Wettlauf mit dem Strahl

Ein Display-List-Interrupt (DLI) läuft, während der Elektronenstrahl des Fernsehers den Bildschirm
zeichnet. `dli_a` schreibt **eine Farbe pro Bildzeile**:

```
@line:  ldy     pf,x            ; this line's logo colour
        lda     bk,x            ; this line's background colour
        sta     WSYNC           ; wait until the beam reaches the end of the line
        sta     COLBK
        sty     COLPF0
        inx
        cpx     #LINES_A
        bne     @line
```

(Die Kommentare: die Logofarbe dieser Zeile; die Hintergrundfarbe dieser Zeile; warten, bis der Strahl
das Ende der Zeile erreicht.)

`WSYNC` ($D40A) ist eine besondere Adresse: Schreibt man *irgendetwas* dorthin, hält die CPU an, bis die
aktuelle Bildzeile endet. So geschehen die zwei Farbschreibvorgänge in der kurzen Lücke am linken Rand,
bevor die nächste Zeile gezeichnet wird. Das ergibt saubere waagerechte Farbstreifen: die Rasterbalken
und das Regenbogen-Logo.

## Übung 2 - vorhersagen, dann ausprobieren

1. **Vorhersage:** Was würden Sie ohne `sta WSYNC` sehen? (Tipp: Die Schleife läuft viel schneller, als
   der Strahl eine Zeile zeichnet.)
2. **Probieren Sie es** im Kit aus (eine echte Änderung, die danach rückgängig gemacht wird):

   ```sh
   cd ~/retro/development-kit-atari-xl-and-fujinet
   # in samples/demo.s, in dli_a, put a ';' before the first "sta WSYNC" in @line
   make build/demo.xex
   make shot XEX=build/demo.xex FRAMES=300 NETSIO_PORT=9996 WEB_PORT=8002
   ```

   (Der Kommentar: in `samples/demo.s`, in `dli_a`, ein `;` vor das erste `sta WSYNC` in `@line`
   setzen.) Schauen Sie sich `build/shot.png` an. Lag Ihre Vorhersage richtig? Machen Sie die Änderung
   dann rückgängig: `git restore samples/demo.s` und wieder `make build/demo.xex`. `git status` muss
   sauber sein.

   (Ports 9996/8002 wie in Einheit 1: Die laufende BBS hat die Standardports.)

## Teil 3: der VBI - einmal pro Bild

Der Vertical-Blank-Interrupt läuft, wenn der Strahl nach oben zurückkehrt. `vbi` tut vier Dinge:

```
vbi:    lda #<dli_a / sta VDSLST ...   ; next frame starts with DLI A again
        lda #0 / sta ATRACT            ; no colour cycling after 9 minutes
        inc frame
        jsr scroll                     ; move the scroller
        jsr bars                       ; draw the colour tables bk/pf for the next frame
        jsr music                      ; one step of the POKEY tune
        jmp XITVBV
```

(Die Kommentare: das nächste Bild beginnt wieder mit DLI A; kein Farbwechsel nach 9 Minuten; den
Scroller bewegen; die Farbtabellen bk/pf für das nächste Bild zeichnen; ein Schritt der POKEY-Melodie.)

Der **Scroller** benutzt zwei Tricks zusammen:

- `HSCROL` verschiebt die Zeile um 0-15 Farbtakte. Jedes Bild geht es um 2 herunter - ein weiches
  Gleiten.
- Wenn es 0 unterschreitet, holt `and #15` es zurück in 0-15 (bei Zweierschritten: von -2 auf 14), und die **LMS-Adresse** in der Display List
  (`dl_scr`) rückt um ein Zeichen in `scroll_buf` weiter. Die Display List wird geändert, während sie
  läuft.

Ein Zeichen in Modus 7 ist 16 Farbtakte breit, also bewegen 8 Bilder den Text um ein Zeichen.

## Übung 3 - den Scroller lesen

1. Wie schnell ist der Scroller in Zeichen pro Sekunde (PAL, 50 Bilder/s)?
2. Warum setzt DLI A an seinem Ende `VDSLST` auf `dli_b`, und der VBI setzt es auf `dli_a` zurück? Was
   würde passieren, wenn der VBI das nicht täte?
3. **Ändern Sie die Geschwindigkeit:** In `scroll:` wird `sbc #2` zu `sbc #1`. Sagen Sie die neue
   Geschwindigkeit voraus, bauen Sie, nehmen Sie zwei Bilder im Abstand von 1 s aus dem AVI (Einheit 1,
   Übung 2) und messen Sie, wie weit sich der Text bewegt hat. Dann `git restore samples/demo.s`.

## Teil 4: POKEY im VBI

Die Musik läuft mit 50 Schritten pro Sekunde in `music:`. POKEY hat vier Stimmen; jede hat ein
Frequenzregister `AUDFn` und ein Steuerregister `AUDCn` (obere 4 Bits: Verzerrung, untere 4:
Lautstärke). Die Melodie sind Daten: Muster aus Noten, eine Basslinie, eine Schlagzeugart (Kick,
Snare, Hi-Hat) pro Sechzehntelschritt.

## Übung 4 - finden Sie es im Code

Suchen Sie in `demo.s` nach `music:`. Finden Sie:

1. Wo das Tempo festgelegt wird: Wie viele Bilder pro Sechzehntelschritt? (Schauen Sie auf `tick`.)
   Wie viele Sechzehntelschritte pro Sekunde ergibt das?
2. Welche Stimme spielt das Schlagzeug? Eine Kick schreibt `$A0` in die oberen Bits von `AUDC4`, eine
   Snare `$80`. Welches ist ein reiner Ton und welches Rauschen?

Sie müssen nicht jede Zeile verstehen. Schreiben Sie auf, was Sie gefunden haben, und eine Frage, die
Sie noch haben.

## Kontrollfragen

1. Warum endet `main()` in `for (;;) ;`, und warum ist das kein "Hänger"?
2. Was tut die CPU zwischen dem Ende von DLI B und dem nächsten VBI?
3. Die Demo holt die Temperatur *vor* `demo_start()`. Warum wäre ein Netzwerkaufruf im VBI eine
   schlechte Idee? (Denken Sie daran: Wie lange darf ein VBI dauern?)
4. Erklären Sie einem Freund aus dem Atari-Club die Display List in zwei Sätzen.

## Wenn Sie nicht weiterkommen

**De Re Atari** (deutsche Ausgabe, in `../reference/atari/`) erklärt jeden Teil: ANTIC und die Display
List ab Seite 12, Display-List-Interrupts 48, Scrollen 60, Sound 134, den VBI 164. Suchen Sie mit
`../reference/_tools/find.sh "display list" atari`. Schreiben Sie dann die Zeile auf, bei der es
aufgehört hat, Sinn zu ergeben.
