# Einheit 20: Testen in Schichten - was jede Art von Test finden kann

Die Retro Workbench hat 114 Unit-Tests, die in 5 Sekunden laufen, einen Integrationstest, der ein echtes VS
Code durch 25 Schritte steuert, und ein Testblatt, das ein Mensch auf einem Mac und unter Windows
abarbeitet. Jede Schicht fand Fehler, die die anderen übersahen. Beim ersten Lauf auf dem Mac fanden die
Unit-Tests den `/private/var`-Pfadfehler (Einheit 19). Das Testblatt fand, was kein Programm sah: eine
WSL-Shell, die root war, Kits, die als ZIP heruntergeladen waren, und eine Ansicht, die ein Refresh von Hand
brauchte. Diese Einheit handelt davon, warum man alle Schichten braucht, und wie man einen guten Test von
einem unterscheidet, der nur gut aussieht. Antworten kommen in `notes/20.md`.

**Wann:** nach Einheit 18 (der Code für den neuesten Tag wird hier getestet) und Einheit 1 (`make shot`).
Übung 4 braucht das gebaute Atari-Kit (`tools/prepare.sh --setup`). Die anderen Übungen brauchen nur den
Workbench-Ordner.

## Die Schichten

```
                 /\          ein Mensch mit einem echten Mac, einem echten   wenige, langsam, teuer;
                /  \         Windows (das Testblatt, Q1-Q8)                  sieht, woran keiner dachte
               /----\
              /      \       das Ganze, von Anfang bis Ende: ein echtes VS Code, echte Kits,
             /        \      Builds und Bildschirmfotos (itest.sh, make shot + sein Text)
            /----------\
           /            \    eine Funktion auf einmal, kein Fenster, keine Kits:
          /              \   114 Unit-Tests in 5 Sekunden (test.sh)          viele, schnell, billig
         /----------------\
```

| Schicht | In den Projekten | Dauer | Findet | Übersieht |
|---|---|---|---|---|
| **Unit** | `../retro-workbench/extension/tools/test.sh` (114 Tests) | 5 s | eine falsche Sortierung, einen schlechten Pfad, einen Parser, der eine Fehlerzeile falsch liest | ob VS Code die Funktion wirklich aufruft, ob das Kit wirklich baut |
| **Integration** | `extension/tools/itest.sh` (24 Schritte, 25 mit `RWB_VSIX=`) | Minuten, öffnet VS Code | die Teile zusammen: Kits gefunden, Builds, Bildschirmfotos, die Problems-Ansicht, die **installierte** `.vsix` | ein anderes Betriebssystem, die Fehler von Menschen |
| **Ende zu Ende, pro Kit** | `make check`, `make shot` + `build/shot.txt`, `tools/handsfree_test.sh` von RGB | Sekunden bis Minuten | das Programm läuft wirklich und zeigt den richtigen Text | ob der Text der *richtige* Bildschirm zur richtigen Zeit ist (Übung 4) |
| **von Hand** | `docs/TEST-macos-windows.md` (Q1-Q8 und die Schritte) | ein Abend | echte Rechner, echte Menschen: eine root-Shell, ein ZIP, eine verwirrende Meldung | alles, was nicht auf dem Blatt steht: und es kann nicht jeden Tag laufen |

Die Faustregel: **viele schnelle Tests unten, wenige langsame oben.** Jeder Fehler sollte so weit unten wie
möglich gefunden werden. Ein Fehler, den erst der Testabend findet, kostet einen Abend.

## Was einen guten Test ausmacht

- **Er scheitert, wenn der Code falsch ist.** Ein Test, der nie scheitert, testet nichts. Der einzige Beweis
  ist, den Code absichtlich kaputt zu machen und zuzusehen, wie der Test rot wird (Übung 2).
- **Er prüft das Ergebnis, nicht nur „kein Absturz".** `make shot` gibt 0 zurück, auch wenn der Bildschirm
  noch nicht fertig ist: Nur die Textprüfung merkt es (Übung 4).
- **Er ist schnell genug, um jedes Mal zu laufen.** Die Unit-Tests laufen vor jedem Commit. Ein
  Integrationstest läuft vor einem Release.
- **Er berührt nichts Echtes.** `itest.sh` startet VS Code mit eigenen Einstellungs- und
  Erweiterungsordnern. `tools/webtest.py` hier arbeitet in einer temporären Kopie. Keiner von beiden sieht je
  Ihr eigenes VS Code oder Ihre Notizen. (Einheit 4: Ein Test darf nie die Live-BBS erreichen.)
- **Er sagt, was schiefging.** `expected: 'v1.10', actual: 'v1.9'` ist ein Hinweis. „FAIL" allein nicht.

## Ein Unit-Test, gelesen

Aus `../retro-workbench/extension/test/unit/getkits.test.js` (der Code aus Einheit 18):

```js
test('newestTag: version tags only, numbers compared as numbers', () => {
  const ls = (...t) => t.map((x, i) => `${'a'.repeat(39)}${i}\trefs/tags/${x}`).join('\n');
  assert.strictEqual(g.newestTag(ls('v1.0', 'v1.10', 'v1.9', 'v1.2')), 'v1.10');
  assert.strictEqual(g.newestTag(ls('v1.0', 'v2', 'latest', 'nightly-v3.0', 'v1.5.1')), 'v2');
  assert.strictEqual(g.newestTag(ls('v1.0', 'v1.0.1')), 'v1.0.1');
  assert.strictEqual(g.newestTag(ls('latest', 'release-1')), null);
  assert.strictEqual(g.newestTag(''), null);
});
```

`ls(...)` baut eine falsche Ausgabe von `git ls-remote`: kein Netz, kein Git, kein Warten. Jedes `assert` ist
ein Fall: Eingabe, erwartete Ausgabe. Die Fälle sind so gewählt, dass sie falschen Code entlarven: `v1.10`
gegen `v1.9` (Sortieren als Text), `latest` und `nightly-v3.0` (keine Versions-Tags), eine leere Antwort.

## Übung 1 - die Unit-Tests laufen lassen

```sh
../retro-workbench/extension/tools/test.sh 2>&1 | tail -8
```

Wie viele Tests, wie viele bestehen, wie lange dauert es? (`tools/node.sh` nimmt ein `node`, wenn Sie eins
haben, sonst das Node in VS Code.) Würden Sie vor jedem Commit darauf warten?

## Übung 2 - den Code absichtlich kaputt machen

Arbeiten Sie an einer Kopie, nie am echten Repository:

```sh
mkdir -p sandbox/u20
cp -r ../retro-workbench/extension sandbox/u20/ext
cd sandbox/u20/ext
sed -i '/v3.0-beta/d' test/unit/getkits.test.js     # der Test, wie er vor dem 2026-12-26 war (Übung 3)
T="tools/node.sh --test --test-name-pattern newestTag test/unit/getkits.test.js"
$T 2>&1 | grep -E "ℹ (pass|fail)"
grep -n "const key = \|return (y\[i\]" src/getkits.js
```

**Mutation A:** die Umwandlung in Zahlen herausnehmen, sodass die Teile Text bleiben:

```sh
sed -i "s/split('.').map(Number)/split('.')/" src/getkits.js
$T 2>&1 | grep -E "ℹ (pass|fail)|expected|actual"
cp ../../../../retro-workbench/extension/src/getkits.js src/
```

**Mutation B:** die Teile als Text vergleichen, statt sie zu subtrahieren:

```sh
sed -i "s/return (y\[i\] || 0) - (x\[i\] || 0);/return String(y[i] || 0) < String(x[i] || 0) ? -1 : 1;/" src/getkits.js
$T 2>&1 | grep -E "ℹ (pass|fail)|expected|actual"
cp ../../../../retro-workbench/extension/src/getkits.js src/
```

**Mutation C:** das `$` am Ende des regulären Ausdrucks (Zeile 48) weglassen, sodass ein Tag nur noch wie eine
Version *beginnen* muss:

```sh
sed -i 's/(v\\d+(?:\\.\\d+)\*)\$\//(v\\d+(?:\\.\\d+)*)\//' src/getkits.js
grep -n 'refs\\/tags' src/getkits.js
$T 2>&1 | grep -E "ℹ (pass|fail)"
```

Sagen Sie jedes Ergebnis vorher. Eine Mutation wird gefunden. Zwei *überleben*, aus verschiedenen Gründen.
Zu A: Was macht JavaScript aus `'10' - '9'`? Ist A dann überhaupt ein Fehler? Zu C: Welcher Tag-Name würde
jetzt zählen, der nicht zählen sollte? Lassen Sie C für Übung 3 stehen.

## Übung 3 - die Lücke schließen

Mutation C hat überlebt, weil kein Test einen Tag wie `v3.0-beta` hat. Schreiben Sie einen, in der Kopie:

```sh
cat > test/unit/mine.test.js <<'EOF'
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const g = require('../../src/getkits');

const ls = (...t) => t.map((x, i) => `${'a'.repeat(39)}${i}\trefs/tags/${x}`).join('\n');

test('newestTag: a beta is not a version tag', () => {
  assert.strictEqual(g.newestTag(ls('v1.0', 'v3.0-beta')), 'v1.0');
});
EOF
tools/node.sh --test test/unit/mine.test.js 2>&1 | grep -E "ℹ (pass|fail)|expected|actual"
cp ../../../../retro-workbench/extension/src/getkits.js src/
tools/node.sh --test test/unit/mine.test.js 2>&1 | grep -E "ℹ (pass|fail)"
cd ../../..
grep -n "v3.0-beta" ../retro-workbench/extension/test/unit/getkits.test.js
```

Der neue Test muss am Mutanten scheitern und am echten Code bestehen. Erst dann beweist er etwas. Warum
beides? Fügen Sie einen eigenen Fall hinzu, der eine andere falsche Version von `newestTag` entlarven würde.

Diese Lücke war echt: Sie fiel beim Schreiben dieser Einheit auf, und die Workbench bekam dieselbe Art von
Test (Commit `8ad88fa`, die Zeile, die Übung 2 aus Ihrer Kopie entfernt hat). Das letzte `grep` zeigt sie.
Vergleichen Sie sie mit Ihrer: Was bringt ihr dritter Tag dazu?

## Übung 4 - ein Bildschirmfoto als Test

```sh
K=../development-kit-atari-xl-and-fujinet
make -s -C $K ports
make -s -C $K shot > /dev/null 2>&1; echo "make: exit $?"
grep -q "Hello from cc65" $K/build/shot.txt && echo PASS || echo FAIL
make -s -C $K shot SHOT_MS=500 > /dev/null 2>&1; echo "make: exit $?"
grep -q "Hello from cc65" $K/build/shot.txt && echo PASS || echo FAIL
make -s -C $K shot > /dev/null 2>&1
```

(Zuerst `make ports`, wie in Einheit 4: Es weigert sich, wenn etwas die Ports des Kits belegt.) Sagen Sie alle
vier Zeilen vorher. Was sagt der Exit-Code von `make` nach dem 500-ms-Foto, und was die Textprüfung? Was
hätte ein Test gemeldet, der nur den Exit-Code prüft? Und was würde `grep -q "READY"` beweisen, oder
`grep -q ""`?

## Übung 5 - was nur ein Mensch sieht (nur lesen)

Lesen Sie die Tabelle des schnellen Wegs (Q1-Q8) in `../retro-workbench/docs/TEST-macos-windows.md`. Dann
diese Befunde aus den echten Testläufen im Dezember 2026:

1. Beim ersten Lauf auf dem Mac berechnete der Code für neue Projekte `../../private/var/...` (Einheit 19).
2. Eine WSL-Shell war root, ohne dass jemand `sudo` getippt hatte (Einheit 17).
3. Die Kits waren als ZIP-Dateien heruntergeladen, nicht geklont: keine Tags, Ordner namens `...-main`.
4. Nachdem die Kits neu geholt waren, zeigte die Workbench-Ansicht keins, bis **Refresh** geklickt wurde.
5. Das Paket darf die Testdateien nicht enthalten. Nur die installierte `.vsix` zeigt das (`itest.sh` mit
   `RWB_VSIX=` prüft „tests were packed").
6. Die Setups wurden mit `sudo` gestartet (zu sehen im Shell-Verlauf in WSL): Die Anleitung hatte nicht
   gesagt, dass man das nicht tun soll.

Zu jedem: Welche Schicht hat es gefunden, oder hätte es finden können? Welche könnte ein Programm nie finden,
und warum? Zu Nummer 4: Schreiben Sie einen Satz für einen Test, der es künftig findet, und sagen Sie, in
welche Schicht er gehört.

## Kontrollfragen

1. Warum viele Unit-Tests und wenige Testabende, und nicht umgekehrt?
2. Mutation A hat überlebt. War der Test schlecht, oder war A kein Fehler? Wie unterscheiden Sie beides?
3. Warum muss ein neuer Test an kaputtem Code scheitern, bevor Sie ihm trauen?
4. `make shot` gab 0 zurück, aber der Bildschirm war falsch. Was sagt Ihnen das über Exit-Codes als Tests?
5. Warum benutzen `itest.sh` und `webtest.py` eigene Einstellungen oder eine temporäre Kopie, nie Ihre echten?
6. Nennen Sie einen Fehler aus diesem Kurs, den nur ein Mensch finden konnte.

## Wenn Sie nicht weiterkommen

`../retro-workbench/extension/test/unit/` (jeder Unit-Test, eine Datei pro Modul), der Kopf von
`extension/tools/itest.sh`, der Teil „Results so far" in `docs/TEST-macos-windows.md` und `tools/webtest.py`
in diesem Kurs. Schreiben Sie den Befehl, die Vorhersage und die Ausgabe auf.
