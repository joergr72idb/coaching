# Einheit 22: Anleitungen für Fremde schreiben - der Leser kann Sie nicht fragen

Die Getting-started-Anleitung (`../retro-getting-started/GETTING-STARTED.md`) sagte es klar: „Please don't
download the kits as ZIP files from GitHub." Dann kam der erste Test unter Windows. Sein Shell-Verlauf zeigte
Kits, die als ZIP heruntergeladen waren, `Zone.Identifier`-Dateien, von Hand gelöscht, Setups, mit `sudo`
gestartet, und `apt install`-Zeilen, von Hand getippt, mit Tippfehlern. Später, in der Workbench, kam die
Frage: „Wo finde ich das Symbol zum Klicken? Da kamen Meldungen, dem Ordner zu vertrauen." Die Person war keine
Anfängerin. Die Anleitung hatte die richtigen Fakten. Sie standen nur nicht dort, wo ein Leser sie sieht, und
nicht in einer Form, der ein Leser folgt. In dieser Einheit geht es ums Schreiben für jemanden, der Sie nicht
fragen kann: was sich an der Anleitung änderte, nachdem man einem echten Leser zugesehen hatte, wie eine gute
Fehlermeldung funktioniert, und wie man einen Text an einem Menschen testet. Antworten kommen in
`notes/22.md`.

**Wann:** jederzeit nach Einheit 17. Am besten, nachdem jemand den Anweisungen eines anderen gefolgt und dabei
hängen geblieben ist. Nichts muss gebaut sein.

## Was der Leser wirklich tut

- **Er überfliegt.** Ein Leser sucht den nächsten Befehl, nicht den Absatz darum herum. Eine Warnung mitten im
  Absatz wird oft nie gelesen.
- **Er nimmt den naheliegenden Weg.** Auf GitHub bietet der grüne Knopf *Code* ein *Download ZIP* an. Wenn die
  Anleitung diesen Knopf nicht nennt, verbindet der Leser „keine ZIP-Dateien herunterladen" nicht damit.
- **Er greift zum stärksten Werkzeug, wenn er feststeckt.** „Permission denied" → `sudo`. Das klappt einmal
  und macht danach alles kaputt (Einheit 17).
- **Er liest den Bildschirm, nicht die Anleitung.** Ein Dialog („Vertrauen Sie den Autoren?") oder ein
  Symbol, das niemand erwähnt hat, ist eine Sackgasse.
- **Er kommt mit einem Symptom.** Wenn etwas schiefgeht, weiß der Leser, was er *sieht* („Permission denied",
  ein Ordner namens `...-main`), nicht, was es verursacht hat.

## Fünf Regeln, und wo die Anleitung sie anwendet

1. **Eine Handlung pro Schritt, und was man danach sieht.** Schritt 3: `make check` starten, es sagt „the kit
   is ready". Der Leser kann erkennen, ob er noch auf dem richtigen Weg ist.
2. **Dinge so nennen, wie sie auf dem Bildschirm heißen.** „GitHubs grüner Knopf *Code*, *Download ZIP*",
   nicht „ein Archiv".
3. **Eine Warnung sagt, warum, und was zu tun ist, wenn es schon passiert ist.** Der neue ZIP-Kasten (Commit
   `7785ff4`): keine Version, keine Updates, ein `-main`-Ordner, eine zweite Kopie. Und dann: „Already have a
   ZIP copy? Delete its folder and get the kit again."
4. **Fehlersuche nach Symptom.** Abschnitt 8: Jeder Eintrag beginnt mit dem, was der Leser sieht:
   „**Permission denied** in a kit:", „**The kit's folder ends in `-main`:**". Ursache und Abhilfe folgen.
5. **Fakten, die altern, bekommen ein Datum oder ein allgemeines Wort.** „tested on Ubuntu 26.04" ist mit einer
   Version ehrlich. „all nine kits" ist falsch an dem Tag, an dem ein zehntes kommt. „four kits on macOS" war
   tagelang an sieben Stellen falsch, bevor es öffentlich wurde (Einheit 21).

## Meldungen sind auch Dokumentation

Der Leser sieht die Meldungen eines Skripts *statt* der Anleitung. Eine gute Meldung beantwortet drei Fragen:
**Was ist passiert, was ist zu tun, und kann ich den nächsten Schritt kopieren?**

```
$DIR is on a Windows drive: use a folder in the Linux home, e.g. ~/retro
```
```
VS Code belongs on the Windows side. In PowerShell:
  winget install -e --id Microsoft.VisualStudioCode
then in VS Code the extension 'WSL' (by Microsoft). Open a new WSL terminal and run this script again.
```
```
missing packages: libsdl2-dev
  sudo apt install libsdl2-dev
```

Die letzte hält außerdem `sudo` dort, wo es hingehört: auf der einen Zeile, die es braucht, getippt vom
Menschen. Die root-Prüfung aus Einheit 17 sagt, was, warum, was stattdessen zu tun ist, und nennt die eine
Ausnahme.

## Übung 1 - vorher und nachher (nur lesen)

```sh
git -C ../retro-getting-started show 7785ff4 -- GETTING-STARTED.md
```

Der alte Text sagte schon „Please don't download the kits as ZIP files". Vergleichen Sie den alten Satz mit dem
neuen Kasten. Schreiben Sie jeden Unterschied in der Form auf, nicht nur im Inhalt: wo er steht, wie er
aussieht, welche Wörter das Ding auf dem Bildschirm nennen, was er als Folge nennt, was er danach zu tun sagt.
Welcher der fünf Regeln folgt jeder Unterschied? Warum hat der alte Satz nicht gewirkt?

## Übung 2 - vom Rat zum Symptom

Hier sind drei Einträge zur Fehlersuche, wie man sie oft schreibt:

- „Stellen Sie sicher, dass die Dateirechte stimmen."
- „Vermeiden Sie ZIP-Archive."
- „Probleme mit dem Emulator: prüfen Sie Ihre Konfiguration."

Schreiben Sie jeden um als **Symptom: Ursache. Abhilfe.** Schreiben Sie das Symptom in den Worten, die der
Leser auf dem Bildschirm sieht, und die Abhilfe als Befehl oder Klick. Vergleichen Sie dann die ersten beiden
mit Abschnitt 8 von `../retro-getting-started/GETTING-STARTED.md`. Warum lässt sich der dritte nicht
umschreiben, ohne zu wissen, was wirklich schiefging?

## Übung 3 - die Meldungen bewerten

```sh
grep -n 'die "' ../retro-getting-started/get-workbench.sh
```

Wählen Sie fünf Meldungen. Beantworten Sie für jede die drei Fragen (was ist passiert? was ist zu tun? kann
ich den nächsten Schritt kopieren?). Schreiben Sie die zwei schwächsten um. Zum Beispiel sagt
`curl is missing`, was los ist, aber nicht, was man unter Ubuntu, macOS oder WSL tippen soll. Halten Sie jede
Umschreibung so kurz, dass man sie mit einem Blick liest.

## Übung 4 - die echte Lücke finden

Nach `sh get-workbench.sh` in WSL schrieb die Testperson: „Wo finde ich das Symbol zum Klicken? Da kamen
Meldungen, dem Ordner zu vertrauen." Lesen Sie Schritt 7, wie er damals war (den Absatz, der mit der
Get-Started-Seite endet):

```sh
git -C ../retro-getting-started show 498d0c1~1:GETTING-STARTED.md | sed -n '/^## 7\./,/^## 8\./p'
```

 Was sieht jemand, der VS Code zum ersten Mal benutzt, nachdem
sich das Fenster öffnet, und die Anleitung erwähnt es nicht? Schreiben Sie den fehlenden Absatz, höchstens
sechs Zeilen. Sagen Sie, was erscheint, was zu klicken ist, wo die Workbench im Fenster ist und wie sie
aussieht, und was der Leser sehen soll, wenn es geklappt hat. (Wenn Sie das Symbol der Workbench nicht kennen,
starten Sie sie und schauen Sie: Schreiben Sie, was Sie sehen, nicht, was Sie vermuten.) Vergleichen Sie Ihren danach mit dem Absatz, den die Anleitung aus dieser Lektion bekam:
`git -C ../retro-getting-started show 498d0c1`.

## Übung 5 - Fakten, die veralten werden

```sh
grep -n -E "[0-9]+ kits|four|nine|v[0-9]+\.[0-9]+|tested on|26\.04" ../retro-getting-started/README.md ../retro-getting-started/GETTING-STARTED.md
```

Sortieren Sie die Treffer: Welche sind in Ordnung (ein datiertes Testergebnis, ein Beispiel), welche werden nach
dem nächsten Kit oder der nächsten Version falsch sein? Schreiben Sie für zwei davon eine Fassung, die länger
stimmt, oder sagen Sie, warum die Zahl bleiben sollte (manchmal ist eine Zahl für den Leser das Klarste).

## Übung 6 - der Fremden-Test

Schreiben Sie eine kurze Anleitung (höchstens acht Schritte) für eine Aufgabe, die jemand aus der Gruppe noch
nicht gemacht hat. Wählen Sie eine:

- den Atari 800XL aus diesem Kurs starten (`tools/machine.sh atari`) und BASIC `6*7` ausgeben lassen;
- die Web-App des Kurses öffnen, Lektion B3 finden, eine Notiz schreiben und sie als erledigt markieren;
- in einem Kit ein `make shot` machen und den Text finden, den es vom Bildschirm gelesen hat.

Folgen Sie den fünf Regeln. Dann **tauschen** Sie: Ihr Partner folgt nur Ihrem Text. Sie schauen zu und sagen
**nichts**. Schreiben Sie jeden Moment auf, in dem er zögert, zurückscrollt, fragt oder etwas tut, was Sie nicht
erwartet haben. Dann verbessern Sie Ihren Text und tauschen für einen zweiten Versuch zurück.

## Kontrollfragen

1. Die Anleitung sagte „keine ZIP-Dateien herunterladen", und die Testperson hat es trotzdem getan. Nennen Sie
   zwei Gründe, warum das passierte.
2. Warum braucht eine Warnung „was zu tun ist, wenn es schon passiert ist"?
3. Warum sind Einträge zur Fehlersuche nach Symptom sortiert und nicht nach Ursache?
4. Nennen Sie die drei Fragen, die eine gute Fehlermeldung beantwortet. Welche Meldung aus den Kits beantwortet
   alle drei?
5. Warum muss der Autor beim Fremden-Test schweigen?
6. Welcher Fakt in einer Anleitung von Ihnen würde zuerst veralten, und wie würden Sie es merken?

## Wenn Sie nicht weiterkommen

`../retro-getting-started/GETTING-STARTED.md` (Schritte 1, 2 und 8), `git -C ../retro-getting-started log
--oneline` (was sich nach jedem Test geändert hat), und die Meldungen in `get-workbench.sh` und in
`tools/setup-linux.sh` eines Kits. Schreiben Sie auf, wo Sie hängen geblieben sind: Genau das sucht der
Fremden-Test.
