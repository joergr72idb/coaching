# Einheit 17: Root, sudo und „Permission denied" - warum die Setups nicht als root laufen

Im Dezember 2026 wurden die Kits unter Windows getestet, in WSL. Beim ersten Versuch liefen die Setups
mit `sudo`. Das klappte, einmal, und jeder spätere Lauf als normaler Benutzer wäre mit „Permission
denied" gescheitert. Später am selben Tag stellte sich heraus, dass eine WSL-Shell root war, ohne dass
jemand `sudo` getippt hatte (die Eingabeaufforderung endete mit `#`). Noch am selben Tag bekam jedes
Setup-Skript eine Prüfung, die es anhält, wenn es als root läuft. Diese Einheit erklärt, warum:
Benutzer, Dateibesitzer, was `sudo` wirklich tut, und wie man sieht, ob man root ist. Antworten
kommen in `notes/17.md`.

**Wann:** bevor Sie selbst das Setup eines Kits starten. Nach Einheit 4 passt gut.

**Nichts in dieser Einheit braucht `sudo`.** Alles passiert in `sandbox/`, mit Ihren eigenen Dateien.

## Benutzer und Besitzer

Linux kennt jeden Benutzer an einer Nummer, der **User-ID** (uid). **root** hat die uid **0**: der
Administrator, der alles darf. Ihr eigenes Konto hat meist die uid 1000.

Jede Datei und jeder Ordner hat einen **Besitzer** (einen Benutzer) und **Rechte-Bits** für drei
Gruppen: den Besitzer, die Gruppe der Datei, alle anderen. Jede bekommt **r** (lesen), **w**
(schreiben), **x** (ausführen; bei einem Ordner: hineingehen).

```
$ ls -l
drwxr-xr-x  2 anna anna  4096 Dec 26 10:00 build
-rw-r--r--  1 anna anna   812 Dec 26 10:00 Makefile
^^^^^^^^^^    ^^^^ ^^^^
Typ + Bits    Besitzer Gruppe
```

`rwxr-xr-x`: Der Besitzer darf alles, die anderen dürfen nur lesen und hineingehen. Nur der Besitzer
(und root) darf die Bits ändern (`chmod`).

**Was Sie löschen dürfen, hängt vom Ordner ab, nicht von der Datei.** Löschen heißt, die Namensliste
des Ordners zu ändern: Sie brauchen **w** auf dem Ordner. Eine schreibgeschützte Datei in Ihrem
eigenen Ordner können Sie löschen. Eine Datei in einem Ordner, in den Sie nicht schreiben dürfen,
nicht, auch wenn sie Ihnen gehört.

## Was `sudo` tut

`sudo BEFEHL` startet einen Befehl **als root**. Es fragt nach *Ihrem* Passwort (Sie müssen in der Gruppe
`sudo` sein), schreibt den Befehl ins Systemprotokoll und führt ihn dann mit uid 0 aus. Alles, was der
Befehl anlegt, **gehört dann root**: die Dateien, die Ordner, auch die Caches in Ihrem Home-Ordner (pip,
meson, Git-Einstellungen).

Deshalb rufen die Setups `sudo` nie selbst auf. Sie prüfen, welche Pakete fehlen, geben **eine
Zeile** zum Kopieren aus (`sudo apt install ...`) und halten an. Nur `apt` braucht root, weil es nach
`/usr` schreibt, und das gehört root. Das Kit selbst liegt in Ihrem eigenen Ordner und braucht überhaupt kein root.

## Was bei `sudo tools/setup-linux.sh` schiefgeht

```
sudo tools/setup-linux.sh        # der erste Lauf: klappt (root darf alles)
  -> opt/, src/, build/ gehören jetzt root
make                             # am nächsten Tag, als Sie selbst
  -> "Permission denied": build/ gehört root, Sie dürfen nicht hineinschreiben
tools/setup-linux.sh             # ein Update, als Sie selbst
  -> "Permission denied" in src/ und opt/
```

Der Ausweg braucht wieder root: `sudo chown -R "$USER": ORDNER` gibt Ihnen alles zurück. Besser, es
gar nicht so weit kommen zu lassen.

**WSL** (Linux in Windows) hat eine eigene Falle: Wenn Ubuntu ohne Benutzer eingerichtet oder mit
`wsl -u root` gestartet wurde, ist jede Shell root, ohne dass jemand `sudo` tippt. Die
Eingabeaufforderung zeigt es:

```
anna@notebook:~$      <- $: ein normaler Benutzer
root@notebook:~#      <- #: root
```

Die Abhilfe in der Windows-PowerShell: `wsl --manage Ubuntu --set-default-user anna`. Oder erst einen
Benutzer anlegen (`adduser anna`, dann `usermod -aG sudo anna`).

## Die Prüfung in jedem Setup

Seit 2026-12-26 beginnen alle 18 Setups der Kits, `get-kits.sh` und `get-workbench.sh` so, direkt nach
`set -e`:

```sh
if [ "$(id -u)" = 0 ] && [ "${RETRO_ALLOW_ROOT:-}" != 1 ]; then
    echo "Please run this as your normal user, not as root or with sudo: files made as root block" >&2
    echo "every later run. Only the sudo lines this script prints (packages) need sudo." >&2
    echo "(A container that only has root: RETRO_ALLOW_ROOT=1.)" >&2
    exit 1
fi
```

- `id -u` gibt die uid aus: `0` heißt root.
- `RETRO_ALLOW_ROOT=1` ist der Ausweg für einen **Container**: Manche Container haben nur root, und sie
  werden nach Gebrauch weggeworfen. Es gibt keinen späteren Lauf als anderer Benutzer, also wird nichts
  blockiert.
- `>&2` schreibt in den Fehlerkanal, `exit 1` meldet dem Aufrufer „fehlgeschlagen". Die Workbench und `make` sehen das auch.

## Übung 1 - wer bin ich? (nur lesen)

```sh
id
id -u
whoami
ls -ld ~ . /usr /etc
```

Erst vorhersagen, dann ausführen: Welche uid haben Sie? Wem gehören Ihr Home-Ordner, dieser Ordner,
`/usr`? In welchen Gruppen sind Sie, und welche erlaubt `sudo`? Schauen Sie auf Ihre Eingabeaufforderung:
`$` oder `#`?

## Übung 2 - „Permission denied" ohne root

Ohne `sudo` können Sie keine Dateien anlegen, die root gehören, aber ein Ordner ohne **w** verhält sich
für Sie genauso:

```sh
mkdir -p sandbox/u17/kit/build
echo old > sandbox/u17/kit/build/old.o
chmod 555 sandbox/u17/kit/build          # r-x: wie ein Ordner, der jemand anderem gehört
touch sandbox/u17/kit/build/new.o
rm sandbox/u17/kit/build/old.o
```

Sagen Sie beide Ergebnisse zuerst vorher. Dann:

```sh
chmod 755 sandbox/u17/kit/build
chmod 444 sandbox/u17/kit/build/old.o    # die Datei schreibgeschützt, der Ordner wieder beschreibbar
echo more >> sandbox/u17/kit/build/old.o
rm -f sandbox/u17/kit/build/old.o
```

Welche der vier Befehle sind gescheitert? Schreiben Sie die Regel auf: Was braucht Löschen, was braucht
Schreiben?

## Übung 3 - die Prüfung, gefahrlos ausprobiert

Kopieren Sie die Prüfung aus einem echten Setup in ein kleines eigenes Skript. Testen Sie sie nie mit dem
Setup selbst:

```sh
mkdir -p sandbox/u17/fake
sed -n '/not as root/,/^fi/p' ../development-kit-cpc-and-m4/tools/setup-linux.sh > sandbox/u17/rootcheck.sh
echo 'echo "the setup would start here"' >> sandbox/u17/rootcheck.sh
sh sandbox/u17/rootcheck.sh; echo "exit code: $?"
```

Jetzt geben Sie sich als root aus. Das Skript fragt `id -u`, also geben Sie ihm ein `id`, das lügt, und
stellen es vorn in den `PATH`:

```sh
printf '#!/bin/sh\n[ "$1" = -u ] && echo 0 || exec /usr/bin/id "$@"\n' > sandbox/u17/fake/id
chmod +x sandbox/u17/fake/id
PATH=$PWD/sandbox/u17/fake:$PATH sh sandbox/u17/rootcheck.sh; echo "exit code: $?"
PATH=$PWD/sandbox/u17/fake:$PATH RETRO_ALLOW_ROOT=1 sh sandbox/u17/rootcheck.sh; echo "exit code: $?"
```

Sagen Sie Ausgabe und Exit-Code aller drei Läufe vorher. Warum funktioniert das falsche `id`? (Wo sucht
die Shell nach `id`?) Und warum heißt das, dass die Prüfung ein Sicherheitsgurt ist, kein Schloss?

## Übung 4 - gehört hier etwas root? (nur lesen)

```sh
find .. -maxdepth 3 ! -user "$(id -un)" 2>/dev/null | head
```

Das listet Dateien und Ordner neben diesem Kurs, die *nicht* Ihnen gehören, drei Ebenen tief. Was
erwarten Sie auf einem PC, auf dem alles richtig eingerichtet wurde? Wenn etwas auftaucht: Schreiben Sie
den Pfad auf, reparieren Sie es nicht selbst. Der Trainer repariert es mit `sudo chown`.

## Übung 5 - die sudo-Zeile eines Setups lesen

```sh
grep -n "sudo" ../development-kit-cpc-and-m4/tools/setup-linux.sh
```

Finden Sie die Zeile, die den `apt`-Befehl ausgibt. Ruft das Skript irgendwo selbst `sudo` auf? Warum,
glauben Sie, sind die Kits so geschrieben und nicht mit einem `sudo apt install` im Skript?

## Kontrollfragen

1. Was bedeutet uid 0, und wie sehen Sie, ob Ihre Shell root ist?
2. Sie haben gestern ein Setup mit `sudo` gestartet. Heute meldet `make` „Permission denied". Erklären
   Sie in zwei Sätzen, was passiert ist.
3. Warum dürfen Sie eine schreibgeschützte Datei in Ihrem eigenen Ordner löschen, aber nicht Ihre eigene
   Datei in einem Ordner, der root gehört?
4. Warum ist `RETRO_ALLOW_ROOT=1` in einem Container in Ordnung, auf Ihrem Notebook aber eine schlechte
   Idee?
5. Welcher eine Befehl im Setup eines Kits braucht wirklich root, und warum?

## Wenn Sie nicht weiterkommen

`man chmod`, `man sudo` und der Abschnitt zur Fehlersuche in `../retro-getting-started`
(GETTING-STARTED.md: „Permission denied"). Schreiben Sie auf, welcher Befehl welche Meldung gab.
