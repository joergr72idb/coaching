# Einheit 21: Veröffentlichen - was man prüft, bevor es jeder sehen kann

Am 2026-12-26 wurden zwei Repositorys von privat auf öffentlich gestellt: die Retro Workbench und die
Getting-started-Anleitung. Vor dem Umschalten gab es eine Checkliste: Stimmen die Dokumente noch, wer steht
in den Commits, passt die Beschreibung. Nach dem Umschalten: Funktionieren die Downloads für Fremde?
Öffentlich heißt: Jeder kann es klonen, kopieren und durchsuchen, und nichts davon lässt sich zurückholen.
Diese Einheit geht diese Checkliste durch und lässt Sie Lecks in einem Übungs-Repository finden und
beheben, bevor sie öffentlich werden. Antworten kommen in `notes/21.md`.

**Wann:** nach den Einheiten 3 und 18 (Git). Alles passiert in `sandbox/u21`, mit einer ausgedachten Person,
*Anna*.

## Was „öffentlich" wirklich heißt

- **Jeder kann alles lesen:** jede Datei, *jede alte Version*, jede Commit-Nachricht, jeden Namen und jede
  E-Mail-Adresse in der Geschichte.
- **Es wird kopiert:** Klone, Forks, Suchmaschinen, Archive, Trainingsdaten für KI. Das Repository wieder privat
  zu stellen oder zu löschen, entfernt diese Kopien nicht.
- **Die Geschichte ist für immer.** Eine Datei in einem neuen Commit zu löschen, lässt sie in allen alten.
  `git log -p` zeigt sie jedem, der nachschaut.

Das Prüfen muss also **vor** dem Umschalten passieren. Danach bleibt nur Schadensbegrenzung: Ein
durchgesickertes Passwort wird geändert, nicht gelöscht.

## Die Checkliste

Was bei der Workbench geprüft wurde, sortiert nach fünf Fragen:

**1. Wer bin ich darin?**
- Jeder Commit hat einen Autorennamen und eine E-Mail. Die Projekte benutzen ein Pseudonym (`joergr72idb`)
  und die **Noreply-Adresse** von GitHub (`NUMMER+name@users.noreply.github.com`), nie einen echten Namen
  oder ein privates Postfach. Geprüft: alle Commits beider Repositorys.
- Das stellt man *vor* dem ersten Commit ein: `git config user.name` / `user.email`. Später ändert es nur
  neue Commits.

**2. Was ist darin, was nicht hineingehört?**
- **Geheimnisse:** Passwörter, Tokens, Schlüssel, auch in alten Commits.
- **Ihr Rechner:** Home-Pfade (`/home/anna/...`), Rechnernamen, IP-Adressen aus Ihrem Netz.
- **Fremdes Eigentum:** ROM-Abbilder (das PC-Kit: „legen Sie Ihre eigenen IBM-AT-ROMs in `roms/`", und das
  steht in `.gitignore`), Amiga-Kickstart-ROMs (nie heruntergeladen oder eingecheckt), eingescannte Bücher
  (die Referenzbibliothek kommt nie in Git), Disketten-Abbilder, an denen Sie keine Rechte haben.
- **Dinge, die noch nicht genannt werden sollen:** Die öffentlichen Texte der Projekte nennen keine private
  Arbeit, die noch nicht fertig ist.

**3. Was steht darin?**
- Die README stimmt **heute**. Vor dem Umschalten sagten noch sieben Stellen „vier Kits unter macOS", obwohl
  da schon alle neun liefen.
- Eine **Lizenz** (`LICENSE`): Ohne sie darf niemand den Code rechtlich benutzen, auch wenn man ihn sehen
  kann. Die Getting-started-Anleitung steht unter MIT, die Workbench unter GPL-3. Das Amiga-Kit hat beides:
  MIT für das Kit und GPL-3 für die FujiNet-Teile, die es mit anderen Projekten teilt.
- Der Hinweis **„Made with AI"** oben in jeder öffentlichen README: Leser sollen wissen, wie es entstanden ist.
- Die **Beschreibung** des Repositorys auf GitHub (die der Workbench sagte noch „Concept: ...").

**4. Funktioniert es für Fremde?**
- Solange es privat ist, gibt `releases/latest/download/...` allen ohne Zugriff 404 zurück. Die `curl`-Zeilen
  der Anleitung ließen sich erst *nach* dem Umschalten testen, und das stand auch auf der Checkliste.

**5. Wer entscheidet?**
- Das Umschalten ist die Entscheidung und der Klick des Besitzers (`gh repo edit --visibility public`, oder
  Settings auf GitHub). Nicht die eines Helfers, und nie die eines Assistenten.

## Lizenzen in je zwei Sätzen

- **MIT:** Machen Sie damit, was Sie wollen, behalten Sie den Copyright-Hinweis. Andere dürfen sogar
  geschlossene Produkte darauf bauen.
- **GPL-3:** frei benutzen und ändern, aber wer eine geänderte Version an andere weitergibt, muss ihnen auch den
  Quelltext geben, unter der GPL. Der Code bleibt offen.

## Übung 1 - wer steht in der Geschichte? (nur lesen)

```sh
git -C ../retro-workbench log --format='%an <%ae>' | sort | uniq -c
git -C ../retro-getting-started log --format='%an <%ae>' | sort | uniq -c
git config user.name; git config user.email
```

Wie viele Commits, wie viele verschiedene Identitäten? Was für eine E-Mail-Adresse ist es, und warum diese?
Was würden *Ihre* Commits gerade zeigen?

## Übung 2 - Annas erstes Repository

Anna hat ein kleines Projekt gemacht, bei dem alles auf einmal schiefgeht:

```sh
mkdir -p sandbox/u21 && cd sandbox/u21
git init -q demo && cd demo
git config user.name "Anna Example"; git config user.email "anna.example@example.com"
printf '# Demo game\n\nA small game for the C64.\n' > README.md
printf '[server]\nhost = 192.168.1.20\npassword = hunter2\n' > config.ini
printf 'make -C /home/anna/retro/development-kit-c64-and-fujinet\n' > build.sh
mkdir roms && printf 'not really a ROM\n' > roms/kernal.rom
git add -A && git commit -qm "First version"
```

Dann bemerkte sie das Passwort, und ihren echten Namen:

```sh
git rm -q --cached config.ini && echo config.ini > .gitignore
git add .gitignore && git commit -qm "Remove the config"
git config user.name "anna-dev"; git config user.email "12345+anna-dev@users.noreply.github.com"
printf '# Demo game\n\nA small game for the C64. Made with AI.\n' > README.md
git commit -qam "README: AI note"
```

(`git config` ohne `--global` ändert nur dieses eine Übungs-Repository.) Schreiben Sie mindestens fünf Probleme
auf, bevor Sie weitermachen. Welche davon haben Annas zwei Korrekturen wirklich gelöst?

## Übung 3 - die Geschichte erinnert sich

```sh
git log --format='%an <%ae>' | sort | uniq -c
git ls-files
git log --oneline -S hunter2
git grep -n hunter2 $(git rev-list --all)
```

Sagen Sie jedes vorher: Ist `config.ini` noch im Repository? Ist „Anna Example" weg? Was findet
`-S hunter2`, und was gibt `git rev-list --all` an `git grep` weiter?

## Übung 4 - nach Lecks suchen

```sh
P='/home/[a-z]|192\.168\.|password *=|@[a-z0-9.-]+\.(com|de|org)'
git grep -n -I -E "$P"
git grep -n -I -E "$P" $(git rev-list --all) | sort -u
cd ../../..
git -C ../retro-workbench grep -n -I -E "$P" | head
cd sandbox/u21/demo
```

Das erste `grep` schaut auf die heutigen Dateien, das zweite auf jede Version. Welche Lecks zeigen sich nur im
zweiten? Die Suche in der echten Workbench findet eine Zeile: Ist sie ein Leck? (Lesen Sie sie.) Warum braucht
jedes Suchwerkzeug einen Menschen, der seine Treffer liest?

## Übung 5 - `.gitignore` kommt zu spät

```sh
echo "roms/" >> .gitignore
git status --short
git ls-files roms
git check-ignore -v roms/kernal.rom; echo "exit: $?"
git check-ignore -v --no-index roms/kernal.rom
```

Anna hat `roms/` in `.gitignore` eingetragen. Ist das ROM jetzt aus dem Repository? Was ist der Unterschied
zwischen den beiden `check-ignore`-Zeilen? Schauen Sie in `../development-kit-pc-and-fujinet/.gitignore`:
Warum stand `roms/` dort von Anfang an?

## Übung 6 - aufräumen, und mit einer sauberen Geschichte neu anfangen

Zuerst die Dateien:

```sh
git rm -q --cached roms/kernal.rom
sed -i 's#/home/anna/retro#..#' build.sh
git add -A && git commit -qm "No ROM, no home path"
```

Die Dateien sind jetzt sauber, die Geschichte nicht. Bevor etwas öffentlich ist, ist die einfachste Abhilfe eine
neue Geschichte, die mit den heutigen Dateien beginnt:

```sh
git checkout -q --orphan public
git commit -qm "Demo game, first public version"
git log --oneline public
git log --format='%an <%ae>' public | sort -u
git grep -n -I -E "$P|hunter2" $(git rev-list public); echo "scan exit: $?"
cd ../../..
```

(`$P` ist das Muster aus Übung 4: In einem neuen Terminal setzen Sie es noch einmal.) Was macht `--orphan`? Was
geht mit der alten Geschichte verloren, und warum ist das *vor* der Veröffentlichung vertretbar? Was bedeutet
hier der Exit-Code 1 der Suche? Und wenn die alte Geschichte schon öffentlich gewesen wäre: Was müsste Anna
wegen `hunter2` tun?

## Kontrollfragen

1. Nennen Sie drei Dinge, die ein öffentliches Repository außer den heutigen Dateien zeigt.
2. Warum hilft es nicht, eine Datei in einem neuen Commit zu löschen? Was hilft, vor und nach der
   Veröffentlichung?
3. Warum `.gitignore` vor dem ersten Commit, und nicht danach?
4. Ein Repository hat keine `LICENSE`. Was darf ein Fremder mit dem Code tun?
5. Warum ließen sich die Download-Links erst nach dem Umschalten testen?
6. Schreiben Sie Ihre eigene Checkliste: fünf Zeilen, die Sie prüfen würden, bevor Sie Ihr nächstes Projekt
   veröffentlichen.

## Wenn Sie nicht weiterkommen

`git help log` (`-S`), `git help check-ignore`, `git help checkout` (`--orphan`), `git help config` und die
GitHub-Hilfeseite „Setting your commit email address". Schreiben Sie den Befehl auf und was er zeigte.
