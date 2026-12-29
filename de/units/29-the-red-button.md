# Einheit 29: Der rote Knopf - in einem Programm ohne seinen Quelltext

1987 gab es eine kleine Platine für die Rückseite des Atari XL: den **Turbo-Freezer XL** von Bernhard Engl. Sie spielten, drückten
den roten Knopf, und das Spiel stand still. Sie konnten es genau an dieser Stelle speichern und morgen weiterspielen. Oder Sie
öffneten den Debugger, sahen sich im eingefrorenen Spiel um, änderten es und spielten weiter: mit mehr Leben, oder ohne den
Zusammenstoß, der Sie umbringt. Die Retro Workbench hat so ein Werkzeug seit Version 0.1.11: den **Investigator**. In Einheit 25 hatten
Sie den Quelltext und die Namen. Hier haben Sie beides nicht: nur ein fertiges Programm und das, was Sie auf dem Bildschirm sehen. Antworten kommen in
`notes/29.md`.

**Wann:** nach B4 (Bytes, Zweierkomplement), B10 (Register, Einzelschritt) und Einheit 25. Sie brauchen das eingerichtete Atari-XL-Kit
(ab v1.13), `../solder-bugs`, `../retro-workbench` und VS Code mit der Workbench ab 0.1.13
(`tools/prepare.sh --workbench` holt alles). Bleiben Sie im Kursordner und in **einem** Terminal: Spätere Übungen benutzen `U`, `xl` und
`dump`.

| | Turbo-Freezer XL, 1987 | Investigator |
|---|---|---|
| das Programm anhalten | der rote Knopf | **Pause** oder ein Haltepunkt |
| diesen Moment speichern und zurückkommen | `S` (Diskette, Kassette), `R` (RAM-Disk) | **Freeze**, **Restore** |
| den Code ansehen | `L` und eine Adresse | der Code unter **Program** |
| Speicher ändern | `C100<0A` schreibt `$0A` nach `$0100` | **Change** |
| an anderer Stelle weitermachen | `G` und eine Adresse | **Go here** |
| finden, wo ein Wert steht | - | **New search**, **Search on** |
| Wer schreibt dorthin? | - | **Who writes?** oder ein Haltepunkt `write:$3A87` |

(Linke Spalte: Anleitung des *Turbo-Freezer XL*, © 1987 Bernhard Engl, ABBUC-Nachdruck von 2004, Seiten 6 und 11. Laut Seite 10 kann sein
Debugger nicht in das OS-ROM sehen.)

## Übung 1 - der Patient

Der Patient ist unser eigenes Ballerspiel **Solder Bugs**: Käfer fallen auf die Werkbank, und jeder, der durchkommt, kostet ein Leben. Der
Quelltext ist öffentlich. Für diese Einheit sehen Sie ihn bis zum Schluss **nicht an**.

```sh
U=$PWD/sandbox/u29
mkdir -p $U
make -s -C ../solder-bugs/platforms/atari-xl SCORES=
cp ../solder-bugs/platforms/atari-xl/bugs.xex $U/PATIENT.XEX
ls -l $U
```

Eine Datei, etwa 7000 Bytes, keine Namen darin. Die oberste Zeile des Spiels sagt `SCORE 00000   LEVEL 1  LIVES 3`. Bevor Sie suchen:
Wie würden *Sie* diese drei Werte im Speicher halten? Schreiben Sie für jeden auf, wie viele Bytes Sie nehmen und welche Zahl am
Anfang darin steht. Heben Sie das Blatt auf. Zwei von den dreien werden Sie überraschen.

## Übung 2 - wie 1987

Der Freezer hatte keine Suche. Wer die Leben finden wollte, verglich: ein Bild des Speichers mit drei Leben, eines mit zwei, und dann
suchte man Stellen, die beide Male gepasst haben. Das machen Sie jetzt. Zuerst ein paar Helfer:

```sh
cat > $U/find.py <<'END'
# python3 find.py DUMP=VALUE DUMP=VALUE ...    the places that had each value at its time
import re, sys
places = None
for arg in sys.argv[1:]:
    name, value = arg.split('=')
    now = set()
    for addr, row in re.findall(r'([0-9A-F]{4})  ((?:[0-9a-f]{2} ){15}[0-9a-f]{2})', open(name).read()):
        for i, byte in enumerate(row.split()):
            if int(byte, 16) == int(value):
                now.add(int(addr, 16) + i)
    places = now if places is None else places & now
    print(arg.split('/')[-1], '->', len(places), 'places')
print(' '.join('$%04X' % a for a in sorted(places)[:20]))
END
xl() { python3 tools/mcp_talk.py ../development-kit-atari-xl-and-fujinet/tools/xl_mcp.py "$@" | sed -n '/^   /p'; }
dump() { set -- $(for a in 0 1 2 3 4 5 6 7 8 9 A B; do echo read_memory "{\"addr\":\"\$${a}000\",\"length\":4096}"; done); xl screen_text "$@"; }
```

Lesen Sie `find.py`: Welche Zeile wirft Stellen hinaus, und warum braucht sie mindestens zwei Bilder? Dann starten Sie den Patienten in
einem **zweiten Terminal**, im Kursordner:

```sh
make -s -C ../development-kit-atari-xl-and-fujinet mcp MCP_HIDDEN=1 PROGRAM=$PWD/sandbox/u29/PATIENT.XEX
```

Warten Sie zehn Sekunden, starten Sie dann das Spiel vom ersten Terminal aus und machen Sie das erste Bild. Niemand spielt: Nach etwa zwölf
Sekunden kommt ein Käfer von selbst durch.

```sh
xl type_text '{"text": " "}' > /dev/null
dump > $U/three.txt; grep -m1 LIVES $U/three.txt
until xl screen_text | grep -q 'LIVES 2'; do sleep 1; done
dump > $U/two.txt; grep -m1 LIVES $U/two.txt
python3 $U/find.py $U/three.txt=3 $U/two.txt=2
xl quit
make -s -C ../development-kit-atari-xl-and-fujinet stop
```

(Sagt das erste `grep` nicht `LIVES 3`, waren Sie zu langsam: `quit`, noch einmal starten.) An wie vielen Stellen stand eine 3? Wie viele
sind übrig? Jedes Bild enthält 48 KB: An etwa wie vielen Stellen stünde eine 3, wenn der Speicher reiner Zufall wäre? Wie würden Sie zwischen den
übrigen Stellen auswählen?

## Übung 3 - dasselbe mit dem Investigator

```sh
cat > $U/retroworkbench.json <<'END'
{ "retroworkbench": "0.1", "name": "The patient", "machines": { "atari-xl": { "program": "PATIENT.XEX" } } }
END
mkdir -p $U/.vscode
echo '{ "retroWorkbench.kitFolders": ["../../.."] }' > $U/.vscode/settings.json
```

Öffnen Sie `sandbox/u29` in VS Code mit der Workbench, vertrauen Sie dem Ordner und öffnen Sie den **Inspector** des Atari XL. **Start
emulator**. Der Investigator ist ganz unten. Eine Regel für die ganze Einheit: **zuerst Pause, dann auf den Bildschirm sehen, dann
suchen.** Zwischen Hinsehen und Anhalten läuft das Spiel weiter.

1. Klicken Sie in das Fenster des Emulators und drücken Sie die Leertaste: Das Spiel beginnt. **Pause**. Geben Sie dem Freeze einen Namen,
   *three lives*, und drücken Sie **Freeze**.
2. Der Wert *ist* `3`, 1 Byte, **New search**. **Continue**, ein Leben verlieren, **Pause**, Wert `2`, **Search on**. Ist eine der Stellen aus
   Übung 2 dabei?
3. **Change** neben einer Stelle, `=9` eintragen und **Change** drücken. Sehen Sie auf den Bildschirm: Was steht dort? **Continue**, und warten Sie, bis der
   nächste Käfer durchkommt. Was steht jetzt dort, und warum nicht `9`? Was haben Sie über „die Zahl auf dem Bildschirm" und „die
   Variable" gelernt?
4. Mehrere Stellen übrig? Wenn der Bildschirm beim nächsten Leben nicht folgt, war es die falsche: **Undo**, und die nächste probieren.
5. Drücken Sie **Pause** und dann **Restore** neben *three lives*. Was sagt der Bildschirm, und was ist mit Ihrer Liste der Änderungen passiert?

## Übung 4 - Zahlen, die es nicht gibt

Jetzt die Punkte. Dafür müssen Sie schießen. Spielen Sie im Fenster des Emulators mit den Tasten: `A` links, `D` rechts, Leertaste schießt. Lassen
Sie die Joystick-Knöpfe des Inspectors bis Übung 6 in Ruhe. Treffen Sie einen Käfer, **Pause**.

1. Der Bildschirm sagt `SCORE 00010`. Suchen Sie `10`, **2 Bytes**. Vielleicht bleibt sofort nur eine Stelle übrig. Sind das die Punkte? Treffen
   Sie noch einen Käfer, **Pause**, suchen Sie mit der neuen Zahl weiter. Was bleibt?
2. Sehen Sie sich die Punktestände an, die Sie gesehen haben. Welche Ziffer ändert sich nie? Was würde ein sparsamer Programmierer stattdessen speichern? Fangen Sie
   mit dieser Zahl neu an, und suchen Sie nach jedem Treffer weiter. Nach wie vielen Treffern bleibt eine Stelle?
3. **Pause**, und ändern Sie diese Stelle auf `=9000`. Sagen Sie, was der Bildschirm nach dem nächsten Treffer zeigen wird, und treffen Sie dann einen Käfer. Warum zwei Bytes:
   Was ist der höchste Punktestand mit einem Byte, was mit zweien?
4. Das Level: Der Bildschirm sagt `1`. Was könnte im Speicher stehen, wenn es keine 1 ist? (Sie zählen ab 1. Die Tabellen eines 6502-Programmierers beginnen bei ...?)
   Das Level steigt nach acht Treffern. Dauert das zu lange, machen Sie es in Übung 6: Dann spielt das Spiel fast von selbst.
5. Vergleichen Sie mit Ihrem Blatt aus Übung 1. Wenn Sie gar nicht wissen, wie ein Wert gespeichert ist: Wie suchen Sie mit *unknown*, *went up* und
   *stayed the same*? Schreiben Sie die Schritte für einen Energiebalken auf.

## Übung 5 - wer nimmt sie weg?

Neun Leben sind schön, aber sie gehen zu Ende. Besser: Niemand nimmt welche weg.

1. **Who writes?** neben der Stelle mit den Leben, **Continue**, und lassen Sie einen Käfer durch. Die Maschine hält an einem Befehl an. An welchem, und an welcher
   Adresse? Nehmen Sie den Haltepunkt weg (**Clear**), dann **Freeze**: *before the loss*.
2. **Erste Kur.** **Disarm** vor diesem Befehl. Die Liste der Änderungen zeigt, was dort stand und was jetzt dort steht: Welcher Befehl ist `EA`, und warum
   drei davon und nicht einer? **Continue**, und lassen Sie ein paar Käfer durch.
3. **Zweite Kur.** **Pause**, **Restore** *before the loss* (der entschärfte Befehl ist damit auch wieder da). Der Befehl steht in einem Unterprogramm. Von wo wurde es
   aufgerufen? **Step out** hält *hinter* dem Aufruf an. Ein `JSR` ist drei Bytes lang: Welche Adresse hat er? Tippen Sie sie unter **Program** ein,
   **Show**, und entschärfen Sie den `JSR` mit **Disarm**. Aber Sie sind schon hinter dem Aufruf, und dieses Leben ist verloren. **Continue**.
4. **Dritte Kur: nur einmal.** **Pause**, **Restore** *before the loss*: Die Maschine steht wieder vor dem Befehl. Drücken Sie **Go here** in der Zeile *darunter*, dann
   **Continue**. Wie viele Leben kostet dieser Käfer, und wie viele der nächste? In der Liste der Änderungen steht nichts. Warum nicht?
5. Vergleichen Sie die Kuren, mit mehreren Käfern auf dem Bildschirm. Was macht das Spiel bei der ersten noch, und was macht es bei der zweiten nicht mehr? Eine dieser
   beiden macht das Spiel *leichter*, als Sie wollten. Welche, und warum? Wann würden Sie die dritte nehmen?
6. In Schritt 3 brauchten Sie die Adresse hinter dem Aufruf. Warum drücken Sie nicht einfach dort **Go here**, mitten aus dem Unterprogramm heraus? (Denken Sie daran, was der
   `JSR` auf den Stapel gelegt hat.)
7. Für `RTS`, `JMP` und `PHA` bietet der Inspector kein **Disarm** an. Wählen Sie einen davon und erklären Sie, was passieren würde.

## Übung 6 - Feuer ohne Ende

Der Atari meldet den Feuerknopf von Joystick 1 an `$D010` (`TRIG0`): `0` heißt gedrückt, `1` heißt nicht gedrückt (*Das ATARI
Profibuch*).

1. **Pause**. Unter **Breakpoints**: `read:$D010`, **Add**. Drücken Sie sechsmal **Continue** und schreiben Sie jede Adresse auf, an der die Maschine anhält. Wie viele
   verschiedene Stellen lesen den Knopf? Das Betriebssystem des Atari ist ein ROM ab `$C000`: Welche davon gehören zum Spiel?
2. Zwei bleiben übrig. Bevor Sie **Disarm** drücken: Ein Ladebefehl bringt danach `0`. Was bedeutet `0` hier? Sagen Sie, was passieren wird. Dann **Clear**, die erste
   Stelle mit **Disarm** entschärfen, **Continue**. Nichts? **Pause**, **Undo**, und die andere probieren. (Eine der beiden achtet nur auf den *Moment*, in dem der Knopf
   gedrückt wird. Warum sieht sie jetzt nie einen?)
3. Verlieren Sie jetzt alle drei Leben. Der Bildschirm sagt `FIRE OR SPACE: AGAIN`. Probieren Sie beides. Worauf wartet das Programm? Was lernen Sie
   daraus über die Nebenwirkungen eines Cheats?
4. **Restore** mit einem Freeze, in dem es noch Leben gibt, und dann beide Änderungen: Dauerfeuer und eine Kur aus Übung 5. Jetzt spielt das Spiel fast von selbst. Versuchen Sie,
   mit `A` und `D` im Fenster des Emulators zu steuern, dann mit den Pfeilknöpfen des Inspectors (**Keys and joystick**). Eines von beiden geht nicht mehr,
   obwohl Ihre drei Bytes nichts mit der Tastatur zu tun haben. Was könnte das Programm glauben?
5. Jetzt ist Zeit für das Level aus Übung 4. Gefunden? Setzen Sie es auf `=6` und sehen Sie sich die Käfer an.
6. In Schritt 1 hätten Sie auch den Befehl im ROM entschärfen können: Der Emulator lässt es zu. Auf einem echten Atari mit einem Turbo-Freezer ist das
   unmöglich. Warum?

## Übung 7 - in die Datei

Alle Änderungen waren im Speicher des Emulators. Nach dem nächsten Start ist alles wie vorher. Schließen Sie den Emulator. Für eine dauerhafte Änderung muss sich die *Datei*
ändern:

```sh
cat > $U/carve.py <<'END'
# python3 carve.py OLD.XEX NEW.XEX "bytes before" "bytes after"
import sys
old, new, was, now = sys.argv[1:]
data, was, now = open(old, 'rb').read(), bytes.fromhex(was), bytes.fromhex(now)
found = data.count(was)
print('found', found, 'time(s), first at', data.find(was))
if found == 1 and len(was) == len(now):
    open(new, 'wb').write(data.replace(was, now))
END
python3 $U/carve.py $U/PATIENT.XEX $U/CURED.XEX "CE 87 3A" "EA EA EA"
cmp -l $U/PATIENT.XEX $U/CURED.XEX
```

(Hatte Ihr Befehl aus Übung 5 andere Bytes, nehmen Sie diese.) Warum besteht das Skript darauf, dass die Bytes genau *einmal* vorkommen? Was
würde passieren, wenn die neuen Bytes eines weniger wären? Jetzt der Beweis. Beide Fassungen laufen 29 Sekunden ohne Spieler:

```sh
for f in PATIENT CURED; do
  make -s -C ../development-kit-atari-xl-and-fujinet shot PROGRAM=$U/$f.XEX SHOT_MS=38000 KEYS='wait 9000ms; key SPACE' > /dev/null 2>&1
  echo "== $f"; grep LIVES ../development-kit-atari-xl-and-fujinet/build/shot.txt
done
```

Drei Bytes von 7036. So entstanden die „Trainer" der 1980er, die Vorspänne, die fragten: „Unendlich Leben (J/N)?"

## Übung 8 - was Sie dürfen, und wem Sie glauben können

1. Solder Bugs steht unter einer freien Lizenz, und Sie haben es von uns. Was davon ist in Ordnung, was nicht, und wo müssten Sie fragen: das eigene gekaufte
   Spiel zu Hause ändern; eine geänderte Kopie einem Freund geben; einen **Freeze** eines gekauften Spiels ins Netz stellen (was *steckt* in einem
   Freeze?); in einem Programm Ihrer eigenen Firma, dessen Quelltext verloren ist, einen Fehler suchen?
2. Solder Bugs kann seine Punkte an einen Server in Ihrem Netz schicken, und alle sehen die Liste. Sie haben die Punkte gerade mit vier Mausklicks auf
   90000 gesetzt. Kann der Server das merken? Wem kann er überhaupt glauben? Nennen Sie etwas, das er prüfen *könnte*. (Einheit 10 hat einen Server, der das
   Zählen nicht den Spielern überlässt.)
3. Öffnen Sie jetzt `../solder-bugs/core/main.c`. Suchen Sie `lives`, `score` und `level`, die Funktion, die Sie entschärft haben, und die Gründe für die
   Schritte 3 und 4 von Übung 6. Welche Ihrer Vermutungen stimmten?
4. Versuchen Sie beim Patienten den Haltepunkt `write:lives`: Der Inspector kennt den Namen nicht. Schließen Sie den Emulator, öffnen Sie den Ordner `../solder-bugs` in VS Code, starten Sie dort den Inspector des Atari XL
   und versuchen Sie dasselbe. Wo hält die Maschine beim Start des Spiels an, wo, wenn ein Käfer durchkommt, und was zeigt die Codeliste jetzt, was sie vorher nicht zeigen konnte? Es ist dasselbe Programm, Byte für Byte.
   Woher kommen die Namen? Vergleichen Sie die Zeit: Wie lange haben Sie für die Übungen 2 und 3 gebraucht, und wie lange hierfür?

## Kontrollfragen

1. Warum reicht ein Bild des Speichers nicht, um einen Wert zu finden?
2. Sie suchen die Zahl vom Bildschirm und finden nichts. Nennen Sie drei Arten, wie das Programm sie speichern könnte.
3. Eine Stelle ist übrig, Sie ändern sie, und der Bildschirm folgt nicht. Nennen Sie zwei Erklärungen.
4. „Who writes?" und `read:$D010`: Welche Frage beantwortet jedes von beiden?
5. Warum macht Disarm aus einem Ladebefehl „lade 0", aber aus einem `DEC` mehrere `NOP`?
6. Was steckt in einem Freeze, und was nicht (denken Sie an eine Diskette und an ein Spiel über das Netzwerk)?
7. In Einheit 25 fand der Haltepunkt auf ein Schreiben einen Fehler. Hier fand er die Leben. Was ist daran gleich?

## Wenn Sie nicht weiterkommen

`../retro-workbench/extension/README.md` (suchen Sie `Investigator`), die Kommentare in `../retro-workbench/extension/src/investigate.js` (wie Suchen
und Entschärfen gehen) und B10 für Register und Einzelschritte. Ein Freeze von einem anderen Build des Spiels passt nicht zu Ihren Adressen: Machen Sie
einen neuen.
