# The coaching framework - a course of your own, on any topic

The retro course in this repository runs on a small web app (`web/`) that knows nothing about
retro computers. It knows four things: **lessons**, the trainee's **notes** beside them, **answers**
that open only after the trainee has written something, and **trainer sheets** only trainers see.
The topic - fractions, first aid, Git, welding, a language - comes from Markdown files you write.

This folder has everything to start a course of your own (both guides also in German, `de/framework/`):

| | |
|---|---|
| [README.md](README.md) | this page: what you get, setting it up, `course.json` |
| [LESSONS.md](LESSONS.md) | writing lessons by hand: the files, their parts, a checklist |
| [coursetool.py](coursetool.py) | `new`, `lesson`, `check`, `update`, `logo` - saves typing, checks links |
| [answers.md](answers.md) | answers for the workshop notes of the trainer sheet's session (an example of answers for a page) |
| [template/](template/) | the empty course: one example lesson (L1), notes, answers, trainer sheet, German files |

## What you get

- Lessons in the browser, grouped (e.g. "Basics", "Projects"), with a progress dot per lesson.
- Notes beside each lesson, saved as the trainee types, kept per account; a "done" mark.
- Answers under the notes, locked until the trainee's notes differ from the empty template.
- Notes beside a page that is not a lesson too (a workshop, an introduction): give it a
  `notes/NAME.md` with the page's `docs` name, and answers as a section `## NAME` in an
  `answers.md` next to the page.
- Accounts: a trainer and trainees. The trainer page shows everyone's progress and notes, makes
  accounts, resets passwords; trainer sheets appear under each lesson for trainers only.
- English and German (flags in the header); a page without a German file is shown in English with
  a note. Dark mode.
- Only Python 3 (standard library). Runs on one PC, listens on 127.0.0.1 only: each trainee uses it
  on the notebook in front of them, nothing is reachable from the network.

What stays with the retro course: the start buttons for emulators (`web/launch.py`, switched off in
other courses), `tools/prepare.sh`, and the retro lessons themselves.

## Setting it up

You need Python 3 (tested with 3.14). Nothing to install.

### 1. Make the course

```sh
python3 framework/coursetool.py new ~/courses/fractions --title "Fractions for beginners"
```

This copies `template/` and the web app into the new folder. The folder stands on its own: you can
move it, put it in its own Git repository, or give it to someone without this repository.

```
fractions/
  course.json        title, groups of lessons, pages in the menu
  README.md          the course's front page: list of lessons (by hand)
  INTRO.md           the first page trainees read
  lessons/           L1-how-this-course-works.md, answers.md
  notes/             L1.md - the empty notes a trainee starts with
  trainer/           README.md (overview of sheets), L1.md
  de/                German files, same paths (optional)
  static/            logo-256.png, logo-icon.png, favicon.ico (optional)
  web/               the app - don't edit, `coursetool.py update` replaces it
  data/              accounts and notes (made on the first start, not in git)
```

Without the tool: copy `template/` to a new folder, then copy `web/serve.py`, `web/store.py`,
`web/mdlite.py`, `web/launch.py`, `web/static/app.js` and `web/static/style.css` into its `web/`.

### 2. Start it

```sh
cd ~/courses/fractions
python3 web/serve.py                  # opens http://127.0.0.1:8080
python3 web/serve.py --port 8090      # if 8080 is taken (the retro course uses it)
```

On the first start there are no accounts and the page asks for the **trainer's** account. The
trainer then makes an account for each trainee on the trainer page. From the terminal:

```sh
python3 web/serve.py --add-user anna                 # asks for the password
python3 web/serve.py --add-user kim --role trainer
python3 web/serve.py --list-users
```

Lessons are read fresh on every page view: edit a Markdown file, reload the page. Only a change to
`course.json` needs a restart.

You can also serve a course with the app of this repository, without a copy:
`python3 web/serve.py --course ~/courses/fractions` (or `COACHING_COURSE=...`).

### 3. Make it yours

1. `course.json`: title, tagline, the groups of lessons (below).
2. `README.md` and `INTRO.md`: what the course is, for whom, the rules.
3. Replace lesson L1 or keep it as the first session; add lessons (see [LESSONS.md](LESSONS.md)):
   `python3 /path/to/coaching/framework/coursetool.py lesson . L2 "Adding fractions - by hand first"`
4. A logo: `coursetool.py logo . FR` (up to 3 letters, needs Pillow), or put your own
   `logo-256.png` (256 × 256), `logo-icon.png` (64 × 64) and `favicon.ico` into `static/`.
5. Check: `coursetool.py check .` - lists each lesson and what it still lacks (notes, answers,
   trainer sheet, translation) and every link that goes nowhere.

### 4. Keep it

- Put the course in Git: everything except `data/` (the template's `.gitignore` does that).
- **Back up `data/coaching.sqlite3`** - it holds the accounts and every trainee's notes. Copy it
  while the server is stopped.
- A newer app from this repository: `coursetool.py update ~/courses/fractions`. It replaces `web/`
  only; lessons, notes and data stay.
- Several courses on one PC: each has its own folder, its own `data/`, its own port.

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

| Field | Meaning |
|---|---|
| `title` | in the header, the browser tab, on the login page |
| `tagline` | small text next to the title (optional) |
| `docs` | pages that are not lessons. `name`: letters only, the page is `/doc/NAME`. With `nav` it is listed in the menu, in this order; without, it is reachable through links only. A trainer sheet `trainer/NAME.md` appears under it for trainers; with a `notes/NAME.md` it gets a notes box |
| `groups` | the groups of lessons, in the order they are shown |
| `groups[].key` | a short name (letters, digits, `_`) |
| `groups[].folder` | the folder of its lesson files (default: the key) |
| `groups[].id` | a regular expression for the lesson ids: `L\\d+` (L1, L2 ... L12), `\\d\\d` (01, 02 ...). A file belongs to the group if its name is an id followed by `-`. Ids must be unique across all groups - give each group its own letter |
| `groups[].order` | `"number"` (default: L2 before L10), or a list of ids for your own order |
| `groups[].title`, `hint` | the heading and a line under it on the overview |
| `languages` | `["en", "de"]` by default. The first is the language of the top-level files, the others are translations in a folder of that name (`de/`, `en/`) with the same paths. `["de"]`: German only, no flags; `["de", "en"]`: German first, English in `en/` |
| `launchers` | only the retro course: its emulator start buttons. Leave it out |

Every text can be a plain string (`"title": "Fractions"`) or one per language (`{"en": ..., "de": ...}`);
a missing language falls back to the source language (the first of `languages`), then English.

## Questions

**Can trainees reach it from their own PC?** No, on purpose: it listens on 127.0.0.1. Each
notebook runs its own copy with its own accounts. The trainer reads the notes on that notebook.

**Can I write in German only?** Yes: `"languages": ["de"]` in `course.json`, lessons in German in
the top-level folders, no `de/` folder. The flags disappear and the app's own texts are German.
`["de", "en"]` keeps German as the source with English translations in `en/`. (In the retro course
English is the source and German the translation.)

**Pictures?** Not in this version: the Markdown subset has no images and shows raw HTML as text.
Describe, or hand out printouts; link to files ("On your notebook: ..." is shown for paths).

**Where do I see the format of a lesson?** In [LESSONS.md](LESSONS.md), and in the example lesson
[template/lessons/L1-how-this-course-works.md](template/lessons/L1-how-this-course-works.md)
(German: `template/de/lessons/`).
The retro course's lessons (`../basics/`, `../systems/` ...) are bigger examples of the same format.
