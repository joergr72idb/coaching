# Einheit 23: Die Workbench als Kursumgebung - jeder Knopf ist ein Befehl

Die Retro Workbench bringt Code, Maschinen und Bildschirme in ein VS-Code-Fenster: Build, Run, Shot,
Verify, die Bildschirme nebeneinander, „same text" oder „differs" unter jedem. Das sieht nach Zauberei aus,
ist es aber nicht. Jeder Knopf führt einen Befehl aus, den ein Kit schon hat, und die `retrokit.json` jedes
Kits sagt, welchen. Diese Einheit baut ein Workbench-Projekt von Hand im Terminal: zwei Maschinen, ein
Programm, eine Referenz zum Vergleichen. Dann öffnet sie denselben Ordner in der Workbench. Danach können Sie
die Workbench als Ihre Kursumgebung benutzen *und* wissen, was sie tut, wenn sie „differs" sagt. Antworten
kommen in `notes/23.md`.

**Wann:** nach den Einheiten 1 und 18. Sie brauchen das C64- und das Atari-XL-Kit eingerichtet
(`tools/prepare.sh --setup`). Übung 7 braucht VS Code mit der Workbench (`tools/prepare.sh --workbench`).
Alles andere läuft in einem Terminal, in `sandbox/u23`.

## Warum im Kurs

- **Ein Fenster** statt eines Terminals pro Kit: `core/main.c` bearbeiten, Verify drücken, jede Maschine sehen.
- **Eine Referenz zum Vergleichen:** Die Workbench behält pro Maschine einen „guten" Shot und vergleicht jeden
  neuen Shot damit, das Bild Pixel für Pixel und den Text Zeile für Zeile. Wenn die Trainerin oder der Trainer
  diese guten Shots in ein Übungsprojekt eincheckt, werden sie zum **Lösungsschlüssel**: Ihr Verify sagt, ob
  Ihr Bildschirm passt.
- **Nichts versteckt:** Die Workbench ruft nur die Kits auf. Jedes Ergebnis lässt sich in einem Terminal
  wiederholen, und genau das macht diese Einheit zuerst.

## Übung 1 - was macht ein Knopf? (nur lesen)

```sh
python3 -c "import json; [print(f'{k:9} {v}') for k, v in json.load(open('../development-kit-c64-and-fujinet/retrokit.json'))['commands'].items()]"
```

Machen Sie eine Tabelle: Workbench-Knopf (Refresh, Build, Run, Shot, Stop, Check ports, New project, die
Versionen unter einer Maschine) → der Befehl, den er ausführt. Was wird aus `{file}`, `{ms}` und `{keys}`?
Führen Sie dieselbe Zeile für `../development-kit-atari-xl-and-fujinet` aus: Welche Befehle sind gleich,
welche anders? Warum macht es das leicht, eine zehnte Maschine hinzuzufügen, ohne die Workbench zu ändern?

## Übung 2 - ein Projekt von Hand

```sh
mkdir -p sandbox/u23 && cd sandbox/u23
P=$PWD/hello
make -s -C ../../../development-kit-c64-and-fujinet new DIR=$P NAME=hello
make -s -C ../../../development-kit-atari-xl-and-fujinet new DIR=$P NAME=hello
find hello -type f | sort
cd hello
make -s -C platforms/c64
```

Was hat das zweite `make new` behalten, und warum? Was teilen sich die Maschinen, was gehört jeder einzelnen?
Der Build bricht ab. Lesen Sie seine Meldung: Was sagt sie Ihnen, und welche drei Auswege gibt es? Dann:

```sh
mkdir -p devkits
ln -s ../../../../../development-kit-c64-and-fujinet ../../../../../development-kit-atari-xl-and-fujinet devkits/
ls -l devkits
make -s -C platforms/c64 && make -s -C platforms/c64 program
make -s -C platforms/atari-xl && make -s -C platforms/atari-xl program
```

Warum fünfmal `../`? (Zählen Sie von `devkits/` hinauf bis zu dem Ordner, in dem die Kits liegen.)

## Übung 3 - Shot aus dem Terminal

```sh
make -s -C platforms/c64 shot KEYS='wait 6000ms; type AB'
make -s -C platforms/atari-xl shot KEYS='wait 6000ms; type AB'
cat platforms/c64/build/shot.txt platforms/atari-xl/build/shot.txt | sed '/^ *$/d'
```

Sagen Sie die letzte Zeile jedes Bildschirms vorher, bevor Sie es ausführen. Welche Zeile unterscheidet sich
zwischen den beiden Maschinen, und woher kommt der Unterschied (`core/main.c` oder `platforms/`)?

## Übung 4 - die Projektdatei

Die Workbench braucht eine Datei, um zu wissen, dass dieser Ordner ein Projekt ist. Schreiben Sie sie:

```sh
cat > retroworkbench.json <<'EOF'
{
  "retroworkbench": "0.1",
  "name": "hello",
  "shot": { "ms": 8000, "keys": "wait 6000ms; type AB" },
  "machines": {
    "c64":      { "dir": "platforms/c64",      "build": "make", "program": "platforms/c64/hello.prg" },
    "atari-xl": { "dir": "platforms/atari-xl", "build": "make", "program": "platforms/atari-xl/hello.xex" }
  },
  "compare": { "reference": "c64", "ignore": ["^HELLO FROM THE "] },
  "good": { "dir": "reference", "ignore": ["^\\*+$"] }
}
EOF
python3 -m json.tool retroworkbench.json > /dev/null && echo "valid JSON"
```

Für jede Zeile: Welcher Knopf oder welcher Teil der Anzeige benutzt sie? Schlagen Sie `compare` und `good` oben in
`../../../retro-workbench/extension/src/project.js` nach. Warum steht `\\*` mit zwei Backslashes in der Datei?

## Übung 5 - eine Referenz als Lösungsschlüssel

Die Trainerin oder der Trainer behält die heutigen Bildschirme als Referenz, in derselben Form, die
**Keep as good** der Workbench schreibt:

```sh
for m in c64 atari-xl; do
  mkdir -p reference/$m
  cp platforms/$m/build/shot.png platforms/$m/build/shot.txt reference/$m/
  printf '{\n  "when": "2026-12-26 trainer"\n}\n' > reference/$m/good.json
done
find reference -type f | sort
```

Jetzt ändert jemand aus der Gruppe das Programm und drückt andere Tasten:

```sh
sed -i 's/rp_print("ON EVERY MACHINE.\\n\\n");/rp_print("ON EVERY MACHINE.\\n");\n    rp_print("MY FIRST CHANGE.\\n\\n");/' core/main.c
grep -n "FIRST CHANGE" core/main.c
make -s -C platforms/c64 && make -s -C platforms/c64 shot KEYS='wait 6000ms; type ABC'
diff reference/c64/shot.txt platforms/c64/build/shot.txt
```

`diff` zeigt zwei Änderungen. Nur eine davon zählt. Die Workbench vergleicht ohne Leerzeichen am Zeilenende und
ohne Leerzeilen, und sie lässt Zeilen weg, die auf `good.ignore` des Projekts passen. Dasselbe in der Shell:

```sh
clean() { sed 's/ *$//; /^$/d' "$1" | grep -v -E "${2:-^$}"; }
diff <(clean reference/c64/shot.txt '^\*+$') <(clean platforms/c64/build/shot.txt '^\*+$'); echo "exit: $?"
```

Was sagt die Karte der Workbench jetzt, in Ihren Worten? Welches Ignore-Muster wäre **zu breit**? Probieren Sie
`'MACHINE'` statt `'^\*+$'` und erklären Sie, was es verstecken würde.

## Übung 6 - ein Programm, zwei Maschinen

```sh
make -s -C platforms/atari-xl && make -s -C platforms/atari-xl shot KEYS='wait 6000ms; type ABC'
diff <(clean platforms/c64/build/shot.txt) <(clean platforms/atari-xl/build/shot.txt)
diff <(clean platforms/c64/build/shot.txt '^HELLO FROM THE ') <(clean platforms/atari-xl/build/shot.txt '^HELLO FROM THE ') && echo same
cd ../../..
```

Das ist **Compare text screens** mit dem C64 als Referenzmaschine. Was prüft es, was Übung 5 nicht prüft? Nennen
Sie einen Fehler, den der Vergleich mit `reference/` übersehen würde, dieser aber findet. (Denken Sie an eine
Portierung auf eine Maschine, die noch keine Referenz hat.)

## Übung 7 - dasselbe in der Workbench

`make` hat die Kits über die Links in `devkits/` gefunden. Die Workbench folgt dort keinen Links, also sagen Sie
ihr, wo die Kits sind: im Kursordner, vier Ebenen über dem Projekt (`hello` → `u23` → `sandbox` → `coaching` →
der Ordner mit allen Repositorys).

```sh
mkdir -p sandbox/u23/hello/.vscode
printf '{\n  "retroWorkbench.kitFolders": ["../../../.."]\n}\n' > sandbox/u23/hello/.vscode/settings.json
grep -n "isDirectory" ../retro-workbench/extension/src/kits.js
```

(Warum keine Links? Lesen Sie die `grep`-Zeile: `readdirSync` mit `withFileTypes` beschreibt jeden Eintrag so,
wie er ist, und ein Link ist ein Link, kein Ordner.) Öffnen Sie `sandbox/u23/hello` in VS Code mit der Workbench
(`../start-workbench.sh sandbox/u23/hello`, wenn `prepare.sh --workbench` es angelegt hat, oder
**File > Open Folder**). Vertrauen Sie dem Ordner.

1. Die Ansicht **Retro Workbench** (der Roboterkopf links): Welche Maschinen zeigt sie als die des Projekts, und
   welche als andere Kits? Warum alle neun?
2. **Verify all target machines.** Was sagen die beiden Karten unter „vs good"? Passt es zu Ihrem Ergebnis aus
   Übung 5?
3. Öffnen Sie eine Maschine in der Ansicht: Welche Versionen listet sie? Welcher Befehl hat sie erzeugt (Übung 1)?
4. Drücken Sie **Keep as good** noch **nicht**. Antworten Sie zuerst: Wohin würde es schreiben (`good.dir`)? Was
   würde das mit dem Lösungsschlüssel machen? Dann drücken Sie es bei einer Maschine und führen
   `find reference -newer retroworkbench.json` im Terminal von VS Code aus (es öffnet sich im Projektordner).

## Kontrollfragen

1. Woher weiß die Workbench, welcher Befehl eine Maschine baut, startet und aufnimmt?
2. Warum baut ein Projekt nur, wenn seine Kits daneben liegen, in `devkits/`, oder mit `DEV=` genannt sind?
3. Was ist der Unterschied zwischen „vs good" und „Compare text screens"?
4. Was bringt ein Ignore-Muster, und was kann es kosten?
5. Sie wollen die Workbench für eine eigene Kursübung benutzen. Welche drei Dateien oder Ordner checken Sie ein,
   und welche halten Sie aus Git heraus?
6. Die Workbench sagt „same picture; same text". Nennen Sie eine Sache, die trotzdem falsch sein kann (Einheit 20).

## Wenn Sie nicht weiterkommen

`../retro-workbench/docs/FEATURES.md` (Projects, Build run shot), `../retro-workbench/extension/src/project.js`
(die Projektdatei, oben kommentiert), die `retrokit.json` eines Kits (`commands`, `template`) und sein
README-Abschnitt „A new project: `make new`".
