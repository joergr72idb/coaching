# Einheit 25: Im laufenden Programm - einen Fehler finden, den man im Code nicht sieht

Ein Shot zeigt, *dass* ein Programm falsch ist. Er zeigt nicht, *wann* es schiefging oder wer es war. Dafür halten Sie das
Programm an, während es läuft, und sehen sich seine Variablen an. Die Retro Workbench hat
einen **Inspektor**, der das mit den eigenen Namen und C-Zeilen Ihres Programms tut, auf allen neun Maschinen. Diese Einheit jagt eine echte
Art von Fehler: Eine Variable ändert sich, und keine Zeile des Programms ändert sie. Sie finden ihn zuerst von Hand, dann mit dem
Inspektor, und am Ende schreiben Sie einen Problembericht, der nichts Privates verrät. Antworten kommen in `notes/25.md`.

**Wann:** nach B10 (anhalten, Einzelschritt, Register), Einheit 16 (`tools/mcp_talk.py`) und Einheit 23 (das Projekt). Sie
brauchen das C64-Kit und das Atari-ST-Kit (beide ab v1.8), eingerichtet, und `../retro-workbench`. Übung 6 braucht
VS Code mit der Workbench ab 0.1.10 (`tools/prepare.sh --workbench` holt die neueste). Bleiben Sie für alle Befehle im
Kursordner; nur Übung 7 wechselt ihn.

## Namen, Adressen, und wer die Liste führt

Die Maschine kennt kein `lives`. Sie kennt die Adresse `$112C`. Diese Zahl hat der Linker festgelegt, und er kann seine Liste in
eine Datei schreiben: eine **Label-Datei** (`build/NAME.lbl`) oder eine **Map**. Mit dieser Datei übersetzt ein Debugger in beide
Richtungen: Sie sagen `lives`, er liest `$112C`; er liest `$0840`, Sie sehen `hit`. Die Projekte aus `make new` schreiben diese
Datei bei jedem Bauen, und daneben `build/NAME.lines`: welche Adresse zu welcher Zeile Ihres C-Quelltexts gehört. Die braucht
Übung 6.

## Übung 1 - ein Programm, das falsch ist

```sh
P=$PWD/sandbox/u25/lives
mkdir -p $P/devkits
ln -sfn ../../../../../development-kit-c64-and-fujinet ../../../../../development-kit-atari-st-and-sting $P/devkits/
for k in $P/devkits/*; do make -s -C $k new DIR=$P NAME=lives > /dev/null; done
cat > $P/core/main.c <<'END'
/* Every key is a hit: 9 bonus points. Room for four of them. Nobody loses a life here. */
#include "retro_platform.h"

unsigned char bonus[4];
unsigned char lives;
unsigned char turn;

void hit(unsigned char points)
{
    bonus[turn] = points;
    ++turn;
}

int main(void)
{
    static char line[] = "TURN 0  LIVES 0\n";

    rp_init();
    rp_clear();
    lives = 3;
    turn = 0;
    while (rp_wait_key() != RP_KEY_ENTER) {
        hit(9);
        line[5] = '0' + turn;
        line[14] = '0' + lives;
        rp_print(line);
    }
    rp_exit();
    return 0;
}
END
for m in c64 atari-st; do make -s -C $P/platforms/$m; done
```

Zwei Compiler, kein Fehler, keine Warnung. Lesen Sie das Programm: Welche Zeile ändert `lives`, und wie oft läuft sie? Schreiben
Sie auf, was der Bildschirm nach sechs Tasten zeigen sollte. Dann drücken Sie auf beiden Maschinen sechs Tasten:

```sh
for m in c64 atari-st; do make -s -C $P/platforms/$m shot SHOT_MS=10000 KEYS='wait 6000ms; type ABCDEF' > /dev/null 2>&1; echo "== $m"; sed 's/ *$//; /^$/d' $P/platforms/$m/build/shot.txt; done
```

Der C64 zeigt zwei merkwürdige Dinge. In welchen Zeilen, und was macht das `:` dort? (B3: Welches Zeichen kommt nach `9`?)
Der ST zeigt keines von beiden. Bevor Sie weiterlesen: Ist das Programm auf dem ST richtig?

## Übung 2 - wo die Variablen wohnen

```sh
for m in c64 atari-st; do echo "== $m"; grep -E '\._(bonus|lives|turn|hit)$' $P/platforms/$m/build/lives.lbl | sort -u; done
```

Zeichnen Sie die Variablen für jede Maschine als Reihe von Kästchen, eins pro Byte: `bonus` hat vier, die anderen je eins. Tragen
Sie nun `bonus[4]` und `bonus[5]` in Ihre Zeichnung ein (C zählt ab 0). Welche Kästchen treffen sie auf dem C64? Welche treffen sie
auf dem ST nicht? Schreiben Sie Ihren Verdacht in einem Satz auf: *Wer* ändert `lives`, und *wann*?

## Übung 3 - auf frischer Tat

Ein Verdacht ist kein Beweis. Halten Sie den C64 in dem Moment an, in dem jemand `lives` beschreibt. Starten Sie das Programm in
einem **zweiten Terminal**, im Kursordner, ohne Fenster, und lassen Sie es laufen:

```sh
make -s -C ../development-kit-c64-and-fujinet mcp MCP_HIDDEN=1 PROGRAM=$PWD/sandbox/u25/lives/platforms/c64/lives.prg
```

Im ersten Terminal:

```sh
c64() { python3 tools/mcp_talk.py ../development-kit-c64-and-fujinet/tools/c64_mcp.py load_labels "{\"path\": \"$P/platforms/c64/build/lives.lbl\"}" "$@" | sed -n '/^   /p'; }
c64 breakpoint '{"action": "add", "addr": "hit"}' type_text '{"text": "A"}' wait_for_stop '{"timeout_ms": 5000}' read_memory '{"addr": "bonus", "length": 6}' disassemble '{"count": 8}'
```

Er hält am ersten Befehl von `hit`. Benennen Sie jedes der sechs Bytes. Finden Sie die Zeile `bonus[turn] = points;` im
Assembler-Code: Welcher Befehl schreibt, und was steht in `Y`? Prüft dort irgendetwas, ob `Y` kleiner als 4 ist?

Dieser Haltepunkt fragt: „Wann kommen wir *hier* vorbei?" Der nächste stellt eine bessere Frage: „Wer schreibt *dorthin*?"

```sh
c64 breakpoint '{"action": "clear"}' breakpoint '{"action": "add", "watch": "write:lives"}' continue type_text '{"text": "BCDE"}' wait_for_stop '{"timeout_ms": 8000}' history '{"count": 3}' read_memory '{"addr": "bonus", "length": 6}'
```

Vier Tasten wurden getippt, und bei den ersten drei hielt niemand an. Wer hat `lives` beschrieben? Lesen Sie die letzte Zeile der
Vorgeschichte (`history`): `A`, `Y` und die Adresse, die herauskommt. (Der Debugger zeigt für diese Adresse vielleicht einen
anderen Namen als `bonus`: Zwei Namen können dieselbe Adresse haben, und er nimmt einen davon.) Dann lassen Sie ihn weiterlaufen
und drücken noch eine Taste:

```sh
c64 breakpoint '{"action": "clear"}' continue type_text '{"text": "F"}' run_frames '{"frames": 20}' read_memory '{"addr": "bonus", "length": 6}' screen_text
c64 quit
make -s -C ../development-kit-c64-and-fujinet stop
```

Erklären Sie das letzte Byte: `turn` war 5, dann `bonus[5] = 9`, dann `++turn`. Was ist `TURN :` jetzt?

## Übung 4 - derselbe Fehler, versteckt

Der ST hat die richtigen Leben gezeigt. Hat er auch über das Ende hinaus geschrieben? Eins ist anders: Der C64 lädt jedes
Programm an dieselbe Adresse, also stimmt die Label-Datei, wie sie ist. TOS lädt ein Programm dorthin, wo Platz ist, und die
Label-Datei zählt ab 0. Sie müssen die Maschine erst fragen, wo das Programm liegt. Zweites Terminal:

```sh
make -s -C ../development-kit-atari-st-and-sting mcp MCP_HIDDEN=1 PROGRAM=$PWD/sandbox/u25/lives/platforms/atari-st/build/LIVES.TOS
```

Erstes Terminal, wenn das zweite „Hatari runs" sagt (dann zehn Sekunden warten, der ST muss booten):

```sh
st() { python3 tools/mcp_talk.py ../development-kit-atari-st-and-sting/tools/st_mcp.py "$@" | sed -n '/^   /p'; }
st type_text '{"text": "ABCDEF"}' wait '{"ms": 1500}' pause
BASE=$(st debug '{"command": "info basepage"}' | sed -n 's/.*Text segment *: 0x//p')
TURN=$(sed -n 's/^al \([0-9a-f]*\) \._turn$/\1/p' $P/platforms/atari-st/build/lives.lbl | head -1)
printf 'program at $%X, turn at $%X + $%X = $%X\n' 0x$BASE 0x$BASE 0x$TURN $((0x$BASE + 0x$TURN))
st read_memory "{\"addr\": \"\$$(printf %X $((0x$BASE + 0x$TURN)))\", \"length\": 8}"
grep -A3 '\._bonus$' <(sort -u $P/platforms/atari-st/build/lives.lbl)
st quit
```

Benennen Sie alle acht Bytes. In wessen Speicher stehen die letzten zwei 9er? Was könnte ein Spieler auf dem ST bemerken, und
wann? Sagen Sie, warum „bei mir läuft es" das gefährlichere der beiden Ergebnisse ist.

## Übung 5 - beheben und beweisen

```sh
sed -i 's|^    bonus\[turn\] = points;|    if (turn >= sizeof bonus)\n        return;\n&|' $P/core/main.c
sed -n '/^void hit/,/^}/p' $P/core/main.c
for m in c64 atari-st; do make -s -C $P/platforms/$m && make -s -C $P/platforms/$m shot SHOT_MS=10000 KEYS='wait 6000ms; type ABCDEF' > /dev/null 2>&1; echo "== $m"; sed 's/ *$//; /^$/d' $P/platforms/$m/build/shot.txt; done
```

Beide Bildschirme sind jetzt gleich. Zwei andere „Korrekturen" liegen nahe: `bonus[8]` statt `bonus[4]`, oder `lives` *vor*
`bonus` deklarieren. Für jede: Was würde der C64 nach sechs Tasten zeigen, und was nach zwölf? (Zeichnen Sie die Kästchen noch
einmal.) Welche der drei entfernt den Fehler, und welche verschieben ihn nur? Wie würden Sie die echte Korrektur mit dem
zweiten Haltepunkt aus Übung 3 beweisen: Was müsste `wait_for_stop` sagen?

## Übung 6 - dasselbe mit dem Inspektor

Bauen Sie den Fehler wieder ein (die zwei neuen Zeilen aus `hit` entfernen), und geben Sie der Workbench eine Projektdatei:

```sh
sed -i '/turn >= sizeof bonus/,/return;/d' $P/core/main.c
cat > $P/retroworkbench.json <<'END'
{
  "retroworkbench": "0.1",
  "name": "Lives",
  "machines": {
    "c64":      { "dir": "platforms/c64",      "build": "make", "program": "platforms/c64/lives.prg" },
    "atari-st": { "dir": "platforms/atari-st", "build": "make", "program": "platforms/atari-st/build/LIVES.TOS" }
  }
}
END
for m in c64 atari-st; do make -s -C $P/platforms/$m; done
```

Öffnen Sie `sandbox/u25/lives` in VS Code mit der Workbench und vertrauen Sie dem Ordner.

1. Im Menü des Commodore 64: **Open the inspector**, dann **Start emulator**. Nehmen Sie `lives`, `turn` (je 1 Byte) und `bonus`
   (4 Bytes) in **Watch** auf.
2. Setzen Sie einen Haltepunkt auf `hit`, während das Programm läuft. Dann klicken Sie in das Fenster des Emulators und drücken
   eine Taste. Was erscheint von selbst, und welche C-Zeile ist es? Drücken Sie **Open** neben `hit`: Wohin führt es Sie?
3. **Continue**, nächste Taste, bis die Maschine zum *fünften* Mal angehalten hat. `lives` ist noch 3. Drücken Sie jetzt nicht
   Continue, sondern **Next line**: einmal, hinsehen, und noch einmal. Ein geänderter Wert bekommt eine Farbe. Welche C-Zeile war
   markiert, kurz bevor sich `lives` geändert hat? In Übung 3 brauchten Sie für diese Antwort den Assembler-Code. Und wenn Sie nur
   Continue gedrückt hätten: Bei welchem Halt hätten Sie es gesehen?
4. Weiter mit **Next line**: aus `hit` hinaus, durch `main`, bis das `while` die markierte Zeile ist. Drücken Sie noch einmal und warten
   Sie ein paar Sekunden. Was sagt der Inspektor, und was tut das Programm gerade? Geben Sie ihm im Fenster des Emulators, worauf es
   wartet. Dann drücken Sie Next line auf der Zeile `hit(9);`. Eine aufgerufene Funktion läuft dabei als Ganzes: Warum hält er
   hier trotzdem in `hit` an?
5. Die Haltepunkte des Inspektors warten auf eine Stelle im Programm, nicht auf ein Schreiben. **Call an MCP tool** im Menü der
   Maschine erreicht die andere Art: Werkzeug `breakpoint`, Argumente `{"action": "add", "watch": "write:$112C"}` (Ihre Adresse
   von `lives`).
6. Schließen Sie den C64 und öffnen Sie den Inspektor beim Atari ST. Tragen Sie `lives`, `turn`, `bonus` und `bonus+4` (2 Bytes) in
   **Watch** ein, setzen Sie den Haken bei **every second** und drücken Sie sechs Tasten. Was zeigt `bonus+4`? Sie haben Namen
   getippt, keine Adressen: Welche Arbeit aus Übung 4 hat Ihnen der Inspektor abgenommen?
7. Auf dem ST hält ein Haltepunkt auf `hit` nie an, obwohl jede Taste ein Treffer ist. Fragen Sie den Compiler, warum:

```sh
../development-kit-atari-st-and-sting/opt/cross/bin/m68k-atari-mintelf-gcc -O2 -m68000 -I$P/core -I$P/platforms/atari-st -S -o - $P/core/main.c | grep -E 'jsr|bsr'
```

Das sind alle Aufrufe in `main.c` nach dem Übersetzen (`(%a2)` und `(%a3)` sind `rp_wait_key` und `rp_print`, ihre Adressen
liegen in Registern). Welcher fehlt, und wohin ist sein Code gegangen?

8. Die Funktion ist weg, ihre *Zeilen* sind es nicht. Im Inspektor: Entfernen Sie die Haltepunkte, setzen Sie einen auf `main.c:10` und
   drücken Sie eine Taste. An wie vielen Stellen hat der Inspektor ihn gesetzt? In welcher Funktion hält die Maschine, und was sagt
   das über Schritt 7?

## Übung 7 - ein Bericht, der nichts verrät

Wenn die *Workbench* oder ein Kit nicht funktioniert, muss jemand anders den Fehler finden, ohne Ihren Computer. **Report a problem**
(im Menü `...` über den Maschinen) packt Versionen, Prüfungen, Logs und den letzten Shot in ein Zip, nimmt Persönliches heraus,
öffnet den Bericht für Sie und verschickt nichts. Hier ist ein Log von Anna, die es nicht gibt:

```sh
cd sandbox/u25
cat > log.txt <<'END'
Anna's report: the shot fails since this morning
make: Entering directory '/home/anna/retro/development-kit-c64-and-fujinet'
host annas-laptop, user anna, mail anna@example.org
SSID="Villa Kunterbunt" password=Sommer2026
FujiNet web UI http://127.0.0.1:8001/ - TNFS server 192.168.178.23
Anna Beispiel, Musterweg 5
END
cat > clean.js <<'END'
const fs = require('fs');
const { clean } = require('../../../retro-workbench/extension/src/report.js');
const me = { home: '/home/anna', user: 'anna', host: 'annas-laptop' };
process.stdout.write(clean(fs.readFileSync('log.txt', 'utf8'), me));
END
```

Markieren Sie in `log.txt` alles, was Annas Computer nicht verlassen sollte. Dann lassen Sie den Reiniger der Workbench darüber
laufen:

```sh
../../../retro-workbench/extension/tools/node.sh clean.js
cd ../..
```

Was hat er herausgenommen, und welche Adresse hat er absichtlich stehen lassen? Was hat er übersehen, und warum kann ein Programm
das nicht wissen? Wer muss den Bericht also lesen, bevor er hinausgeht? Dann schreiben Sie den ersten Teil selbst, für den Fehler
dieser Einheit, in drei Sätzen: was Sie getan haben, was Sie erwartet haben, was stattdessen kam.

## Kontrollfragen

1. Was steht in einer Label-Datei, und wer schreibt sie?
2. Ein Haltepunkt auf eine Adresse und ein Haltepunkt auf ein *Schreiben*: Welche Frage beantwortet jeder von beiden?
3. Warum legt dasselbe C-Programm `lives` auf einer Maschine hinter `bonus` und auf einer anderen davor? Macht einer der Compiler
   etwas falsch?
4. Warum passt die Label-Datei des C64, wie sie ist, und die des ST nicht?
5. „Auf dem ST stimmt der Bildschirm, also ist die ST-Version in Ordnung." Was antworten Sie?
6. Ein Haltepunkt hält nie an. Nennen Sie zwei mögliche Gründe, die nicht „die Funktion wird nicht gebraucht" heißen.
7. Ein Reiniger nimmt Namen und Passwörter aus einem Bericht. Warum lesen Sie ihn trotzdem?
8. **Step**, **Next line** und **Continue**: Wie weit läuft jeder davon? Welcher hat die Zeile gefunden, die `lives` ändert?

## Wenn Sie nicht weiterkommen

`../retro-workbench/extension/README.md` („Open the inspector", „Report a problem"), die Kommentare oben in
`../retro-workbench/extension/src/symbols.js` (welche Label-Dateien es gibt) und `relocate.js` (wie er ein Programm im Speicher
findet), und B10 für Einzelschritt und Register.
