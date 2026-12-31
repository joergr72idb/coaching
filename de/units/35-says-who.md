# Einheit 35: Wer sagt das? - was „getestet" wirklich heißt

„Funktioniert." „Getestet." „63 Lektionen." Solche Sätze stehen in jedem README, in jedem Ticket und in jeder Übergabe, und früher oder später verlässt sich jemand darauf. Diese Einheit nimmt fünf
solche Sätze aus diesen Projekten, alle in gutem Glauben geschrieben, und stellt jedem dieselbe Frage: **Woher wissen wir das?** Keine Hardware, kaum Code, und das Werkzeug, das Sie
mitnehmen, ist eine Art zu schreiben. Antworten kommen in `notes/35.md`.

**Wann:** nach Einheit 20 (Arten von Tests) und Einheit 22 (Schreiben für Fremde). Sie brauchen diesen Kurs als Git-Klon und den Ordner `../poorman-fujinet-rs232`. Bleiben Sie für
alle Befehle im Kursordner.

## Fünf Arten von Sätzen

| Art | Beispiel | Was er braucht |
|---|---|---|
| **gemessen** | „lief am 30. Dezember auf einem ThinkPad 390E" | wer, was, wo, wann |
| **gefolgert** | „sollte auf anderen PCs mit serieller Schnittstelle laufen" | die Begründung und ein Wort wie *sollte* |
| **abgeschrieben** | „im README steht 63" | die Quelle: Hat *die* gemessen? |
| **veraltet** | „als Nächstes kommt das Steckbrett" (im Frühjahr geschrieben, im Winter gelesen) | ein Datum |
| **unbekannt** | „warum das Echo entsteht, ist nicht bekannt" | nichts. Die ehrlichste Zeile von allen |

Ein falscher Satz ist selten eine Lüge. Meist stimmte er einmal, oder jemand hat ihn abgeschrieben, oder er sagt etwas mehr, als getestet wurde.

## Übung 1 - sortieren

Welche Art ist jeder Satz, und welche **eine Frage** würden Sie stellen?

1. „Das Spiel läuft auf allen neun Rechnern."
2. „Ich habe jede Übung selbst gemacht." (Seitdem hat der Kurs sechs neue Lektionen bekommen.)
3. „Bei 115200 Baud: 247.624 Anfragen, 0 Wiederholungen, auf einem ThinkPad 390E."
4. „Alles, was auf der Platine war, wird überschrieben."
5. „Auf der Ersatzplatine ist noch die alte Firmware."
6. „Der Fehler kann nicht wiederkommen."
7. „Nicht auf einem echten Amiga getestet."
8. „Alle Tests sind grün."

## Übung 2 - die abgeschriebene Zahl

Am 31. Dezember 2026 stand im README dieses Kurses „63 lessons". Auf der GitHub-Startseite des Autors stand noch 57, das sollte berichtigt werden. Die neue Zahl wurde „geprüft": Jemand sah
im README nach, las 63 und schrieb 63. Jetzt zählen Sie:

```sh
mkdir -p sandbox/u35
cat > sandbox/u35/count.py <<'END'
"""How many lessons does the README claim, and how many are there? For a few versions of this course."""
import re, subprocess

def git(*args):
    return subprocess.run(("git",) + args, capture_output=True, text=True, check=True).stdout

LESSON = r"(basics|programming|hands|digital|systems|units)/[A-Z]?\d+-[^/]+\.md"
for version, what in (("12cf3f6", "first public version"), ("8c21698", "unit 25"), ("3a3affa", "unit 29"),
                      ("8dd807a", "unit 30"), ("6727c2f", "unit 31")):
    claimed = re.search(r"(\d+) lessons", git("show", version + ":README.md")).group(1)
    files = git("ls-tree", "-r", "--name-only", version).splitlines()
    print("%s %-22s README says %s, counted %d" % (
        version, what, claimed, sum(1 for f in files if re.fullmatch(LESSON, f))))
END
python3 sandbox/u35/count.py
```

1. Wie viele Lektionen waren es wirklich? Seit welcher Version stimmt die Zahl nicht?
2. Jede neue Zahl war „die alte plus eins". Warum verschwindet ein Fehler so nie wieder?
3. Was war an der Prüfung vom 31. Dezember falsch? Welche der fünf Arten war der Satz im README?
4. Eine Geschichte dazu: Während diese Einheit entstand, zählten zwei Befehle die Lektionen. Einer sagte 64, der andere 36. Was würden Sie tun? Was würden Sie **nicht** tun?
   (Der zweite benutzte ein fehlerhaftes Suchwerkzeug. Das kam heraus, als jemand statt der Zahl die Liste selbst ansah.)

## Übung 3 - die Zahl prüft sich selbst

Eine Zahl, die ein Programm zählen kann, sollte niemand von Hand pflegen. Schreiben Sie einen Test (Einheit 28): Er liest die Zahl aus dem heutigen `README.md`, zählt die Lektionen und endet mit einem Fehler, wenn sie
sich unterscheiden. Das ist der Rahmen:

```sh
cat > sandbox/u35/claim.py <<'END'
"""Does the README claim the right number of lessons?   python3 claim.py [README]"""
import re, subprocess, sys

readme = sys.argv[1] if len(sys.argv) > 1 else "README.md"
claimed = 0         # TODO: the number in front of " lessons" in the file `readme`
counted = 0         # TODO: the lesson files Git knows today: git("ls-files"), as in count.py

print("README says %d, counted %d" % (claimed, counted))
sys.exit(claimed != counted)
END
python3 sandbox/u35/claim.py; echo "exit code $?"
```

1. Bevor Sie etwas ändern: Der leere Rahmen ist schon grün. Warum ist das gefährlich?
2. Füllen Sie die zwei Zeilen aus. Rot oder grün? Lesen Sie die Meldung. Würde sie Fremden helfen?
3. Beweisen Sie, dass er rot werden kann: Ändern Sie die Zahl in einer **Kopie** des README, `cp README.md sandbox/u35/`, und geben Sie dem Test den Pfad der Kopie.
4. Gibt es etwas Besseres als eine richtige Zahl? Denken Sie an einen Satz ohne.

## Übung 4 - „keine Fehler gefunden"

Nach dem Flashen wird das Protokoll einer Platine nach Fehlern durchsucht. Das ist der Test:

```sh
cat > sandbox/u35/check.sh <<'END'
#!/bin/sh
# any errors in a board's log?
if grep -q -i "error" "$1"; then echo "$1: ERROR"; else echo "$1: fine"; fi
END
printf 'FujiNet v1.6.2-dev Started @ 11\nLittleFS mounted.\nSetup complete @ 479 (468ms)\n' > sandbox/u35/board1.log
: > sandbox/u35/board2.log
sh sandbox/u35/check.sh sandbox/u35/board1.log
sh sandbox/u35/check.sh sandbox/u35/board2.log
```

1. Zwei Protokolle, zweimal „fine". Was wissen Sie über die erste Platine, was über die zweite?
2. Das ist wirklich passiert: Die Aufzeichnung vom Start einer Platine kam **völlig leer** zurück. Das Programm hatte schlicht nichts aufgezeichnet. Was hätte das Skript gemeldet?
3. Reparieren Sie den Test: Er darf nur „fine" sagen, wenn er einen guten Start **gesehen** hat. Welche Zeile im Protokoll beweist einen? Starten Sie ihn noch einmal mit beiden Protokollen.
4. Woher kennen Sie dieses Muster? Zum Beispiel vom Rauchmelder ohne Batterie. Finden Sie zwei weitere, eins davon aus Ihrer eigenen Arbeit.

## Übung 5 - welche Platine ist es?

Zwei gleiche Platinen liegen auf dem Tisch. Jemand möchte ein Flash-Skript an „der zweiten Platine" ausprobieren, „der übrigen mit der alten Firmware". Eine Platine ist eingesteckt. Die
Fakten, der Reihe nach:

| | |
|---|---|
| 1 | Jemand schrieb am Morgen: „Auf der zweiten Platine ist noch die alte Firmware." |
| 2 | Die eingesteckte Platine hat eine USB-Seriennummer mit der Endung `716`. |
| 3 | In den Notizen zur *zweiten* Platine steht: Seriennummer mit der Endung `873`. |
| 4 | Andere Notizen, vom Abend davor: Platine `873` wurde neu geflasht und tut seitdem an einem PC ihren Dienst. |
| 5 | Die eigene Adresse des Chips (MAC) wird gelesen. Sie gehört zur *ersten* Platine. |
| 6 | Auf der ersten Platine ist die alte Firmware. |

1. Welcher Satz war falsch, und welche Art war er?
2. Was wäre geschehen, wenn Platine `873` eingesteckt gewesen wäre und jemand dem Satz geglaubt hätte?
3. Bis zu welcher Tatsache hätten Sie angehalten, ab welcher hätten Sie geflasht? Was hätten Sie *davor* trotzdem noch getan?
4. Die Nummer zu lesen dauerte zehn Sekunden. Machen Sie daraus eine Regel für Ihre eigene Arbeit, einen Satz.

## Übung 6 - vorher und nachher (nur lesen)

Nach dem Test wurden die Grenzen im README des Projekts neu geschrieben:

```sh
git -C ../poorman-fujinet-rs232 show 4718c3b
```

1. Was wurde gemessen, woran und wann? Was steht dort über die Dinge, die **nicht** probiert wurden?
2. Warum steht immer noch da, dass die zweite Platine nie an einer seriellen Schnittstelle war?
3. Schreiben Sie diese drei genauso um. Erfinden Sie nichts: Wo etwas fehlt, schreiben Sie, was fehlt.
   a) „Funktioniert auf allen PCs." (ein ThinkPad 390E)
   b) „Die Installation ist getestet." (unter Linux, vom Autor)
   c) „Schreiben auf die Laufwerke geht." (das hat niemand probiert)

## Übung 7 - Ihr eigener Text

Nehmen Sie etwas, das Sie selbst geschrieben haben: ein README, eine Übergabe, ein Ticket, eine Bewerbung. Markieren Sie jeden Satz, der etwas behauptet: **g**emessen, ge**f**olgert, **a**bgeschrieben,
**v**eraltet, **u**nbekannt. Dann schreiben Sie die drei schwächsten um. Tauschen Sie mit jemandem und stellen Sie einander nur eine Frage, immer wieder: *Woher weißt du das?*

## Kontrollfragen

1. „Getestet": Welche vier Angaben fehlen?
2. Warum hilft „nicht getestet" beim Lesen mehr als gar nichts?
3. Was ist der Unterschied zwischen „keinen Fehler gefunden" und „festgestellt, dass kein Fehler da ist"?
4. Wann dürfen Sie eine Zahl abschreiben?
5. Ein KI-Assistent meldet: „Fertig, alle Tests laufen durch." Welche Frage stellen Sie? (Einheit 16)

## Wenn Sie nicht weiterkommen

Einheit 20 für „Exitcode oder echte Prüfung", Einheit 22 für Fakten, die veralten, Einheit 28 für Tests, die zuerst rot sein müssen. Übung 1 hat nicht nur eine richtige Antwort. Eine gute Frage ist mehr wert als der
richtige Buchstabe.
