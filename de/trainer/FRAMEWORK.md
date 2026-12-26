# Trainerblatt: Das Coaching-Framework - ein eigener Kurs

**Ziel:** Die Teilnehmenden legen einen eigenen Kurs zu einem Thema an, das sie kennen, schreiben
eine echte Lektion mit Notizen, Lösungen und Trainerblatt, prüfen sie und sehen sie so, wie
Auszubildende sie sehen. Sie können sagen, warum die Lektion ihre Form hat (erst die Vorhersage,
nummerierte Übungen, gesperrte Lösungen).
**Zeit:** 90 min. **Seite:** [framework/README.md](../framework/README.md), dazu
[framework/LESSONS.md](../framework/LESSONS.md)

**Für wen:** Kolleginnen und Kollegen, die mit derselben Methode etwas anderes unterrichten wollen -
andere Trainer, Lehrkräfte, jemand aus dem Verein. Funktioniert auch als **Teach-back-Projekt für
Auszubildende** am Ende des Kurses (siehe "Variante" unten): Eine Lektion zu schreiben zeigt besser
als jeder Test, ob man ein Thema verstanden hat.

## Vor der Sitzung

- **Ein PC pro Teilnehmer** (oder pro Paar) mit diesem Repository und Python 3. Sonst nichts: keine
  Kits, kein `prepare.sh`. Pillow (`python3-pil`) nur, wenn jemand ein Logo machen will.
- **Fragen Sie vorher nach einem Thema**, das jeder gut kennt und in 45 Minuten erklären könnte: ein
  Hobby, ein Teil der Arbeit, ein Rezept. Klein ist besser: "Sauerteig-Ansatz", nicht "Backen".
- Port 8080 gehört dem Retro-Kurs: Auf PCs, wo er läuft, benutzen die Kurse der Teilnehmenden
  `--port 8090` (und aufwärts, einer pro Kurs).
- **Konten** in der Web-App dieses Kurses für die Teilnehmenden, auf den PCs, die sie benutzen. Die
  Seite "Ein eigener Kurs" im Menü ist die Framework-Anleitung mit den **Workshop-Notizen** daneben
  (`notes/FRAMEWORK.md`): ihr Thema, der Plan, der Tausch. Sie lesen sie auf der Trainerseite.
  Die Lösungen (`framework/answers.md`) öffnen sich, sobald sie etwas geschrieben haben: Kriterien
  und ein durchgearbeitetes Beispiel (eine Lektion über einen Sauerteig-Ansatz) - gut zu kennen,
  bevor Sie in Minute 30 herumgehen.
- Gehen Sie es einmal selbst durch (unten, 10 Minuten), damit Sie wissen, was `check` ausgibt.

## Mitbringen

- `framework/LESSONS.md` ausgedruckt, eins pro Teilnehmer - Abschnitt 1 (der Aufbau) und 7 (die
  Checkliste) werden am meisten gebraucht. Auf Deutsch: `de/framework/`.
- Eine fertige Retro-Lektion am Beamer für den Einstieg, so wie Auszubildende sie sehen: B1 mit halb
  geschriebenen Notizen, die Lösungen noch gesperrt.
- Papier für den Planungsschritt.

## Auffrischen

- **Was die App kennt:** Lektionen, Notizen daneben, Lösungen, die sich öffnen, sobald sich die
  Notizen von der leeren Vorlage unterscheiden (Leerzeichen zählen nicht), Trainerblätter nur für
  Trainer. Thema und Aufbau kommen aus `course.json` und Markdown-Dateien.
- **Die fünf Dateien einer Lektion:** `lessons/L2-....md` (Pflicht), `notes/L2.md`,
  `## L2` in `lessons/answers.md`, `trainer/L2.md`, `de/lessons/L2-....md`.
- **Die Befehle:**
  - `python3 framework/coursetool.py new DIR --title "..."` - kopiert die Vorlage und die App; der
    Ordner steht für sich.
  - `coursetool.py lesson DIR L2 "Titel - Untertitel"` - die Dateien aus Gerüsten. Die Kennung muss
    zum `id`-Muster einer Gruppe passen, sonst sagt es, welche Muster es gibt.
  - `coursetool.py check DIR` - pro Lektion, was fehlt, jeder Link ins Leere; Exit-Status 1 bei
    Fehlern.
  - `cd DIR && python3 web/serve.py --port 8090` - der erste Start fragt nach dem Trainerkonto.
- **`check` prüft, ob etwas da ist, nicht wie gut es ist:** Direkt nach `lesson` ist alles
  "complete" - weil die Gerüste existieren. Sagen Sie es, bevor es jemanden überrascht.
- **Änderungen:** Markdown wird bei jedem Seitenaufruf neu gelesen; `course.json` nur beim Start.
- **Sprachen:** Standard `["en", "de"]`. Ein Kurs nur auf Deutsch: `"languages": ["de"]` und den
  Ordner `de/` der Vorlage löschen (`check` warnt, wenn er übrig ist).
- **Keine Bilder, kein HTML** in Lektionen - mit Absicht (nichts in einer Lektion kann etwas
  ausführen).
- **Konten und Notizen** liegen in `DIR/data/coaching.sqlite3`: sichern, nie committen.

## Ablauf

| min | |
|---|---|
| 0-10 | **Einstieg:** B1 am Beamer, als Auszubildender. Eine Vorhersage in die Notizen tippen - jetzt öffnen sich die Lösungen. "Alles, was Sie hier sehen, sind fünf Textdateien. In 90 Minuten haben Sie Ihre eigenen." |
| 10-20 | Die Methode in drei Sätzen: vorhersagen vor dem Ausprobieren; eine Idee pro Abschnitt; die Lösungen kommen nach dem eigenen Versuch. `framework/README.md` zeigen, die Tabelle der fünf Dateien in `LESSONS.md`. |
| 20-30 | Alle: `coursetool.py new`, starten, Trainerkonto anlegen, L1 öffnen (die Beispiel-Lektion). Dann ein Konto als Auszubildender anlegen und L1 noch einmal so ansehen - ohne Trainerblatt. |
| 30-45 | **Auf Papier planen** (oder in den Workshop-Notizen), nicht im Editor: der eine Satz "nach dieser Lektion können Sie ...", zwei oder drei Abschnitte, ein "Ausprobieren" mit Vorhersage, zwei Übungen. Paare lesen den Plan des anderen: Lässt sich jede Übung aus den Abschnitten beantworten? |
| 45-75 | **Schreiben:** `coursetool.py lesson . L2 "..."`, dann die Lektion, die Notizen (gleiche Übungsnummern), die Lösungen mit Begründung, das Trainerblatt. Zwischendurch die Seite neu laden. |
| 75-85 | `check`, dann Plätze tauschen: Jeder macht die Lektion des Partners als Auszubildender, mit einer echten Vorhersage. Der Autor schaut zu und schweigt. |
| 85-90 | Ein Satz pro Person: Wo ist der Partner hängen geblieben? Genau das behebt die zweite Fassung der Lektion. Hausaufgabe: L3 und `course.json` (Titel, Gruppen). |

## Typische Fehler

- **Das Thema ist zu groß.** "Fotografie" geht nicht in einer Lektion; "warum ein Bild bei langer
  Belichtung verwackelt" schon. Beim Planen kürzen, nicht beim Schreiben.
- **Lösungen in der Notizvorlage** ("Übung 1: Der Ansatz braucht ___"): Dann füllen Auszubildende nur
  Lücken, und die Vorlage ändert sich kaum - die Lösungen öffnen sich nach einem Wort. Die Notizen
  geben Struktur vor, keinen Inhalt.
- **Übungsnummern weichen ab** zwischen Lektion, Notizen und Lösungen. Dann weiß niemand, welche
  Lösung zu welcher Frage gehört.
- **Übungen, auf die die Lektion nicht vorbereitet.** Der Autor weiß es, also ist es
  "offensichtlich". Der Platztausch in Minute 75 findet diese Stellen.
- **Eine Kennung umbenennen** (`L2` -> `L3`), nachdem Auszubildende begonnen haben: Ihre Notizen
  liegen unter der alten Kennung und scheinen verloren. Die Wörter nach dem `-` dürfen sich ändern,
  die Kennung nicht.
- **Links in einer Übersetzung** als `../README.md` geschrieben: Sie werden wie im Original
  geschrieben. `check` meldet sie.
- `course.json` geändert und nichts passiert: Server neu starten.
- Zwei Kurse auf einem Port: Der zweite Start meldet den Port als belegt - den nächsten nehmen.

## Der Aha-Moment

Beim Platztausch: Der Autor sieht jemand anderen über eine Übung stolpern, die "offensichtlich" war -
und versteht, warum die Methode die Vorhersage zuerst aufgeschrieben haben will. Die meisten
schreiben ihre Lektion danach um, ohne dass man sie darum bittet.

## Variante: Teach-back für Auszubildende (2 × 90 min)

Am Ende des Kurses schreibt jeder Auszubildende einen Kurs aus zwei Lektionen über etwas daraus -
einen Rechner aus S1-S8, eine Projekteinheit, eine Grundlage wie das Zweierkomplement - für die
nächste Gruppe. Gleicher Ablauf; die zweite Sitzung ist für L2 und den Tausch mit einem Partner. Was
es Ihnen zeigt: ob sie es erklären können, ein gutes "Ausprobieren" wählen und vorhersehen, wo ein
Anfänger hängen bleibt. Die besten können Teil des Kurses werden.
