# Einheit 18: Tags und Releases - „was genau haben wir getestet?"

Ein Kit ändert sich jede Woche: eine neue Emulator-Version, eine Korrektur, ein neues Beispiel. Wer es an
einem Dienstag herunterlädt, bekommt vielleicht einen Stand, den nie jemand von Grund auf gebaut hat.
Deshalb hat jedes Kit **Tags**: `v1.0`, `v1.1`, ... Jeder markiert einen **getesteten Stand**: das Kit
zusammen mit genau den Werkzeug-Versionen, die sein Setup baut, geprüft mit `make check` auf einem frischen
Rechner. **Get kits** in der Workbench und `get-kits.sh` holen nie den neuesten Stand, nur den neuesten
Tag. Die Retro Workbench selbst kommt als **Release** auf GitHub: eine Datei zum Herunterladen plus eine
Prüfsumme, die beweist, dass sie heil angekommen ist. Antworten kommen in `notes/18.md`.

**Wann:** nach Einheit 3 (Git-Grundlagen, die Sandbox). Alles passiert in `sandbox/`, mit lokalen Kopien.
Übung 6 braucht das Internet, die anderen nicht.

**Sie brauchen einen Git-Namen** für Übung 4 (annotierte Tags speichern, wer sie gemacht hat). Wenn
`git config user.name` nichts ausgibt, siehe Einheit 3 oder fragen Sie den Trainer.

## Commits, Branches, Tags

- Ein **Commit** ist ein gespeicherter Stand, benannt nach seinem Hash (`db80be4...`). Er ändert sich nie.
- Ein **Branch** (`main`) ist ein Name, der *wandert*: Jeder neue Commit nimmt ihn mit.
- Ein **Tag** (`v1.1`) ist ein Name, der *bleibt*: Er zeigt auf einen Commit, für immer. Einen Tag
  verschiebt man nicht. Wenn jemand ihn schon geholt hat, heißt Verschieben, dass zwei Leute
  verschiedene `v1.1` haben.

Zwei Arten von Tags:

| | leichtgewichtig | annotiert |
|---|---|---|
| gemacht mit | `git tag v1.1` | `git tag -a v1.1 -m "Nachricht"` |
| ist | nur ein Name für einen Commit | ein eigenes Objekt: wer, wann, eine Nachricht, und der Commit |
| `git cat-file -t` | `commit` | `tag` |
| benutzt von | GitHub, wenn ein Release seinen Tag anlegt | den Kits: Die Nachricht listet die getesteten Versionen |

## Der Tag eines Kits, gelesen

```
$ git show v1.1 --no-patch
tag v1.1
Tagger: joergr72idb <...>
Date:   Sat Dec 26 12:11:04 2026 +0100

v1.1: tested set (2026-12-26)

Only change since v1.0: the setup scripts stop when run as root or with sudo
...
Built from these versions (make versions):

CPCSyntaxError: v0.16.0
fujinet-network-cpc: c7592dd
idsk: v0.20
rasm: v3.3.3
SDCC: 4.5.0
```

Hier wird auf zwei Ebenen festgenagelt. Das Setup-Skript legt jedes Werkzeug fest, das es herunterlädt
(`RASM_TAG=v3.3.3`, `FNCPC_REV=c7592dd` oben in `tools/setup-linux.sh`). Der Tag des Kits legt das
Setup-Skript fest. Ein Tag legt also alles fest, bis zum letzten Werkzeug. `make versions` zeigt, was
wirklich gebaut ist, und diese Liste steht in der Nachricht des Tags.

## Wie „der neueste Tag" gefunden wird

`get-kits.sh` fragt den Server nach seinen Tags, ohne etwas herunterzuladen, und sortiert sie dann:

```sh
git ls-remote --tags --refs URL | sed 's#.*refs/tags/##' \
    | grep -E '^v[0-9]+(\.[0-9]+)*$' | sort -V | tail -1
```

- `ls-remote --tags --refs`: die Tags, ohne die `^{}`-Zeilen (Übung 2 zeigt, was das ist).
- `grep`: nur Namen wie `v1`, `v1.2`, `v1.2.3`. Ein Tag wie `test` oder `v2-beta` zählt nie.
- `sort -V`: **Versions**-Sortierung. Ein einfaches `sort` vergleicht Buchstaben, und `v1.10` käme vor
  `v1.9`.

Dann klont es und checkt den Tag aus. Danach steht der Klon auf einem **losgelösten HEAD** (*detached
HEAD*): kein Branch, nur ein Commit. Zum Benutzen eines Kits ist das in Ordnung. Zum Ändern geht man
erst auf einen Branch zurück (`git switch main`).

## Ein Release und seine Prüfsumme

Ein **Release** auf GitHub ist ein Tag plus Dateien zum Herunterladen (*Assets*) plus Notizen. Das
Release `v0.1.0` der Workbench hat zwei Assets: `retro-workbench-0.1.0.vsix` (die Erweiterung) und
`SHA256SUMS`:

```
30db7147b2845ef498aaa7c49e119dc873920715fc254b39dc7570bb190b5850  retro-workbench-0.1.0.vsix
```

SHA-256 macht aus jeder Datei 64 Hex-Ziffern. Ändern Sie ein Bit der Datei, und etwa die Hälfte der 256
Bits ändert sich: Fast jede Ziffer ist anders. `get-workbench.sh` lädt beides herunter und startet
`sha256sum -c`: Wenn die Datei abgeschnitten, beschädigt oder ausgetauscht wurde, hält es an. Eine
Prüfsumme vom *selben* Ort wie die Datei beweist „heil angekommen". Sie beweist nicht „von der richtigen
Person gemacht": Dafür bräuchte man eine Signatur.

**Eine Geschichte vom 2026-12-26:** Der macOS-Test brachte Korrekturen, nachdem `v0.1.0` schon
veröffentlicht war. Das Release wurde gelöscht, die korrigierte `.vsix` gebaut und das Release unter
derselben Nummer neu angelegt. Der Tag wanderte also zum neuen Commit, und die Prüfsumme änderte sich.
Das war vertretbar, weil das Repository noch privat war und niemand sonst eine Kopie hatte. Ist es
einmal öffentlich, bekommt eine Korrektur eine neue Nummer (`v0.1.1`), und `v0.1.0` bleibt, was es war.
Genau das geschah am selben Abend: `v0.1.1` brachte die Korrektur für Kits, die per Link in `devkits/`
liegen (Einheit 23), und `releases/latest` zeigt seitdem darauf.

## Übung 1 - die Tags lesen (nur lesen)

```sh
K=../development-kit-cpc-and-m4
git -C $K tag -n1 --sort=v:refname
git -C $K show v1.1 --no-patch
```

Welche Tags hat das CPC-Kit, und wann wurden sie gemacht? Welche Werkzeug-Versionen listet `v1.1`?
Finden Sie dieselben Versionen oben in `$K/tools/setup-linux.sh`.

## Übung 2 - was der Server erzählt, und die `^{}`-Zeilen

```sh
git ls-remote --tags $K
git ls-remote --tags --refs $K
git -C $K cat-file -t v1.1
git -C $K rev-parse v1.1 v1.1^{commit}
```

Sagen Sie vorher: Wie viele Zeilen gibt jedes `ls-remote` aus? Das erste hat zusätzliche Zeilen, die auf
`^{}` enden. Vergleichen Sie ihre Hashes mit der Ausgabe von `rev-parse`. Was ist der erste Hash von
`v1.1`, und was der `^{}`-Hash? (Ein lokaler Ordner funktioniert hier wie eine URL: `ls-remote` ist das
egal.)

## Übung 3 - dem Log trauen, nicht der Nachricht

Die Nachricht von `v1.1` sagt: „Only change since v1.0: the setup scripts stop when run as root". Prüfen
Sie es:

```sh
git -C $K log --oneline v1.0..v1.1
git -C $K diff --stat v1.0 v1.1
```

Stimmt die Nachricht? Was hat sich noch geändert? Warum ist eine Nachricht, die ein Mensch geschrieben hat,
weniger verlässlich als `git log`? Schreiben Sie einen Satz, was die Nachricht hätte sagen *sollen*.

## Übung 4 - ein Klon auf einem Tag, und eigene Tags

```sh
mkdir -p sandbox/u18
git clone -q $K sandbox/u18/cpc
cd sandbox/u18/cpc
git describe --tags
git -c advice.detachedHead=false checkout -q v1.0
git status | head -1
grep -c RETRO_ALLOW_ROOT tools/setup-linux.sh
git checkout -q v1.1
grep -c RETRO_ALLOW_ROOT tools/setup-linux.sh
git switch main
```

Sagen Sie die beiden `grep`-Zahlen vorher. Was sagt `git status` auf einem Tag? Dann machen Sie je einen
Tag jeder Art und vergleichen:

```sh
git tag mine-light
git tag -a mine-annotated -m "my first annotated tag"
git cat-file -t mine-light
git cat-file -t mine-annotated
git cat-file -p mine-annotated
git tag --contains 78abc18
cd ../../..
```

Was beantwortet `--contains`, und warum steht `v1.0` nicht in seiner Liste?

## Übung 5 - Versions-Sortierung

```sh
printf 'v1.9\nv1.10\nv1.2\nv2.0\n' | sort
printf 'v1.9\nv1.10\nv1.2\nv2.0\n' | sort -V
printf 'v1.9\nv1.10\nv1.2\nv2.0\ntest\nv2.1-beta\n' | grep -E '^v[0-9]+(\.[0-9]+)*$' | sort -V | tail -1
```

Sagen Sie jede Ausgabe vorher. Welchen Tag würde `get-kits.sh` in der letzten Zeile nehmen, und warum
nicht `v2.1-beta`? Die Workbench macht dasselbe in JavaScript (`newestTag` in
`../retro-workbench/extension/src/getkits.js`): Finden Sie die Zeile, die aus `v1.10` Zahlen macht.

## Übung 6 - eine Prüfsumme, absichtlich kaputt (der letzte Teil braucht das Internet)

```sh
cd sandbox/u18
printf 'hello\n' > a.txt
sha256sum a.txt > SHA256SUMS
cat SHA256SUMS
sha256sum -c SHA256SUMS
printf 'hellp\n' > a.txt
sha256sum -c SHA256SUMS; echo "exit code: $?"
```

Ein Buchstabe hat sich geändert: Wie viele der 64 Ziffern werden sich ändern? Jetzt das echte Release:

```sh
R=https://github.com/joergr72idb/retro-workbench/releases/download/v0.1.0
curl -sfLO $R/SHA256SUMS
curl -sfLO $R/retro-workbench-0.1.0.vsix
sha256sum -c SHA256SUMS
cd ../..
```

Warum nennt `R` den Tag `v0.1.0` und nicht `latest`? (Probieren Sie `latest` mit diesem `.vsix`-Namen.) Was
müsste jemand tun, um die `.vsix` gegen eine schlechte auszutauschen, *ohne* dass `sha256sum -c` es merkt? Was sagt Ihnen das darüber, woher eine Prüfsumme kommen sollte?

## Kontrollfragen

1. Was ist der Unterschied zwischen einem Branch und einem Tag? Warum darf ein Tag nie wandern, wenn andere
   ihn schon haben?
2. Was legt der Tag eines Kits fest, und was legt das Setup-Skript fest? Warum legt ein Tag alles fest?
3. Warum benutzt `get-kits.sh` `sort -V` und ein `grep`, und nicht einfach die letzte Zeile von `ls-remote`?
4. Übung 3: Die Nachricht des Tags stimmte nicht ganz. Was würden Sie prüfen, bevor Sie einer
   Release-Notiz trauen?
5. Was beweist eine passende SHA-256-Prüfsumme, und was beweist sie nicht?
6. Das Release der Workbench wurde ein zweites Mal unter derselben Nummer angelegt. Wann ist das
   vertretbar, und was sollte stattdessen passieren, wenn ein Projekt öffentlich ist?

## Wenn Sie nicht weiterkommen

`git help tag`, `git help ls-remote`, der Teil „Tags" in der README eines Kits
(`../development-kit-cpc-and-m4/README.md`) und `../retro-getting-started/get-kits.sh` (die Funktion, die
den Tag wählt). Schreiben Sie den Befehl und seine Ausgabe auf.
