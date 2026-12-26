# Lektionen von Hand schreiben

Eine Lektion besteht aus bis zu fünf einfachen Textdateien. Nur die erste ist Pflicht; die anderen
schalten Teile der Seite ein. Schreiben Sie sie in einem beliebigen Editor; laden Sie die Seite neu,
um das Ergebnis zu sehen.

| Datei | Was sie bewirkt | Pflicht |
|---|---|---|
| `lessons/L3-fractions.md` | die Lektion, links angezeigt | ja |
| `notes/L3.md` | die leeren Notizen, mit denen Auszubildende rechts beginnen | nein, aber nutzen Sie sie |
| `## L3` in `lessons/answers.md` | die Lösungen, unter den Notizen, sobald etwas geschrieben ist | nein |
| `trainer/L3.md` | das Trainerblatt, unter der Lektion, nur für Trainer | nein |
| `de/lessons/L3-fractions.md` | die deutsche Fassung (gleicher Pfad unter `de/`) | nein |

`python3 framework/coursetool.py lesson DIR L3 "Brüche - von Hand addieren"` legt alle aus
Gerüsten an. Danach zeigt `coursetool.py check DIR`, was noch fehlt.

## 1. Die Lektionsdatei

**Name:** `<Kennung>-<Wörter>.md` im Ordner der Gruppe: `L3-fractions.md`, `B1-number-systems.md`,
`04-ports-and-instances.md`. Die Kennung muss zum `id`-Muster der Gruppe in `course.json` passen und
im ganzen Kurs eindeutig sein - sie ist die Adresse der Lektion (`/lesson/L3`) und der Name ihrer
Notizen, ihrer Lösungen und ihres Trainerblatts. Ändern Sie eine Kennung nicht mehr, sobald
Auszubildende begonnen haben: Ihre Notizen sind darunter gespeichert. Die Wörter nach dem `-`
dürfen sich jederzeit ändern.

**Erste Zeile:** der Titel, `# L3: Brüche - von Hand addieren`. Das Präfix `L3:` wird im Menü
weggelassen; der Teil vor ` - ` ist der Kurztitel im Menü, die ganze Zeile steht auf der Karte der
Übersicht.

**Der Aufbau, der funktioniert** (der Retro-Kurs benutzt ihn in jeder Lektion):

```markdown
# L3: Brüche - von Hand addieren

Ein oder zwei Sätze: was die Auszubildenden nach dieser Lektion können, und warum es wichtig ist.

## 1. Die Idee
Erklärung, kurze Absätze, gleich ein Beispiel.

## 2. Genauer hingeschaut
Eine Idee pro nummeriertem Abschnitt. Eine Tabelle, ein durchgerechnetes Beispiel.

## 3. Ausprobieren
Etwas zum Selbermachen - mit "bevor Sie anfangen, schreiben Sie auf, was Sie erwarten".

## Übungen
1. a) ... b) ...
2. Eine Denkfrage.

## Fragen
- Können Sie ... mit eigenen Worten erklären?

## Wenn Sie nicht weiterkommen
Wo man nachschaut, wen man fragt.
```

Faustregeln:

- **Eine Lektion = eine Sitzung** (45-90 Minuten). Größere Themen: zwei Lektionen, oder
  "2 × 90 min" auf dem Trainerblatt.
- **Erst vorhersagen, dann ausprobieren.** Jedes "Ausprobieren" verlangt zuerst eine Vorhersage,
  und die Notizen haben eine Zeile dafür. Das ist der Kern der Methode: Die Überraschung zwischen
  Vorhersage und Ergebnis ist die Stelle, an der gelernt wird.
- **Erst konkret, dann abstrakt.** Beginnen Sie mit etwas, das man sehen oder tun kann, dann die
  Regel.
- **Nummerieren Sie die Übungen und ihre Teile** (1. a) b)) - Notizen und Lösungen benutzen dieselben
  Nummern, so reden Auszubildende, Lösungen und Trainer über dasselbe.
- **Verweisen Sie zurück** auf frühere Lektionen, statt sie zu wiederholen:
  `siehe [L1](L1-how-this-course-works.md)`.
- Schließen Sie mit "Wenn Sie nicht weiterkommen" - zwischen den Sitzungen arbeiten Auszubildende
  allein.

## 2. Was das Markdown kann

Die Seite zeigt eine kleine, sichere Teilmenge von Markdown:

| Geht | Schreibweise |
|---|---|
| Überschriften | `## 2. Ausprobieren` (`#` nur für den Titel) |
| fett, kursiv, Code | `**fett**`, `*kursiv*`, `` `code` `` |
| Listen, durch Einrückung verschachtelt | `- Punkt`, `1. Punkt`, `   a) Teil` |
| Tabellen | `\| a \| b \|` mit einer Zeile `\|---\|---\|`, `:---:` zum Zentrieren |
| Codeblöcke | drei Backticks, wahlweise mit einer Sprache |
| Zitate, Linien | `> ein Zitat`, `---` |
| Links | `[Text](andere-datei.md)`, `[Text](https://...)`, `<https://...>` |

**Nicht:** Bilder und rohes HTML (HTML erscheint als Text, mit Absicht - nichts in einer Lektion kann
etwas ausführen).

**Links zwischen Seiten** schreiben Sie als relative Dateilinks, genau wie auf GitHub:
`[L1](L1-how-this-course-works.md)`, `[die Einführung](../INTRO.md)`, `[Lösungen](answers.md)`. Die
App macht aus Links auf Lektionen und `docs`-Seiten Seitenlinks; ein Link auf `answers.md` wird zu
"die Lösungen öffnen sich unter Ihren Notizen"; ein Link auf jede andere Datei erscheint als "Auf
Ihrem Notebook: Pfad" - gut für Übungsdateien, die neben dem Kurs liegen. Links auf Abschnitte:
`[x](L1-how-this-course-works.md#1-the-idea)` (der Anker ist die Überschrift in Kleinbuchstaben,
Leerzeichen als `-`, andere Zeichen fallen weg).

## 3. Die Notizdatei

`notes/L3.md` ist das, was Auszubildende im Notizfeld sehen, bevor sie etwas schreiben. Geben Sie
die Gliederung vor, lassen Sie die Antworten leer:

```markdown
# Notizen - L3: Brüche

Schreiben Sie Ihre Vorhersage auf, bevor Sie etwas ausprobieren.

## 3. Ausprobieren
Meine Vorhersage:
Was passiert ist:

## Übung 1
a)
b)

## Wo es aufgehört hat, Sinn zu ergeben
```

Wichtig: Die Lösungen öffnen sich, wenn sich die Notizen von dieser Datei **unterscheiden**
(Leerzeichen zählen nicht). Die Vorlage darf also nichts enthalten, das die Auszubildenden nur
stehen lassen müssten. Und sobald Auszubildende begonnen haben, ändern Sie sie nur wenig: Liegt der
Kurs in Git, zählt die eingecheckte Fassung.

"Wo es aufgehört hat, Sinn zu ergeben" ist die nützlichste Zeile für den Trainer: Sie zeigt, was
noch einmal erklärt werden muss.

## 4. Die Lösungen

Eine `answers.md` pro Gruppenordner (`lessons/answers.md`), ein Abschnitt pro Lektion. Die
Überschrift beginnt mit der Kennung - `## L3`, gefolgt von irgendetwas. Lösungen können auch getrennt in
weiteren Dateien daneben liegen, `answers-<beliebig>.md` (etwa für Lektionen, die aus einem anderen Ordner
verlinkt sind); die App und `coursetool.py check` suchen auch dort:

```markdown
# Lösungen

Erst versuchen, dann vergleichen.

## L3 - Brüche

1. a) 5/6  b) 1 1/12
2. Weil 1/2 und 1/3 verschieden große Stücke zählen: Erst beide in Sechstel schneiden.
```

Angezeigt wird alles bis zur nächsten Überschrift `## `. Geben Sie die Begründung an, nicht nur das
Ergebnis - wer es falsch hatte, muss sehen, *wo*. Eine Lektion ohne Abschnitt zeigt "besprechen Sie
sie mit Ihrem Trainer".

## 5. Das Trainerblatt

`trainer/L3.md`, unter der Lektion angezeigt, nur für Trainer. Der Aufbau, den der Retro-Kurs
benutzt:

| Teil | Inhalt |
|---|---|
| erste Zeilen | **Ziel**, **Zeit**, Link zur Lektion |
| Mitbringen | Material, Hardware, Ausdrucke, vorher angelegte Konten |
| Auffrischen | die Fakten, die der Trainer parat haben sollte - ein Spickzettel |
| Ablauf | eine Tabelle `min` / was passiert, beginnend mit einem **Einstieg**, der neugierig macht |
| Typische Fehler | wo Auszubildende danebenliegen, damit Sie es kommen sehen |
| Der Aha-Moment | woran Sie merken, dass es angekommen ist |

`trainer/README.md` ist die Übersicht aller Blätter (Zeit und Material pro Lektion) - pflegen Sie
sie von Hand; Trainer erreichen sie im Menü als "Trainerblätter". Ein Blatt mit dem Namen einer
`docs`-Seite (`trainer/INTRO.md`) erscheint unter dieser Seite.

## 6. Übersetzungen

Die Dateien auf oberster Ebene sind in der Quellsprache des Kurses (die erste in `languages` in
`course.json`, Standard Englisch). Eine Übersetzung hat **denselben Pfad** im Ordner der Sprache:
`de/lessons/L3-fractions.md`, `de/lessons/answers.md`, `de/trainer/L3.md`, `de/INTRO.md`. Halten
Sie Überschriften und Nummerierung gleich wie im Original.

- **Links in einer Übersetzung schreiben Sie genau wie im Original** (sie werden vom Ort des
  Originals aus aufgelöst): in `de/INTRO.md` also `[README](README.md)`, nicht `../README.md`.
- Nicht übersetzte Seiten erscheinen in der Quellsprache mit einem Hinweis. Übersetzen Sie, wenn
  das Original fertig ist.
- Auch die Notizdatei lässt sich übersetzen (optional): `de/notes/L3.md`. Die Notizen eines
  Auszubildenden gibt es nur einmal, egal in welcher Sprache geschrieben; leere Notizen gelten in
  jeder Sprache als leer.

## 7. Eine Lektion hinzufügen - die Checkliste

1. Kennung wählen: die nächste freie in ihrer Gruppe (`L4`), oder eine neue Gruppe in `course.json`.
2. `coursetool.py lesson DIR L4 "Titel - Untertitel"` (oder die Dateien von Hand schreiben).
3. Die Lektion schreiben: Zielsatz, nummerierte Abschnitte, "Ausprobieren" mit Vorhersage, Übungen,
   Fragen, "Wenn Sie nicht weiterkommen".
4. Die Notizdatei schreiben, mit denselben Übungsnummern.
5. Den Lösungsabschnitt schreiben, mit Begründungen.
6. Das Trainerblatt schreiben; eine Zeile in `trainer/README.md` ergänzen.
7. Eine Zeile in der `README.md` des Kurses ergänzen.
8. `coursetool.py check DIR` - keine Fehler, dann die Seite im Browser lesen, wie es Auszubildende
   tun würden: Lässt sich jede Übung aus der Lektion heraus beantworten?
9. Jede Übung einmal selbst machen. Was "offensichtlich funktioniert", ist genau die Stelle, an der
   Auszubildende hängen bleiben.
10. Committen (wenn der Kurs in Git liegt).

## 8. Eine neue Gruppe

Tragen Sie sie in `groups` in `course.json` ein, legen Sie ihren Ordner an, starten Sie den Server
neu:

```json
{"key": "projects", "folder": "projects", "id": "P\\d+", "title": "Projekte", "hint": "Nach L3."}
```

Die Gruppen erscheinen in der Reihenfolge der Liste. `"order": ["P3", "P1", "P2"]` legt eine eigene
Reihenfolge innerhalb einer Gruppe fest; ohne das werden Lektionen nach Nummer sortiert (P2 vor
P10).
