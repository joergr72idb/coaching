# Das Coaching-Framework - ein eigener Kurs zu jedem Thema

Der Retro-Kurs in diesem Repository läuft auf einer kleinen Web-App (`web/`), die nichts über
Retro-Computer weiß. Sie kennt vier Dinge: **Lektionen**, die **Notizen** der Auszubildenden
daneben, **Lösungen**, die sich erst öffnen, wenn die Auszubildenden etwas geschrieben haben, und
**Trainerblätter**, die nur Trainer sehen. Das Thema - Bruchrechnen, Erste Hilfe, Git, Schweißen,
eine Sprache - kommt aus Markdown-Dateien, die Sie schreiben.

Dieser Ordner enthält alles, um einen eigenen Kurs zu beginnen:

| | |
|---|---|
| [README.md](README.md) | diese Seite: was Sie bekommen, die Einrichtung, `course.json` |
| [LESSONS.md](LESSONS.md) | Lektionen von Hand schreiben: die Dateien, ihre Teile, eine Checkliste |
| [coursetool.py](coursetool.py) | `new`, `lesson`, `check`, `update`, `logo` - spart Tipparbeit, prüft Links |
| [answers.md](answers.md) | Lösungen zu den Workshop-Notizen der Sitzung des Trainerblatts (ein Beispiel für Lösungen zu einer Seite) |
| [template/](template/) | der leere Kurs: eine Beispiel-Lektion (L1), Notizen, Lösungen, Trainerblatt, deutsche Dateien |

## Was Sie bekommen

- Lektionen im Browser, in Gruppen (z. B. "Grundlagen", "Projekte"), mit einem Fortschrittspunkt pro
  Lektion.
- Notizen neben jeder Lektion, beim Tippen gespeichert, pro Konto; ein Haken "erledigt".
- Lösungen unter den Notizen, gesperrt, bis sich die Notizen von der leeren Vorlage unterscheiden.
- Notizen auch neben einer Seite, die keine Lektion ist (ein Workshop, eine Einführung): Geben Sie
  ihr eine `notes/NAME.md` mit dem `docs`-Namen der Seite, und Lösungen als Abschnitt `## NAME` in
  einer `answers.md` neben der Seite.
- Konten: ein Trainer und Auszubildende. Die Trainerseite zeigt Fortschritt und Notizen aller, legt
  Konten an, setzt Passwörter zurück; Trainerblätter erscheinen unter jeder Lektion, nur für Trainer.
- Englisch und Deutsch (Flaggen in der Kopfzeile); eine Seite ohne deutsche Datei wird mit einem
  Hinweis auf Englisch gezeigt. Dunkelmodus.
- Nur Python 3 (Standardbibliothek). Läuft auf einem PC und lauscht nur auf 127.0.0.1: Alle
  benutzen es auf dem Notebook vor sich, aus dem Netzwerk ist nichts erreichbar.

Was beim Retro-Kurs bleibt: die Start-Knöpfe für die Emulatoren (`web/launch.py`, in anderen Kursen
abgeschaltet), `tools/prepare.sh` und die Retro-Lektionen selbst.

## Einrichtung

Sie brauchen Python 3 (getestet mit 3.14). Nichts zu installieren.

### 1. Den Kurs anlegen

```sh
python3 framework/coursetool.py new ~/courses/fractions --title "Bruchrechnen für Einsteiger"
```

Das kopiert `template/` und die Web-App in den neuen Ordner. Der Ordner steht für sich: Sie können
ihn verschieben, in ein eigenes Git-Repository legen oder jemandem geben, der dieses Repository
nicht hat.

```
fractions/
  course.json        Titel, Gruppen von Lektionen, Seiten im Menü
  README.md          die Startseite des Kurses: Liste der Lektionen (von Hand)
  INTRO.md           die erste Seite, die Auszubildende lesen
  lessons/           L1-how-this-course-works.md, answers.md
  notes/             L1.md - die leeren Notizen, mit denen Auszubildende beginnen
  trainer/           README.md (Übersicht der Blätter), L1.md
  de/                deutsche Dateien, gleiche Pfade (optional)
  static/            logo-256.png, logo-icon.png, favicon.ico (optional)
  web/               die App - nicht ändern, `coursetool.py update` ersetzt sie
  data/              Konten und Notizen (entsteht beim ersten Start, nicht in Git)
```

Ohne das Werkzeug: `template/` in einen neuen Ordner kopieren, dann `web/serve.py`,
`web/store.py`, `web/mdlite.py`, `web/launch.py`, `web/static/app.js` und `web/static/style.css`
in dessen `web/` kopieren.

### 2. Starten

```sh
cd ~/courses/fractions
python3 web/serve.py                  # öffnet http://127.0.0.1:8080
python3 web/serve.py --port 8090      # falls 8080 belegt ist (der Retro-Kurs benutzt ihn)
```

Beim ersten Start gibt es noch keine Konten, und die Seite fragt nach dem Konto des **Trainers**.
Der Trainer legt dann auf der Trainerseite für jeden Auszubildenden ein Konto an. Vom Terminal aus:

```sh
python3 web/serve.py --add-user anna                 # fragt nach dem Passwort
python3 web/serve.py --add-user kim --role trainer
python3 web/serve.py --list-users
```

Lektionen werden bei jedem Seitenaufruf neu gelesen: Markdown-Datei ändern, Seite neu laden. Nur
eine Änderung an `course.json` braucht einen Neustart.

Sie können einen Kurs auch mit der App dieses Repositorys zeigen, ohne Kopie:
`python3 web/serve.py --course ~/courses/fractions` (oder `COACHING_COURSE=...`).

### 3. Zu Ihrem Kurs machen

1. `course.json`: Titel, Untertitel, die Gruppen von Lektionen (siehe unten).
2. `README.md` und `INTRO.md`: worum es im Kurs geht, für wen, die Regeln.
3. Lektion L1 ersetzen oder als erste Sitzung behalten; Lektionen hinzufügen (siehe
   [LESSONS.md](LESSONS.md)):
   `python3 /pfad/zu/coaching/framework/coursetool.py lesson . L2 "Brüche addieren - erst von Hand"`
4. Ein Logo: `coursetool.py logo . BR` (bis zu 3 Buchstaben, braucht Pillow), oder legen Sie eigene
   Dateien `logo-256.png` (256 × 256), `logo-icon.png` (64 × 64) und `favicon.ico` nach `static/`.
5. Prüfen: `coursetool.py check .` - listet jede Lektion und was ihr noch fehlt (Notizen, Lösungen,
   Trainerblatt, Übersetzung) und jeden Link, der ins Leere geht.

### 4. Pflegen

- Legen Sie den Kurs in Git: alles außer `data/` (das erledigt die `.gitignore` der Vorlage).
- **Sichern Sie `data/coaching.sqlite3`** - darin stehen die Konten und alle Notizen der
  Auszubildenden. Kopieren Sie die Datei, während der Server gestoppt ist.
- Eine neuere App aus diesem Repository: `coursetool.py update ~/courses/fractions`. Das ersetzt
  nur `web/`; Lektionen, Notizen und Daten bleiben.
- Mehrere Kurse auf einem PC: jeder hat seinen eigenen Ordner, sein eigenes `data/`, seinen eigenen
  Port.

## course.json

```json
{
  "title": "Fractions for beginners",
  "tagline": {"en": "from pizza slices to equations", "de": "von Pizzastücken zu Gleichungen"},
  "docs": [
    {"name": "INTRO", "file": "INTRO.md", "nav": {"en": "Introduction", "de": "Einführung"}},
    {"name": "README", "file": "README.md"}
  ],
  "groups": [
    {"key": "basics", "folder": "basics", "id": "B\\d+",
     "title": {"en": "Basics", "de": "Grundlagen"},
     "hint": {"en": "Start here, in order.", "de": "Beginnen Sie hier, der Reihe nach."}},
    {"key": "projects", "folder": "projects", "id": "\\d\\d", "order": ["03", "01", "02"],
     "title": {"en": "Projects", "de": "Projekte"}}
  ]
}
```

| Feld | Bedeutung |
|---|---|
| `title` | in der Kopfzeile, im Browser-Tab, auf der Anmeldeseite |
| `tagline` | kleiner Text neben dem Titel (optional) |
| `docs` | Seiten, die keine Lektionen sind. `name`: nur Buchstaben, die Seite ist `/doc/NAME`. Mit `nav` steht sie im Menü, in dieser Reihenfolge; ohne ist sie nur über Links erreichbar. Ein Trainerblatt `trainer/NAME.md` erscheint für Trainer darunter; mit einer `notes/NAME.md` bekommt sie ein Notizfeld |
| `groups` | die Gruppen von Lektionen, in der Reihenfolge, in der sie erscheinen |
| `groups[].key` | ein kurzer Name (Buchstaben, Ziffern, `_`) |
| `groups[].folder` | der Ordner ihrer Lektionsdateien (Standard: der Key) |
| `groups[].id` | ein regulärer Ausdruck für die Kennungen der Lektionen: `L\\d+` (L1, L2 ... L12), `\\d\\d` (01, 02 ...). Eine Datei gehört zur Gruppe, wenn ihr Name mit einer Kennung und `-` beginnt. Kennungen müssen über alle Gruppen eindeutig sein - geben Sie jeder Gruppe ihren eigenen Buchstaben |
| `groups[].order` | `"number"` (Standard: L2 vor L10) oder eine Liste von Kennungen für eine eigene Reihenfolge |
| `groups[].title`, `hint` | die Überschrift und eine Zeile darunter auf der Übersicht |
| `languages` | Standard `["en", "de"]`. Die erste ist die Sprache der Dateien auf oberster Ebene, die anderen sind Übersetzungen in einem Ordner dieses Namens (`de/`, `en/`) mit gleichen Pfaden. `["de"]`: nur Deutsch, keine Flaggen; `["de", "en"]`: Deutsch zuerst, Englisch in `en/` |
| `launchers` | nur der Retro-Kurs: seine Start-Knöpfe für Emulatoren. Weglassen |

Jeder Text kann eine einfache Zeichenkette sein (`"title": "Brüche"`) oder einer pro Sprache
(`{"en": ..., "de": ...}`); fehlt eine Sprache, gilt die Quellsprache (die erste in `languages`),
dann Englisch.

## Fragen

**Können Auszubildende den Kurs von ihrem eigenen PC aus erreichen?** Nein, mit Absicht: Er lauscht
auf 127.0.0.1. Jedes Notebook hat seine eigene Kopie mit eigenen Konten. Der Trainer liest die
Notizen auf diesem Notebook.

**Kann ich nur auf Deutsch schreiben?** Ja: `"languages": ["de"]` in `course.json`, die Lektionen auf
Deutsch in den Ordnern auf oberster Ebene, kein Ordner `de/`. Die Flaggen verschwinden, und die
Texte der App sind deutsch. `["de", "en"]` behält Deutsch als Quelle, mit englischen Übersetzungen
in `en/`. (Im Retro-Kurs ist Englisch die Quelle und Deutsch die Übersetzung.)

**Bilder?** In dieser Version nicht: Die Markdown-Teilmenge kennt keine Bilder und zeigt rohes HTML
als Text. Beschreiben Sie es, oder teilen Sie Ausdrucke aus; verlinken Sie Dateien (für Pfade
erscheint "Auf Ihrem Notebook: ...").

**Wo sehe ich, wie eine Lektion aufgebaut ist?** In [LESSONS.md](LESSONS.md) und in der
Beispiel-Lektion [template/lessons/L1-how-this-course-works.md](template/lessons/L1-how-this-course-works.md)
(deutsch: `template/de/lessons/`). Die Lektionen des Retro-Kurses (`../basics/`, `../systems/` ...)
sind größere Beispiele im selben Format.
