# Einheit 24: Ein Programm auf neun Maschinen - was portabel wirklich heißt

`core/main.c` aus `make new` der Kits sagt Hallo, und zwar auf einem Atari XL, einem C64, einem Apple II, einem CPC,
einem ZX Spectrum, einem Atari ST, einem QL, einem IBM PC/AT und einem Amiga. Quest of the Four und Retro Game Battle
funktionieren genauso: ein C-Kern, und pro Maschine eine dünne Maschinenschicht. Diese Einheit baut ein Programm für
alle neun und bricht dann absichtlich die Regeln für `core/`, um zu sehen, welcher Compiler ablehnt, welcher
Bildschirm kaputtgeht und welche Regel strenger ist, als sie sein müsste. Antworten kommen in `notes/24.md`.

**Wann:** nach Einheit 23 (sie benutzt dasselbe Projektmuster). Am besten sind alle neun Kits eingerichtet
(`tools/prepare.sh --setup`). Ein Kit, das nicht eingerichtet ist, zeigt beim Bauen `FAIL`: Machen Sie mit den
anderen weiter. Alles läuft in einem Terminal, in `sandbox/u24`. Eine Runde Shots dauert etwa sechs Minuten: der PC
allein etwa drei (er bootet FreeDOS mit 8 MHz), der ZX Spectrum eine Sekunde.

## Zwei Schichten

```
core/main.c                  das Programm: dieselbe Datei für jede Maschine
core/retro_platform.h        die Aufrufe, die es benutzen darf: rp_init, rp_clear, rp_print, rp_key, ...
platforms/<maschine>/
    platform.h               die Fakten der Maschine: RP_TITLE, RP_COLS, RP_KEY_NAME, ...
    platform.c               die Aufrufe, für diese Maschine geschrieben (ROM-Routinen, Bildschirmspeicher, BIOS)
    Makefile                 baut core/ + platform.c mit dem Kit dieser Maschine
```

Die Regeln für `core/` stehen oben in `retro_platform.h`. Sie müssen für sieben Compiler gelten: cc65 (Atari, C64,
Apple), SDCC (CPC), z88dk (ZX), Open Watcom (PC), GCC (ST, Amiga), vbcc (Amiga, optional)
und C68 (QL).

## Übung 1 - die Regeln lesen (nur lesen)

```sh
sed -n '/Rules for core/,/platform.h defines/p' ../retro-workbench/template/core/retro_platform.h
```

Schreiben Sie zu jeder Regel eine Maschine oder einen Compiler, den sie schützt, und vermuten Sie, was ohne sie
passieren würde. Welche Regeln betreffen den **Compiler**, welche den **Bildschirm**, welche den **Speicher**?

## Übung 2 - ein Projekt, neun Maschinen

```sh
mkdir -p sandbox/u24/nine/devkits && cd sandbox/u24/nine
for k in ../../../../development-kit-*; do ln -s ../$k devkits/; done
ls devkits
for k in devkits/*; do make -s -C $k new DIR=$PWD NAME=nine | grep -v "there already"; done
ls platforms
for m in $(ls platforms); do make -s -C platforms/$m && p=$(make -s -C platforms/$m program) && printf '%-12s %8s bytes  %s\n' $m $(wc -c < "$p") "${p#$PWD/}"; done
```

Warum kann eine einzige `for`-Schleife ein Projekt für neun Maschinen anlegen? (Einheit 23: Was haben alle neun Kits
gemeinsam?) Sortieren Sie die Maschinen nach Programmgröße. Warum ist das kleinste Programm unter 600 Bytes und das
des ST über 50 KB groß? Zwei der „Programme" sind viel größer als alle anderen: Was sind sie wirklich?

## Übung 3 - neun Bildschirme

```sh
cp core/main.c main.c.orig
for m in $(ls platforms); do echo "== $m"; make -s -C platforms/$m shot > /dev/null 2>&1; sed 's/ *$//; /^$/d' platforms/$m/build/shot.txt | head -4; done
```

Während es läuft (etwa sechs Minuten): Sagen Sie vorher, welche Zeilen sich zwischen den Maschinen unterscheiden
werden. Dann vergleichen Sie jeden Bildschirm mit dem des C64, so wie **Compare text screens** der Workbench:

```sh
clean() { sed 's/^ *//; s/ *$//; /^$/d' "$1" | grep -v -E "${2:-^$}"; }
for m in $(ls platforms); do echo "== $m"; diff <(clean platforms/c64/build/shot.txt '^HELLO FROM THE ') <(clean platforms/$m/build/shot.txt '^HELLO FROM THE ') && echo same; done
```

Welche Maschinen sind nicht „same", und welche Zeile unterscheidet sich? Finden Sie den Grund in ihrer
`platforms/<maschine>/platform.h`. Warum entfernt `clean` auch Leerzeichen am *Anfang* einer Zeile? (Schauen Sie sich
den Bildschirm des QL aus der ersten Schleife an.)

## Übung 4 - eine Compiler-Regel brechen

```sh
build_all() { for m in $(ls platforms); do if make -s -C platforms/$m > build-$m.log 2>&1; then printf '%s:ok ' $m; else printf '%s:FAIL ' $m; fi; done; echo; }
sed -i 's|    rp_init();|    rp_init();   // a C99 comment|' core/main.c
build_all
cp main.c.orig core/main.c
sed -i 's|    rp_print("\\nBYE.\\n");|    for (unsigned char i = 0; i < 3; i++)\n        rp_print("!");\n    rp_print("\\nBYE.\\n");|' core/main.c
grep -n "for (unsigned" core/main.c
build_all
grep -h -i -m2 error build-c64.log build-pc.log build-ql.log
cp main.c.orig core/main.c
```

Sagen Sie beide `build_all`-Zeilen vorher, bevor Sie sie ausführen. Die Regeln sagen „keine //-Kommentare": Was
haben die neun Compiler gesagt? Ist die Regel falsch, oder gibt es einen Grund, sie trotzdem zu behalten? Die
Deklaration im `for` ist C99: Welche Maschinen haben sie abgelehnt, und welche Compiler sind das? Drei Compiler, ein
Fehler: Welche Fehlermeldung hilft Ihnen am meisten (Einheit 22)?

## Übung 5 - eine Bildschirm-Regel brechen

```sh
sed -i 's|    rp_print("ON EVERY MACHINE.\\n\\n");|&\n    rp_print("THIS LINE HAS EXACTLY FORTY CHARACTERS!!\\n");\n    rp_print("Lower Case Here.\\n");|' core/main.c
grep -n "FORTY\|Lower" core/main.c
for m in zx-spectrum c64 atari-st; do make -s -C platforms/$m > /dev/null && make -s -C platforms/$m shot > /dev/null 2>&1; echo "== $m"; sed 's/ *$//' platforms/$m/build/shot.txt | sed -n '/FORTY/,/PRESS/p'; done
cp main.c.orig core/main.c
```

Drei Maschinen, drei verschiedene Ergebnisse für dieselben 40 Zeichen. Beschreiben Sie jedes. Der C64 und der ST haben
beide 40 Spalten (`RP_COLS`): Warum zeigt nur einer von beiden eine Leerzeile? Würde `clean` aus Übung 3 (und damit der
Vergleich der Workbench) diese Leerzeile bemerken? Kleinbuchstaben waren gegen die Regeln: Was haben die drei
Bildschirme gezeigt? Der Apple II+ (1979) hat überhaupt keine Kleinbuchstaben, der Apple IIe, den dieser Kurs
emuliert, schon. Was sagt Ihnen das darüber, woher solche Regeln kommen?

## Übung 6 - eine portable Korrektur

Eine naheliegende Korrektur für Übung 5 wäre: die lange Zeile ausgeben und nur dort ein `\n` anhängen, wo `RP_COLS`
nicht 40 ist. Warum ginge das auf dem ST schief? Hier ist eine Korrektur, die sich stattdessen an die Regel hält (keine
Zeile so breit wie der Bildschirm):

```sh
sed -i 's|    rp_print("ON EVERY MACHINE.\\n\\n");|&\n    if (RP_COLS > 40)\n        rp_print("THIS LINE HAS EXACTLY FORTY CHARACTERS!!\\n");\n    else\n        rp_print("A LINE FOR 40 COLUMNS OR LESS\\n");|' core/main.c
build_all
grep -h -i -m2 warning build-c64.log
for m in zx-spectrum c64 ql; do make -s -C platforms/$m shot > /dev/null 2>&1; echo "== $m"; sed 's/ *$//' platforms/$m/build/shot.txt | sed -n '/MACHINE/,/PRESS/p'; done
cp platforms/ql/build/shot.png ../ql.png
cd ../../..
```

Welche Maschinen bekommen die lange Zeile? cc65 warnt „Result of comparison is always false" und „Unreachable code":
Warum, und warum ist das eine gute Nachricht für ein Programm, das in eine kleine Maschine passen muss? Beim QL fehlt
im Text die Leerzeile nach „ON EVERY MACHINE.". Öffnen Sie `sandbox/u24/ql.png`: Fehlt sie auch auf dem Bildschirm?
Was sagt Ihnen das über `shot.txt` (Einheit 20)?

## Kontrollfragen

1. Was gehört in `core/`, was in `platforms/<maschine>/`? Nennen Sie aus dieser Einheit je ein Beispiel.
2. Nennen Sie die drei Compiler, die eine Deklaration im `for` ablehnen, und die Maschinen, für die sie bauen.
3. Warum sind die Bildschirm-Regeln strenger, als die breiteste Maschine es braucht?
4. `RP_COLS` ist eine Konstante aus `platform.h`. Warum kostet ein `if` darauf zur Laufzeit nichts?
5. Eine Regel, deren Bruch jeder getestete Compiler hinnimmt: streichen oder behalten? Nennen Sie für jede Seite einen
   Grund.
6. Welche Maschine würden Sie nach einer Änderung an `core/main.c` zuerst testen, und warum?

## Wenn Sie nicht weiterkommen

`../retro-workbench/template/core/retro_platform.h` (die Regeln), `../retro-workbench/platform/README.md` (woher die
Schicht kommt: Quest of the Four und Retro Game Battle), und `platforms/<maschine>/platform.c` jeder Maschine (wie
`rp_print` dort gemacht ist). Schreiben Sie auf, welche Maschine was getan hat: Diese Tabelle ist das Ergebnis dieser
Einheit.
