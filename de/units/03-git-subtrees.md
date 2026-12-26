# Einheit 3: Git - Subtrees und Geschichte umschreiben

Retro Game Battle (RGB) enthält die vier Entwicklungskits und die CPC-Netzwerkbibliothek als Kopien in
seinem eigenen Repository. Jedes davon ist auch ein eigenes Repository auf GitHub. Diese Einheit
erklärt, wie das funktioniert (**git subtree**), und warum das Umschreiben der Geschichte - wie es
Mitte November für die Autorennamen gemacht wurde - ein großer Schritt ist. Antworten kommen nach
`notes/03.md`.

## Das Problem, das Subtrees lösen

Die Clients von RGB werden mit den Kits gebaut. Wer RGB klont, soll ein funktionierendes Spiel
bekommen, ohne fünf andere Repositorys in die richtigen Ordner zu klonen. Aber die Kits müssen auch
eigene Projekte bleiben: Andere Leute benutzen sie ohne RGB.

```
GitHub: development-kit-cpc-and-m4          GitHub: retro-game-battle
  eigene Geschichte, 30+ Commits              devkits/development-kit-cpc-and-m4/   <- eine Kopie
         |                                    devkits/development-kit-atari-xl-and-fujinet/
         |   git subtree pull --squash        devkits/...c64..., ...apple2...
         +----------------------------------> lib/fujinet-network-cpc/              <- eine Kopie
              "die neuen Commits des Kits       clients/, server/, ...
               als EINEN Commit herüberholen"
```

- **Ein Subtree sind einfach Dateien in einem Ordner.** Wer RGB klont, braucht keinen besonderen
  Befehl - anders als bei einem *Submodule*, das nur ein Zeiger ist und getrennt geholt werden muss.
- **`--squash`**: Die ganze Geschichte des Kits kommt als ein Commit an ("Squashed '...' changes from
  13be060..ef6694a"), damit das Log von RGB nicht mit Kit-Commits überflutet wird.
- **Die Regel** (`CLAUDE.md` von RGB): Ein Kit wird **in seinem eigenen Repository** geändert und dann
  in RGB hineingezogen. Nie `devkits/...` direkt in RGB bearbeiten - der nächste Pull würde alles
  durcheinanderbringen.

## Übung 1 - einen Subtree-Commit lesen (nur lesen)

```sh
cd ~/retro/retro-game-battle
git log --oneline --grep="Squashed" | head
git show --stat e6d30cb | head -20
```

1. Welchen Ordner aktualisiert `e6d30cb`, und von welchem Kit-Commit zu welchem?
2. Die Commit-Nachricht endet mit `git-subtree-dir:` und `git-subtree-split:`. Wofür, glauben Sie,
   benutzt git sie beim *nächsten* Pull?
3. Vergleichen Sie: `git -C ../development-kit-cpc-and-m4 log --oneline -3`. Hat der neueste Commit des
   Kits denselben Hash wie `git-subtree-split`? Was bedeutet es, wenn nicht?

## Übung 2 - in einer Sandbox ausprobieren

Nichts hier berührt ein echtes Projekt. Legen Sie zwei kleine Repositorys an und verbinden Sie sie.

Wurde git auf diesem PC noch nie benutzt, bricht der erste Commit mit "Author identity unknown"
(deutsch: "Identität des Autors unbekannt") ab. Einmal einen Namen setzen (Ihr Kürzel reicht, er
steht in jedem Commit): `git config --global user.name "kuerzel"` und
`git config --global user.email "sie@example.invalid"`.

```sh
mkdir -p ~/retro/coaching/sandbox && cd ~/retro/coaching/sandbox
git init -q kit  && echo "v1" > kit/tool.txt  && git -C kit add . && git -C kit commit -qm "kit v1"
git init -q game && echo "game" > game/main.txt && git -C game add . && git -C game commit -qm "game"

cd game
git subtree add --prefix=devkits/kit ../kit master --squash   # new repos here start on 'master'
ls devkits/kit; git log --oneline

echo "v2" > ../kit/tool.txt && git -C ../kit commit -qam "kit v2"
git subtree pull --prefix=devkits/kit ../kit master --squash -m "pull kit v2"
cat devkits/kit/tool.txt; git log --oneline
```

(Der Kommentar: Neue Repositorys beginnen hier auf dem Zweig `master`.)

**Sagen Sie vor jedem `git log` voraus:** wie viele Commits, und welche Nachrichten?

Dann der Fehler mit Absicht: Bearbeiten Sie `devkits/kit/tool.txt` *innerhalb* von `game`, committen Sie
es, ändern Sie dieselbe Zeile in `kit` anders, und pullen Sie wieder. Was passiert? Schreiben Sie auf,
wie Sie es beheben würden.

`sandbox/` steht in `.gitignore`: Löschen Sie es, wann immer Sie wollen
(`rm -rf ~/retro/coaching/sandbox`).

## Teil 2: Geschichte umschreiben

Jeder Commit speichert einen Autorennamen und eine E-Mail-Adresse, und sein Hash wird **aus** ihnen
berechnet (und aus dem Hash des Vorgängers). Im November wurden mehrere Repositorys umgeschrieben,
damit die öffentlichen den Benutzernamen `joergr72idb` statt eines echten Namens zeigen. Die alten
Stände wurden aufbewahrt: `../backups/` enthält sie als `...-before-name-fix-2026-11-15.git` und
`...-prename-20261116-0843.git`.

Was ein Umschreiben bewirkt:

```
vorher:  A --- B --- C          (der Hash von C hängt von dem von B ab, der von B von dem von A)
                                 ändern Sie den Autor in A ...
nachher: A' --- B' --- C'       ... und jeder spätere Hash ändert sich mit
```

- Wer vorher geklont hat, hat A-B-C; GitHub hat jetzt A'-B'-C'. Ein einfaches `git pull` scheitert oder
  führt beide Geschichten zusammen.
- Der Push braucht `--force`, das überschreibt, was auf GitHub liegt.
- Deshalb gab es jedes Mal zuerst ein Backup.

## Übung 3 - durchdenken (Papier)

1. Die Squash-Commits von RGB nennen Kit-Hashes (`git-subtree-split: ef6694a...`). Die Kits wurden
   ebenfalls umgeschrieben. Was passiert beim nächsten `git subtree pull` von RGB, wenn es die alten
   Hashes des Kits nicht mehr gibt? (Tipp: Wonach sucht git in Übung 1, Frage 2?)
2. Am 2026-12-01 wurden neue Commits mit echtem Namen gefunden, die auf einem anderen Computer gemacht
   worden waren. Die Entscheidung war, **nicht** noch einmal umzuschreiben, sondern nur künftige
   Commits richtig zu machen. Nennen Sie zwei Gründe, warum das bei einem öffentlichen Repository die
   bessere Wahl sein kann.
3. Wie prüfen Sie vor einem Push, welchen Namen Ihre Commits tragen?
   (`git log --format='%h %an <%ae>' -5`.) Führen Sie es in einem Ihrer Repositorys aus.

## Kontrollfragen

1. Subtree oder Submodule: Was bekommt jemand, der RGB klont, jeweils?
2. Warum "das Kit in seinem eigenen Repository ändern, dann pullen" und nie andersherum?
3. Was macht das Umschreiben der Geschichte eines öffentlichen Repositorys riskant, in einem Satz?
4. Was können Sie mit einem Backup vor dem Umschreiben tun, was sonst nichts ermöglicht?

## Wenn Sie nicht weiterkommen

`git help subtree` (die Beispiele am Ende), und `docs/howto-devkits.md` von RGB. Schreiben Sie den
Befehl auf, dessen Ergebnis Sie überrascht hat.
