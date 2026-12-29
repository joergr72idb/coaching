# Einheit 28: Schreiben Sie einen Test, sehen Sie ihn scheitern, beheben Sie den Fehler

Nach jeder Änderung starten Sie das Programm, drücken ein paar Tasten und sehen nach: Geht es noch? Auf einer Maschine ist das
langweilig. Auf neun Maschinen macht es niemand. Seit Version 0.1.7 drückt die Retro Workbench die Tasten für Sie: Ein **Test** in
der Projektdatei sagt, welche Tasten, und welcher Text dann auf dem Bildschirm stehen muss. Einen zu schreiben dauert eine Minute.
Einen *guten* zu schreiben ist das Thema dieser Einheit: Sie schreiben den Test zuerst, sehen ihn scheitern, reparieren das
Programm und lernen, Grün genauso zu misstrauen wie Rot. Antworten kommen in `notes/28.md`.

**Wann:** nach B4 (Zweierkomplement), Einheit 20 (was einen Test gut macht) und Einheit 23 (die Projektdatei). Sie brauchen das
C64-Kit (ab v1.7), das ZX-Spectrum-Kit (ab v1.8) und das Atari-ST-Kit (ab v1.7), alle eingerichtet, und `../retro-workbench`.
Übung 8 braucht VS Code mit der Workbench ab 0.1.7 (`tools/prepare.sh --workbench` holt die neueste). Bleiben Sie für alle
Befehle im Kursordner und in **einem** Terminal: Spätere Übungen benutzen `P`, `t` und `add`.

## Wie ein Test aussieht

```json
{ "name": "counts a treasure", "keys": "type A", "ms": 1500, "expect": ["SCORE 10000"], "not": ["ERROR"] }
```

- `keys`: was gedrückt wird, sobald das Programm läuft. Ohne `keys` sieht der Test nur den ersten Bildschirm an.
- `ms`: wie lange das Programm Zeit für seine Antwort hat (1500, wenn Sie nichts angeben).
- `expect`: Texte, die alle auf dem Bildschirm stehen müssen. `not`: Texte, die nicht dort stehen dürfen. `"/.../"` ist ein regulärer
  Ausdruck.
- `machines`: nur diese Maschinen. Ohne die Angabe alle.

Groß- und Kleinbuchstaben zählen gleich, und jede Folge von Leerzeichen und Zeilenenden zählt als *ein* Leerzeichen. **Rot** heißt
gescheitert, **grün** heißt bestanden.

## Übung 1 - zwei grüne Tests

```sh
P=$PWD/sandbox/u28/treasure
mkdir -p $P/devkits
for k in c64-and-fujinet zx-spectrum-and-spectranet atari-st-and-sting; do ln -sfn ../../../../../development-kit-$k $P/devkits/; done
for k in $P/devkits/*; do make -s -C $k new DIR=$P NAME=treasure > /dev/null; done
cat > $P/core/main.c <<'END'
/* Every key finds a treasure: 10000 points. */
#include "retro_platform.h"

int score;

void print_number(long n)
{
    static char text[12];
    unsigned char i = 11;

    if (n < 0) {
        rp_print("-");
        n = -n;
    }
    do {
        text[--i] = '0' + (char)(n % 10);
        n /= 10;
    } while (n);
    rp_print(text + i);
}

void found(void)
{
    score += 10000;
}

int main(void)
{
    rp_init();
    rp_clear();
    rp_print("TREASURE HUNT\nPRESS KEYS\n");
    score = 0;
    while (rp_wait_key() != RP_KEY_ENTER) {
        found();
        rp_print("SCORE ");
        print_number(score);
        rp_print("\n");
    }
    rp_exit();
    return 0;
}
END
cat > $P/retroworkbench.json <<'END'
{
  "retroworkbench": "0.1",
  "name": "Treasure",
  "machines": {
    "zx-spectrum": { "dir": "platforms/zx-spectrum", "build": "make", "program": "platforms/zx-spectrum/treasure.tap" },
    "c64":         { "dir": "platforms/c64",         "build": "make", "program": "platforms/c64/treasure.prg" },
    "atari-st":    { "dir": "platforms/atari-st",    "build": "make", "program": "platforms/atari-st/build/TREASURE.TOS" }
  },
  "tests": [
    { "name": "says what to do", "expect": ["PRESS KEYS"] },
    { "name": "counts a treasure", "keys": "type A", "expect": ["SCORE 10000"] }
  ]
}
END
t() { ../retro-workbench/extension/tools/node.sh tools/project_tests.js $P "$@"; }
t
```

`t` baut das Programm für alle drei Maschinen und führt die Tests aus, mit dem Code der Workbench, aber im Terminal. `t c64` tut
das für eine Maschine. Eine Runde dauert jetzt eine halbe Minute, mit allen fünf Tests über eine Minute.

Alles grün. Schreiben Sie auf, was diese zwei Tests *beweisen*, und drei Dinge, die sie nicht beweisen.

## Übung 2 - zuerst der Test

Die Spielregeln sagen: **Nach vier Schätzen steht der Punktestand auf 40000.** Suchen Sie keinen Fehler im Programm. Machen Sie aus der
Regel einen Test, auf Papier: name, keys, expect. Vergleichen Sie ihn dann mit diesem hier, und tragen Sie ihn in die Projektdatei ein:

```sh
add() { sed -i "s|^  \"tests\": \[\$|&\n    $1,|" $P/retroworkbench.json; }
add '{ "name": "four treasures", "keys": "type ABCD", "expect": ["SCORE 40000"] }'
t
```

Bevor Sie RETURN drücken: Was erwarten Sie auf jeder Maschine? Lesen Sie dann die roten: Was fehlte, und was stand stattdessen auf dem
Bildschirm? Das Programm ist auf allen drei Maschinen dieselbe Datei, und eine davon ist grün. Welche, und warum? (B4: Was ist die
größte Zahl in 16 Bits mit Vorzeichen? Wie viele Bits hat ein `int` auf jeder Maschine?)

## Übung 3 - grün machen, mit so wenig wie möglich

```sh
sed -i 's/^int score;/unsigned int score;/' $P/core/main.c
t
```

Ein Wort. Warum reicht das für 40000? Bis zu wie vielen Schätzen reicht es auf dem C64, und was kommt danach? Warum laufen auch die
*alten* Tests noch einmal, obwohl niemand sie angefasst hat?

## Übung 4 - ein Test, der zu früh grün ist

Eine neue Regel: **Der Punktestand bleibt bei 60000 stehen. Weitere Schätze ändern ihn nicht.** Das Programm weiß von dieser Regel noch
nichts. Also muss ein Test dafür rot sein:

```sh
add '{ "name": "stops at 60000", "keys": "type ABCDEFGH", "expect": ["SCORE 60000"] }'
t
```

Acht Tasten, und überall grün. Was sagt das über den Test? Schreiben Sie alle acht Zeilen auf, die der C64 jetzt auf dem Bildschirm haben
muss, und finden Sie die, die den Test getäuscht hat.

Wie sieht der Bildschirm aus, wenn die Regel *eingehalten* wird? Sagen Sie es so, dass nur das richtige Programm es schafft:

```sh
sed -i 's|"expect": \["SCORE 60000"\]|"expect": ["/SCORE 60000 SCORE 60000 SCORE 60000/"]|' $P/retroworkbench.json
t
```

Rot auf allen dreien, aus dem richtigen Grund. Vergleichen Sie die letzten zwei Zeilen von C64 und ST: Woher kommt die 4464?
Jemand schlägt stattdessen `"not": ["SCORE 70000"]` vor. Auf welchen Maschinen wäre dieser Test grün gewesen, ohne die Regel im Programm?

## Übung 5 - eine halbe Reparatur

```sh
sed -i 's/^    score += 10000;/&\n    if (score > 60000u)\n        score = 60000u;/' $P/core/main.c
sed -n '/^void found/,/^}/p' $P/core/main.c
t
```

Lesen Sie es laut vor: „10000 dazu; wenn das mehr als 60000 ist, mach 60000 daraus." Es klingt richtig, und der ST stimmt zu. Spielen Sie den
siebten Schatz auf Papier für den C64 durch: Was steht in `score` im Moment des `if`? Ändern Sie dann die Reihenfolge:

```sh
sed -i '/^    score += 10000;/,/score = 60000u;/c\    if (score < 60000u)\n        score += 10000;' $P/core/main.c
sed -n '/^void found/,/^}/p' $P/core/main.c
t
```

Hätten Sie nur den ST auf dem Tisch: Wann hätten Sie von der ersten Fassung erfahren, und von wem?

## Übung 6 - wer prüft die Tests?

Alles ist grün. Würden die Tests es merken, wenn morgen jemand das Programm kaputt macht? Machen Sie es selbst kaputt (Einheit 20:
Mutationen), viermal. Der Spectrum reicht dafür:

```sh
cp $P/core/main.c $P/good.c
try() { echo "== $1"; sed -i "$1" $P/core/main.c; cmp -s $P/core/main.c $P/good.c && echo "nothing changed"; t zx-spectrum | grep '^zx'; cp $P/good.c $P/core/main.c; }
try 's/^unsigned int score;/int score;/'
try 's/score < 60000u/score <= 60000u/'
try 's/    score = 0;/    score = 10000;/'
try 's/!= RP_KEY_ENTER/!= 0/'
```

Sagen Sie vor jedem Lauf voraus: Welche Tests werden rot? Machen Sie eine Tabelle, Tests nebeneinander, kaputte Programme untereinander.
Im dritten bleibt „four treasures" grün, obwohl jeder Punktestand falsch ist: Warum? Und welches kaputte Programm bemerkt niemand?

Der fehlende Test: ENTER beendet das Spiel, also findet eine Taste danach nichts mehr.

```sh
add '{ "name": "ENTER ends the game", "keys": "type A; key RETURN; type B", "expect": ["SCORE 10000"], "not": ["SCORE 20000"] }'
try 's/!= RP_KEY_ENTER/!= 0/'
t
```

Jetzt wird das kaputte Programm erwischt. Aber das richtige Programm ist auf dem ST rot. Sehen Sie sich seinen Bildschirm an: Wo ist der
ST? Wer hat hier unrecht, das Programm oder der Test? Zwei Auswege:

1. `expect` weglassen und nur `not` behalten. Probieren Sie es im Kopf mit einem Programm, das beim Start abstürzt und gar nichts zeigt.
2. Diesen Test nur dort ausführen, wo der letzte Bildschirm stehen bleibt:

```sh
sed -i '/ENTER ends the game/s/"keys"/"machines": ["zx-spectrum", "c64"], "keys"/' $P/retroworkbench.json
t
```

Was verlieren Sie beim zweiten? Schreiben Sie das als einen ehrlichen Satz für die README des Projekts auf.

## Übung 7 - rot, und das Programm ist richtig

Ein Test kann rot sein, weil das Programm falsch ist, weil der Test falsch ist oder weil das *Werkzeug* falsch ist. In dieser Kopie des
Spiels dauert das Graben zwei Sekunden, mit Absicht:

```sh
Q=$PWD/sandbox/u28/slow
rm -rf $Q; cp -r $P $Q
sed -i '/ENTER ends\|stops at\|says what/d' $Q/retroworkbench.json
sed -i 's/^        found();/        dig();\n&/; s/^int main(void)/\/* Digging takes two seconds. *\/\nvoid dig(void)\n{\n    unsigned int start = rp_clock();\n\n    while ((unsigned int)(rp_clock() - start) < 2 * RP_HZ)\n        ;\n}\n\n&/' $Q/core/main.c
slow() { ../retro-workbench/extension/tools/node.sh tools/project_tests.js $Q "$@"; }
slow
```

Wie viel Zeit gibt ein Test ohne `ms` dem Programm, und wie viel braucht viermal Graben? Ein Test ist vielleicht auf manchen Maschinen
sogar grün: Die Emulatoren sehen nicht genau im selben Moment hin. Würden Sie sich darauf verlassen? Geben Sie beiden Tests genug Zeit:

```sh
sed -i 's/"keys": "type A",/"keys": "type A", "ms": 4000,/; s/"keys": "type ABCD",/"keys": "type ABCD", "ms": 10000,/' $Q/retroworkbench.json
slow
```

Eine Maschine ist immer noch rot, und mehr Zeit hilft ihr nicht: Probieren Sie `"ms": 20000`, wenn Sie mögen. Wohin gehen die Tasten, die Sie
tippen, während das Programm gräbt? (C64 und ST haben etwas, das der Spectrum nicht hat.) Ist *dieses* Rot also die Schuld des
Tests, oder sagt es Ihnen etwas über das Spiel?

Ein echter Fall, vom Tag, bevor diese Einheit entstand. Der letzte Test vor dem Release 0.1.7 der Workbench war rot: Auf dem C64 stand
`LOADING` statt des Programmtextes. Programm richtig, Test richtig. Noch einmal gestartet, wäre er wahrscheinlich grün gewesen. Stattdessen
wartete das Release. `make shot` im C64-Kit hatte die Zeit nach der Uhr des *PCs* gezählt, und auf einem beschäftigten PC kam das Bild, bevor
der C64 fertig geladen hatte. Seit `v1.7` zählt das Kit die eigene Zeit des C64. Was wäre bei „noch mal starten, bis es grün ist"
passiert?

## Übung 8 - dasselbe in der Workbench

Öffnen Sie `sandbox/u28/treasure` in VS Code mit der Workbench und vertrauen Sie dem Ordner.

1. **Verify**. Wo erscheinen die Ergebnisse der Tests auf der Karte jeder Maschine?
2. Bauen Sie die halbe Reparatur aus Übung 5 von Hand wieder in `core/main.c` ein, speichern Sie, und noch einmal **Verify**. Lesen Sie die
   roten Karten. Welche Maschine lässt Sie diesmal im Dunkeln?
3. Öffnen Sie die Ansicht **Probleme** (Problems) und klicken Sie auf den Eintrag des gescheiterten Tests. Wohin führt er Sie, und warum
   dorthin und nicht in `main.c`?
4. Reparieren Sie das Programm und führen Sie Verify aus, bis alles grün ist. Fügen Sie dann einen eigenen Test für eine Regel hinzu, die *Sie*
   sich ausdenken. Sehen Sie ihn zuerst rot.
5. **Run the tests** im Menü einer Maschine tut weniger als Verify. Was lässt es aus, und wann ist das nützlich, wann gefährlich?

## Kontrollfragen

1. Warum sollten Sie einen neuen Test einmal scheitern sehen, bevor Sie ihm trauen?
2. „SCORE 60000" stand auf dem Bildschirm, und die Regel war trotzdem verletzt. Was ist die allgemeine Lehre für `expect`?
3. Warum ist ein Test nur mit `not` schwach?
4. Die halbe Reparatur war auf dem ST richtig und auf dem C64 falsch. Was genau ist anders?
5. Ein Test ist rot. Nennen Sie die drei möglichen Schuldigen und eine Frage, die sie unterscheidet.
6. Was ist falsch daran, einen roten Test zu wiederholen, bis er grün ist?
7. Mehr als den Text des Bildschirms sehen diese Tests nicht. Nennen Sie zwei Fehler in einem Spiel, die sie nie finden.

## Wenn Sie nicht weiterkommen

`../retro-workbench/extension/README.md` (suchen Sie nach `tests`), der Kommentar am Anfang von
`../retro-workbench/extension/src/tests.js` (wie ein Test abläuft) und `tools/project_tests.js` hier (der Befehl `t`). „The name is
there twice" heißt, dass `add` zweimal lief: Nehmen Sie eine der beiden Zeilen aus `retroworkbench.json` heraus.
