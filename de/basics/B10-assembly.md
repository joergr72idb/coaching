# B10: Assembler - Ihre ersten 6502-Programme, Schritt für Schritt im Debugger

In B5 haben Sie ein Programm **von Hand** ausgeführt: vier Befehle, eine Tabelle, ein Bleistift. Jetzt
macht es der Computer, und Sie schauen zu: Ein emulierter Atari XL führt Ihr Programm aus, hält beim
ersten Befehl an und lässt Sie Schritt für Schritt weitergehen - mit jedem Register und jedem Flag
sichtbar. Dann schreiben Sie auf den Bildschirm, bauen eine Schleife, rufen ein Unterprogramm auf und
addieren 16-Bit-Zahlen.

Alles läuft auf Ihrem eigenen PC: kein FujiNet, kein Netzwerk, nichts, was andere Projekte benutzen.

Antworten in `notes/B10.md`, Lösungen in `answers.md`, Abschnitt B10.

## 1. Die Werkzeuge

```
asm/first.s  --ca65 (Assembler)-->  sandbox/asm/first.xex   (eine Atari-Programmdatei)
                                    sandbox/asm/first.lst   (das Listing: Ihr Code + seine Bytes)
             --atari800 (Emulator, mit seinem Monitor = Debugger)-->  hält bei "start"
```

`tools/a8.sh` erledigt alles:

| Befehl | Was er tut |
|---|---|
| `tools/a8.sh build asm/first.s` | nur assemblieren; dann `sandbox/asm/first.lst` ansehen |
| `tools/a8.sh mon asm/first.s` | assemblieren, starten, bei `start` anhalten, den Monitor in diesem Terminal öffnen |
| `tools/a8.sh mon asm/hex.s puthex` | dasselbe, aber beim Label `puthex` anhalten (oder bei einer Hex-Adresse) |
| `tools/a8.sh win asm/first.s` | dasselbe mit einem Atari-Fenster, damit Sie den Bildschirm sehen |
| `tools/a8.sh shot asm/screen.s` | ohne Fenster starten und den Bildschirm als `sandbox/asm/screen.png` speichern |

(Das Atari-Entwicklungskit muss neben diesem Ordner liegen: `../development-kit-atari-xl-and-fujinet`.)

## 2. Der Monitor - die Befehle, die Sie brauchen

| Befehl | Bedeutung |
|---|---|
| `G` | **einen** Befehl ausführen (Einzelschritt) |
| `O` | einen `JSR` **überspringen**: das ganze Unterprogramm laufen lassen, danach anhalten |
| `CONT` | weiterlaufen (bis zum nächsten `BRK` oder Haltepunkt) |
| `SHOW` | die Register zeigen |
| `M 0600` | Speicher ab `$0600` zeigen (16 Bytes pro Zeile; Adressen sind hier immer hex) |
| `MS BC40` | dasselbe, mit den Bytes als Atari-Bildschirmzeichen |
| `STACK` | den Stapel zeigen |
| `BPC 2E10` | einen Haltepunkt setzen: anhalten, wenn das Programm `$2E10` erreicht |
| `HISTORY` | die letzten 64 ausgeführten Befehle |
| `HEX 200`, `DEC C8`, `BIN 9B` | Zahlen umwandeln (B1!) |
| `SHEX HELLO` | die Bildschirmcodes eines Textes |
| `QUIT` | den Emulator verlassen |

Ein Schritt zeigt eine Zeile:

```
 93 113 A=07 X=FF Y=FF S=FB P=--*----- PC=2E01: A9 FF     LDA #$FF
 |   |  Register ............... Flags    der NÄCHSTE Befehl: Adresse, Bytes, Mnemonic
 |   Takt innerhalb der Bildzeile (114 pro Zeile)
 Bildzeile, auf der der Fernseh-Strahl gerade ist
```

Die Flags `P` sind acht Buchstaben, ein `-`, wo das Flag 0 ist:

| N | V | * | B | D | I | Z | C |
|---|---|---|---|---|---|---|---|
| negativ: Bit 7 des Ergebnisses | Overflow: vorzeichenbehaftetes Ergebnis falsch | (immer 1) | Break | Dezimalmodus | Interrupts aus | Zero: Ergebnis war 0 | Carry |

## 3. Assemblersprache in fünf Minuten

```
label:  lda     #$05            ; comment
        sta     $0600
```

- Ein **Label** benennt eine Adresse. `start` ist dort, wo das Programm beginnt.
- Das **Mnemonic** (`lda`) ist der Befehl, drei Buchstaben.
- Der **Operand** sagt, womit. `#$05` = die Zahl 5 selbst ("unmittelbar", immediate);
  `$0600` = das Byte **an** Adresse `$0600`. Das `#` zu vergessen ist der häufigste Anfängerfehler.
- `;` beginnt einen Kommentar.

Die Befehle, die in dieser Lektion vorkommen (der 6502 hat 56):

| Gruppe | Befehle |
|---|---|
| laden / speichern | `LDA LDX LDY` (A, X, Y laden) - `STA STX STY` (speichern) |
| zwischen Registern kopieren | `TAX TXA TAY TYA` |
| zählen | `INX INY DEX DEY` (+1 / -1), `INC DEC` (Speicher +1 / -1) |
| rechnen | `ADC` (addieren mit Carry) - `SBC` (subtrahieren mit Borgen) - `CLC SEC` (Carry = 0 / 1) |
| Bits (B3) | `AND ORA EOR` - `ASL LSR` (links / rechts schieben) |
| vergleichen | `CMP CPX CPY` (subtrahieren, Flags setzen, nichts behalten) |
| verzweigen | `BEQ BNE` (Z = 1 / 0) - `BCS BCC` (C = 1 / 0) - `BMI BPL` (N = 1 / 0) |
| springen | `JMP` - `JSR` (ein Unterprogramm aufrufen) - `RTS` (zurückkehren) |
| Stapel | `PHA` (A ablegen) - `PLA` (A holen) |
| anhalten | `BRK` |

Adressierungsarten, die Ihnen begegnen: `#$05` unmittelbar, `$0600` absolut, `$0600,x` absolut + X,
`$58` Zero Page (die ersten 256 Bytes, schneller), `($58),y` indirekt: "die Adresse, die in
`$58`/`$59` steht, plus Y".

Immer `CLC` vor `ADC` und `SEC` vor `SBC`: Der 6502 kennt kein Addieren ohne Carry.

## Übung 1 - das B5-Programm, wirklich

```sh
cd ~/retro/coaching
tools/a8.sh build asm/first.s
less sandbox/asm/first.lst
tools/a8.sh mon asm/first.s
```

1. **Vorhersage:** Finden Sie im Listing die Bytes jedes Befehls. Vergleichen Sie mit B5, Abschnitt 5:
   dieselben Bytes?
2. Im Monitor: viermal `G`, dann `M 0600`. Füllen Sie Ihre B5-Tabelle noch einmal vom Bildschirm aus.
   War Ihre von Hand gemachte Tabelle richtig?
3. Die zweite Zahl in jeder Zeile zählt Takte. Wie viele Takte braucht jeder Befehl? Welcher ist am
   langsamsten, und woran könnte das liegen (wie viele Bytes liest oder schreibt die CPU dafür)?
4. `QUIT`, neu starten, und diesmal nur `CONT`. Wo hält es an, und warum dort?

## Übung 2 - was die Flags sagen

`tools/a8.sh mon asm/flags.s`, dann `G` nach `G`.

1. **Vorhersage vor jedem `ADC`/`SBC`:** Was wird A sein, und welche von N, V, Z, C werden gesetzt?
   Schreiben Sie es auf, dann Schritt.
2. `$FF + $01`: Welche Flags, und was bedeuten sie zusammen (B4, Abschnitt 2)?
3. `$7F + $01`: Ohne Vorzeichen ist 128 in Ordnung - warum ist V gesetzt? (B4, Abschnitt 3: lesen Sie
   es mit Vorzeichen.)
4. `5 - 7` mit `SEC` davor: A = ? Ist C danach gesetzt? (Beim 6502 heißt C nach `SBC` "es musste nicht
   geborgt werden".)
5. Schauen Sie sich die Flags in der Zeile `LDA #$05` an: V ist noch von einem früheren Befehl gesetzt.
   Welche Befehle ändern V, welche nicht? Was bedeutet das für ein Programm, das V später prüft?

## Übung 3 - eine Schleife

`tools/a8.sh mon asm/loop.s`

1. **Sagen Sie voraus**, was `M 0600` am Ende zeigen wird. Gehen Sie dann zwei Runden mit `G` durch und
   mit `CONT` bis zum Ende.
2. Wie oft springt `BNE` zurück? Nehmen Sie das Byte nach `D0` im Listing: `F7` ist ein **relativer**
   Sprung - als vorzeichenbehaftetes Byte (B4), wie weit zurück ist das?
3. Ändern Sie das Programm so, dass es `15, 14 ... 0` schreibt (herunterzählen mit `DEX`). Tipp: `BNE`
   prüft Z, und `DEX` setzt Z, wenn X 0 erreicht - vielleicht brauchen Sie `CPX` gar nicht.
4. **Fehlersuche:** Ändern Sie `cpx #16` in `cpx #0`. Vorhersage, dann starten und `M 0600` und
   `M 0700` ansehen. Wie viele Bytes wurden geschrieben, und warum?

## Übung 4 - auf dem Bildschirm

```sh
tools/a8.sh shot asm/screen.s
```

Öffnen Sie `sandbox/asm/screen.png`.

1. Ändern Sie die zwei Farben. Ein Atari-Farbbyte ist `Farbton × 16 + Helligkeit`: oberes Nibble =
   Farbton (0-15), unteres Nibble = Helligkeit (0-14, gerade Werte). Machen Sie den Rahmen grün
   (Farbton `C`).
2. Schreiben Sie Ihren eigenen Namen. Finden Sie die Bildschirmcodes mit dem Monitor:
   `tools/a8.sh mon asm/screen.s`, dann `SHEX IHRNAME`. Warum ist `A` auf dem Bildschirm `$21`, aber in
   ATASCII `$41`?
3. Halten Sie das Programm an, wenn der Text geschrieben ist: `tools/a8.sh mon asm/screen.s done`, dann
   `M 58`. Die ersten zwei Bytes sind SAVMSC: Wo liegt der Bildschirm im Speicher (Little-Endian, B3)?
   Sehen Sie ihn sich mit `MS` und dieser Adresse an. Finden Sie Ihren Text?
4. Was macht `jmp done` bei `done:`, und warum steht es da? (Was würde am Ende ohne es passieren?)

## Übung 5 - ein Unterprogramm und 16-Bit-Rechnen

```sh
tools/a8.sh shot asm/hex.s
```

1. **Sagen Sie** die vier Hex-Ziffern auf dem Bildschirm **voraus**, bevor Sie hinschauen:
   `$1987 + $0039` = ?
2. Ändern Sie die Zahlen auf `$00FF + $0001`. Welcher Befehl trägt die 1 ins obere Byte?
3. `tools/a8.sh mon asm/hex.s puthex` hält beim ersten Aufruf von `puthex`. Tippen Sie `STACK`. Finden
   Sie die Rücksprungadresse: welche zwei Bytes, in welcher Reihenfolge (B3)? Warum ist sie um eins
   kleiner als die Adresse des Befehls nach dem `JSR`?
4. Gehen Sie `puthex` für das erste Byte (`$19`) in Einzelschritten durch: Was ist A nach den vier
   `LSR`, und nach `AND #$0F`?
5. **Der versteckte Fehler:** Löschen Sie das erste `clc` und starten Sie neu. Ändert sich das Ergebnis?
   Schauen Sie sich die Flags bei `start` an (`SHOW`). Warum ist dieser Fehler gefährlich, obwohl "es
   funktioniert"?

## Übung 6 - Ihr eigenes Programm

Schreiben Sie `sandbox/asm/try/times10.s` (kopieren Sie `first.s` als Anfang): Es nimmt eine Zahl in A
und speichert A × 10 nach `$0600` - **ohne Multiplikationsbefehl** (der 6502 hat keinen).

Tipp (B3): `ASL` verdoppelt. `x × 10 = x × 8 + x × 2`.

Testen Sie mit 23: `M 0600` muss `E6` zeigen (`DEC E6` im Monitor = 230). Was passiert mit 30, und wie
könnten Sie es an den Flags erkennen?

## Kontrollfragen

1. Was ist der Unterschied zwischen `LDA #$10` und `LDA $10`?
2. Auf welche drei Flags schauen Sie am häufigsten, und was sagt jedes?
3. Was legt `JSR` auf den Stapel, und was macht `RTS` damit?
4. Warum müssen Sie vor `ADC` ein `CLC` machen - auch wenn "es ohne funktioniert hat"?

## Wenn Sie nicht weiterkommen

`HISTORY` zeigt, was wirklich gelaufen ist. "De Re Atari" und die Bücher zu Atari BASIC und
Betriebssystem in `../reference/atari/`, und die Befehlsliste auf
[6502.org](http://www.6502.org/tutorials/6502opcodes.html). Schreiben Sie die Zeile auf, die Sie
überrascht hat.
