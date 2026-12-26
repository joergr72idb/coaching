# Einheit 19: Ein Skript, drei Systeme - Linux, macOS und WSL

Die Kits wurden unter Linux geschrieben und getestet. Im Dezember 2026 wurden sie auf einem Mac und unter
Windows (in WSL) ausprobiert. Danach brauchte jedes Kit Änderungen, obwohl die Programme selbst in
Ordnung waren. Kaputt gingen Kleinigkeiten, die auf jedem System anders sind: wo ein Ordner *wirklich*
liegt, ob `Unix` und `unix` derselbe Name sind, welche Optionen ein Befehl kennt, wie eine Zeile endet.
„Läuft bei mir" hieß genau das. Diese Einheit sammelt diese echten Fehler. Sie bauen jeden davon unter
Linux nach und lernen die Abhilfe. Antworten kommen in `notes/19.md`.

**Wann:** nach Einheit 17 (root, sudo) und Einheit 18 (Tags). Alles passiert in `sandbox/u19`. Nichts
braucht einen Mac oder Windows: Jede Übung ahmt das andere System unter Linux nach.

## Drei Systeme, eine Familie

| | Linux (Ubuntu) | macOS | Windows: WSL2 |
|---|---|---|---|
| was es ist | GNU-Werkzeuge auf dem Linux-Kernel | BSD-Werkzeuge auf Apples Kernel | ein echtes Ubuntu in einer kleinen virtuellen Maschine in Windows |
| `uname -s` | `Linux` | `Darwin` | `Linux` (der Kernel sagt `microsoft` in seiner Version) |
| Pakete | `sudo apt install` | `brew install` (Homebrew, ohne sudo) | `sudo apt install` |
| Dateinamen | `Unix` ≠ `unix` | `Unix` = `unix` (die Standard-Platte ignoriert Groß/klein) | in `~`: wie Linux; unter `/mnt/c`: wie Windows |
| das Setup der Kits | `tools/setup-linux.sh` | `tools/setup-macos.sh` | `tools/setup-linux.sh` |

macOS und Linux folgen beide POSIX, dem gemeinsamen Standard für Unix-artige Systeme. Ein Skript, das sich
an POSIX hält, läuft auf beiden. Ärger machen die *Extras*: GNU-Werkzeuge haben viele Optionen, die
BSD-Werkzeuge nicht haben, und umgekehrt.

## Wie die Kits die Systeme unterscheiden

In einem Makefile (das QL-Kit, `Makefile` Zeile 37):

```make
DARWIN  := $(filter Darwin,$(shell uname -s))
SETUP   := tools/setup-$(if $(DARWIN),macos,linux).sh
M68K_PKG := $(if $(DARWIN),brew install m68k-elf-binutils,sudo apt install binutils-m68k-linux-gnu)
```

`DARWIN` ist auf einem Mac `Darwin` und überall sonst leer. Jede Meldung, die sagt, was zu installieren
oder welches Setup zu starten ist, wählt daraus die richtigen Worte.

In einem Shell-Skript (`get-workbench.sh` in `../retro-getting-started`):

```sh
OS=$(uname -s)
WSL=
[ "$OS" = Linux ] && grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null && WSL=1

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
```

Linux hat `sha256sum`, macOS hat `shasum -a 256`. Beide geben denselben Hash aus. Die Funktion fragt
`command -v`, welches es gibt, und muss das System gar nicht kennen. Zu fragen, was *da ist*, ist oft
besser, als zu fragen, welches System es ist.

## Die Fehler, und was sie behoben hat

1. **Der Ordner, der woanders liegt** (die Workbench, `extension/src/newproject.js`, 2026-12-26). Unter
   macOS sind `/var` und `/tmp` Links auf `/private/var` und `/private/tmp`. `make` gibt den echten Pfad
   aus (`/private/var/...`), und die Workbench verglich ihn mit dem Pfad, den sie bekommen hatte
   (`/var/...`). Heraus kam ein „relativer" Pfad `../../private/var/...`. Die Unit-Tests fanden das beim
   ersten Lauf auf dem Mac: 4 Fehler. Abhilfe: *beide* Pfade erst in echte Pfade umwandeln
   (`fs.realpathSync`).
2. **Der Ordner, der ein Ziel ist** (das Setup des QL-Kits, qltools). `make unix` sollte die Unix-Version
   bauen. Auf der Platte des Mac *ist* der Ordner `Unix/` gleich `unix`, also sah make eine vorhandene Datei
   mit dem Namen des Ziels und sagte „ist bereits aktuell". Nichts wurde gebaut. Abhilfe: `make -C Unix`,
   das make im Ordner startet. (In eigenen Makefiles: `.PHONY: unix`.)
3. **Die Option, die es nicht gibt** (das QL-Kit, `tools/sqlux-ini.sh`). GNU `realpath --relative-to=DIR`
   gibt es im `realpath` von BSD nicht. Abhilfe: Pythons `os.path.relpath`. Python gibt es auf jedem
   System, das die Kits unterstützen.
4. **Der Compiler, der strenger ist** (das Amiga-Kit). Der C++-Compiler von macOS ist clang, nicht GCC. Er
   lehnte eine verengende Umwandlung in FS-UAE ab, die GCC durchgehen lässt (`-Wno-c++11-narrowing` half).
   Der Build von amiga-gcc selbst wollte einen echten GCC (`CC=gcc-12` aus Homebrew).
5. **Die Grafik, die ein Fenster will** (QL- und Amiga-Kit). `make shot` läuft ohne Fenster. Unter Linux
   macht das der *offscreen*-Treiber von SDL. Unter macOS gibt SDL3 jedem Fenster standardmäßig OpenGL, und
   offscreen hat keins: „Could not initialize OpenGL". Das QL-Kit schaltet das ab
   (`SDL_VIDEO_EXTERNAL_CONTEXT=1`, nur unter macOS). FS-UAE braucht OpenGL ohnehin, also öffnet das
   Amiga-Kit unter macOS stattdessen ein *verstecktes* Fenster.
6. **Die Pfade mit Leerzeichen** (WSL). Das Windows-VS-Code liegt in
   `/mnt/c/Users/NAME/AppData/Local/Programs/Microsoft VS Code/bin/code`. Ohne Anführungszeichen
   zerschneidet die Shell das an den Leerzeichen in drei Wörter. Abhilfe: jede Variable in
   Anführungszeichen (`"$CODE"`), immer.
7. **Die Windows-Platte** (WSL). Unter `/mnt/c/...` sieht alles nach `rwx` aus, `chmod` hält nicht, und es
   ist langsam. Die Anleitung sagt: Kits gehören in das Linux-Home (`~/retro`), nie unter `/mnt/c`.
8. **Die Zeilenenden** (Windows-Editoren, Git für Windows mit `core.autocrlf`). Windows beendet eine Zeile
   mit zwei Bytes, `\r\n` (CR LF), Linux mit einem, `\n`. Ein Skript, mit CR LF gespeichert, beginnt mit
   `#!/bin/sh\r`, und ein Programm namens `sh\r` gibt es nicht.

## Übung 1 - welches System bin ich? (nur lesen)

```sh
uname -s
uname -m
cat /proc/sys/kernel/osrelease
grep -qi microsoft /proc/sys/kernel/osrelease && echo "WSL" || echo "not WSL"
command -v sha256sum shasum
```

Was sagt jede Zeile? Was würden die erste und die vierte auf einem Mac ausgeben, und in WSL? Warum prüft
`get-workbench.sh` `uname -s` *und* `/proc/...`? Welcher Zweig der Funktion `sha256` läuft hier, und
welcher auf einem Mac?

## Übung 2 - sich als Mac ausgeben

Der Trick aus Einheit 17 noch einmal: ein `uname`, das lügt, vorn im `PATH`.

```sh
mkdir -p sandbox/u19/fake && cd sandbox/u19
printf '#!/bin/sh\n[ "$1" = -s ] && echo Darwin || exec /usr/bin/uname "$@"\n' > fake/uname
chmod +x fake/uname
printf 'DARWIN := $(filter Darwin,$(shell uname -s))\nSETUP  := tools/setup-$(if $(DARWIN),macos,linux).sh\nAPT    := $(if $(DARWIN),brew install,sudo apt install)\nshow:\n\t@echo "uname: $(shell uname -s)  DARWIN: [$(DARWIN)]  SETUP: $(SETUP)  packages: $(APT)"\n' > Makefile.os
make -s -f Makefile.os
PATH=$PWD/fake:$PATH make -s -f Makefile.os
```

Sagen Sie beide Zeilen vorher. Was gibt `$(filter Darwin,...)` zurück, wenn das Wort nicht da ist? Warum
ist ein leerer Wert für `$(if ...)` „falsch"?

## Übung 3 - der Ordner, der woanders liegt

Bauen Sie sich ein eigenes kleines `/private/var`: einen echten Ordner und einen Link darauf.

```sh
mkdir -p private/var/proj/kit
ln -s private/var var
cd var/proj
pwd
pwd -P
python3 -c 'import os; real = os.path.realpath("kit"); print(os.path.relpath(real, os.getcwd())); print(os.path.relpath(real, os.environ["PWD"]))'
cd ../..
```

Sagen Sie `pwd` und `pwd -P` vorher. Die Python-Zeile vergleicht den echten Pfad des Kits einmal mit dem
echten aktuellen Ordner und einmal mit dem Ordner, wie die Shell ihn nennt (`$PWD`). Welche Ausgabe ist
der Fehler der Workbench? Wie würden Sie ihn beheben?

## Übung 4 - der Ordner, der ein Ziel ist

```sh
mkdir -p mk && cd mk
printf 'unix:\n\t@echo building the unix version\n' > Makefile
make unix
mkdir Unix && make unix
mkdir unix && make unix
printf '.PHONY: unix\nunix:\n\t@echo building the unix version\n' > Makefile
make unix
cd ..
```

Sagen Sie alle vier `make`-Läufe vorher. Welcher zeigt, was auf dem Mac passiert ist? Welches `mkdir` hätte
es auf einem Mac schon kaputt gemacht? Was sagt `.PHONY` zu make?

## Übung 5 - `sed -i` auf zwei Systemen

```sh
printf 'colour\n' > s.txt
sed -i 's/colour/color/' s.txt; cat s.txt
sed -i '' 's/color/colour/' s.txt; echo "exit code: $?"; cat s.txt
```

Das zweite `sed` ist so, wie das BSD-`sed` von macOS es will: `-i` braucht ein Wort dahinter (die Endung
der Sicherungskopie, `''` = keine). Was macht GNU `sed` aus dem `''`? Schreiben Sie eine Form, die auf
beiden gleich funktioniert. (Tipp: `sed '...' s.txt > s.new && mv s.new s.txt`.)

## Übung 6 - der Pfad mit Leerzeichen

```sh
mkdir -p "win/Microsoft VS Code/bin"
printf '#!/bin/sh\necho "VS Code would open: $*"\n' > "win/Microsoft VS Code/bin/code"
chmod +x "win/Microsoft VS Code/bin/code"
CODE="$PWD/win/Microsoft VS Code/bin/code"
$CODE myproject; echo "exit code: $?"
"$CODE" myproject
```

Sagen Sie beide Läufe vorher. In wie viele Wörter zerschneidet die Shell das ungeschützte `$CODE
myproject`, und welches „Programm" versucht sie zu starten?

## Übung 7 - das unsichtbare `\r`

```sh
printf '#!/bin/sh\r\necho hello\r\n' > crlf.sh
chmod +x crlf.sh
./crlf.sh; echo "exit code: $?"
file crlf.sh
od -c crlf.sh | head -2
sed -i 's/\r$//' crlf.sh && ./crlf.sh
cd ../..
```

Was zeigt die Fehlermeldung am Ende von `/bin/sh`? Wo sehen Sie das `\r` in der Ausgabe von `od`? Was
entfernt die `sed`-Zeile?

## Kontrollfragen

1. Nennen Sie drei Wege herauszufinden, auf welchem System ein Skript läuft. Warum ist „gibt es dieses
   Werkzeug?" oft die bessere Frage?
2. Die Unit-Tests der Workbench fanden den `/private/var`-Fehler beim ersten Lauf auf dem Mac. Warum nicht
   unter Linux? Was sagt das über Tests auf nur einem System?
3. Warum baute `make unix` auf dem Mac nichts, und warum funktioniert `make -C Unix` überall?
4. Warum ist es eine gute Regel, jede `$VARIABLE` in einem Shell-Skript in Anführungszeichen zu setzen,
   auch wenn Sie „wissen", dass kein Leerzeichen darin ist?
5. Jemand klont ein Kit mit Git für Windows nach `C:\retro` und startet das Setup in WSL. Nennen Sie zwei
   Dinge, die schiefgehen werden.

## Wenn Sie nicht weiterkommen

`man uname`, `man realpath`, `man sed` (achten Sie auf die als GNU-Erweiterung markierten Optionen), die
`CLAUDE.md` des QL-Kits (ihre macOS-Zeile) und der Abschnitt zur Fehlersuche in
`../retro-getting-started/GETTING-STARTED.md`. Schreiben Sie den Befehl auf, was Sie erwartet haben und was
herauskam.
