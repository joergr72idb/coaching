#!/usr/bin/env python3
"""The course in the browser: lessons, your notes next to them, answers after you've tried.

    python3 web/serve.py              the course on http://127.0.0.1:8080
    python3 web/serve.py --port 8090  another port
    python3 web/serve.py --add-user NAME [--role trainer]   create an account (asks for the password)
    python3 web/serve.py --list-users
    python3 web/serve.py --course DIR another course: a folder with a course.json (framework/README.md)

Accounts: everyone logs in. On the very first start there are no accounts yet, and the page asks
for the trainer's account. The trainer then creates the trainees' accounts on the trainer page,
sees everyone's progress and notes, the trainer sheets, and always the answers. Each person's notes
and "done" marks are stored in data/coaching.sqlite3 (web/store.py), so they can log out and pick up
where they stopped. The files notes/*.md stay as they are: they are the empty templates.

The Markdown files stay the source: lessons are read fresh on every page view. Only Python's
standard library. Listens on 127.0.0.1 only - nobody else on the network can reach it.

The course: what the groups of lessons are, their folders and hints, the pages in the menu, the
title - all comes from course.json in the course folder (this folder's own, or --course DIR /
COACHING_COURSE). The program itself only knows lessons, notes, answers and trainer sheets; how to
build a course of your own is in framework/README.md.

Languages: English is the source. German translations live in de/ with the same paths and file
names (de/basics/B1-number-systems.md ...). The flags in the header switch; the choice is kept in a
cookie. A file without a translation is shown in English with a note.
"""
import argparse
import getpass
import html
import json
import os
import re
import subprocess
import sys
import threading
import webbrowser
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mdlite  # noqa: E402
from store import SESSION_DAYS, Store  # noqa: E402
import launch  # noqa: E402

WEB = Path(__file__).resolve().parent             # the program: web/ of the coaching folder
ROOT = WEB.parent                                  # the course shown; --course changes it (set_course)
NOTES = ROOT / "notes"
DB_PATH = None
COURSE = {}
GROUPS = []
DOCS = {}
STORE = None
LANGS = ("en", "de")                               # what the app's own texts exist in
CUR = threading.local()                            # language, user and their work for this request


def lang():
    return getattr(CUR, "lang", "en")


def theme():
    """"light" or "dark" if chosen with the header button, "" = follow the system."""
    return getattr(CUR, "theme", "")


def me():
    return getattr(CUR, "user", None)


def is_trainer():
    return bool(me()) and me()["role"] == "trainer"


def set_course(folder):
    """Read <folder>/course.json: the groups of lessons, the menu pages, the title."""
    global ROOT, NOTES, COURSE, GROUPS, DOCS, DB_PATH
    ROOT = Path(folder).resolve()
    NOTES = ROOT / "notes"
    cfg = ROOT / "course.json"
    if not cfg.is_file():
        sys.exit("No course.json in %s - see framework/README.md" % ROOT)
    try:
        COURSE = json.loads(cfg.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit("%s is not valid JSON: %s" % (cfg, e))
    GROUPS = []
    for g in COURSE.get("groups", []):
        if not re.fullmatch(r"\w+", g.get("key", "")) or not g.get("id"):
            sys.exit("%s: every group needs a \"key\" (letters, digits, _) and an \"id\" pattern" % cfg)
        GROUPS.append(g)
    langs = COURSE.get("languages") or ["en", "de"]
    if not isinstance(langs, list) or not set(langs) <= set(LANGS):
        sys.exit("%s: \"languages\" must be a list of %s" % (cfg, ", ".join(LANGS)))
    COURSE["languages"] = langs
    DOCS = {d["name"]: ROOT / d["file"] for d in COURSE.get("docs", []) if re.fullmatch(r"\w+", d.get("name", ""))}
    DB_PATH = Path(os.environ.get("COACHING_DB", ROOT / "data" / "coaching.sqlite3"))
    _template_file.cache_clear()


def source_lang():
    """The language of the top-level files: the first of course.json's "languages" (English by default).
    The others are translations in <lang>/ with the same paths."""
    return COURSE["languages"][0]


def tr(value):
    """A text from course.json: a plain string, or {"en": ..., "de": ...} (source language if missing)."""
    if isinstance(value, dict):
        return value.get(lang()) or value.get(source_lang()) or value.get("en") or ""
    return value or ""


def group(key):
    return next(g for g in GROUPS if g["key"] == key)


# every text of the interface, in both languages ("Sie" in German)
T = {
    "en": {
        "theme_title": "Dark mode on/off", "trainer_view": "trainer view",
        "overview": "Overview", "trainer": "Trainer", "trainer_sheets": "Trainer sheets",
        "new": "not started", "started": "in progress", "done": "done",
        "your_course": "Your course",
        "lead": "Read the lesson, <strong>write your prediction before you run anything</strong>, then "
                "check. Your notes are saved to your account as you type.",
        "progress": "%d of %d done &middot; %d in progress",
        "continue": "Continue with", "next": "Next:",
        "your_notes": "Your notes", "wider": "Wider notes", "lesson_done": "Lesson done",
        "show_answers": "Show the answers",
        "no_answers": "No answer sheet for this one - talk it through with your trainer.",
        "trainer_sheet": "Trainer sheet",
        "answers_link": "Answers open under your notes, once you've written something",
        "on_notebook": "On your notebook: %s",
        "write_first": "Write your own answers first - then compare.",
        "no_answers_api": "No answers for this lesson.",
        "not_found": "Not found", "back": "Back to the overview",
        "untranslated": "", "untranslated_any": "This page is not translated yet - here is the original.",
        "lang_title": "Language",
        # accounts
        "login": "Log in", "logout": "Log out", "name": "Name", "password": "Password",
        "login_lead": "Log in to continue where you stopped.",
        "login_wrong": "Name or password is wrong.",
        "setup": "First start: the trainer's account",
        "setup_lead": "There are no accounts on this notebook yet. Create the trainer's account first - "
                      "the trainer then creates an account for each trainee.",
        "password2": "Password again", "create": "Create",
        "pw_mismatch": "The two passwords are different.",
        "err_name": "Please enter a name (up to 40 characters).",
        "err_password": "The password needs at least 4 characters.",
        "err_exists": "This name is already taken.",
        "signed_in": "Logged in as %s",
        "trainees": "Trainees", "trainer_page": "Trainer page",
        "trainer_lead": "Everyone with an account on this notebook. A dot per lesson; click a name to read the notes.",
        "add_account": "New account", "role": "Role", "role_trainee": "Trainee", "role_trainer": "Trainer",
        "account_added": "Account %s created.",
        "new_password": "New password", "set_password": "Set", "password_set": "New password for %s set.",
        "delete": "Delete", "deleted": "Account %s deleted.",
        "delete_confirm": "Delete this account and all its notes? This cannot be undone.",
        "no_self_delete": "You cannot delete your own account.",
        "nobody": "No accounts yet.",
        "notes_of": "Notes of %s", "no_notes": "Nothing written yet.",
        "done_count": "%d done", "last_change": "last change",
        "col_name": "Name",
        # start buttons
        "start_machine": "Start the %s", "start_exercise": "Start exercise %s",
        "launch_running": "running - in its own window", "launch_stop": "Stop",
        "launch_started": "starting - a terminal window and the emulator open",
        "launch_missing": "Not set up yet: %s is missing. Run tools/prepare.sh --setup (or ask your trainer).",
        "launch_display": "No screen found: start the course from the desktop, not over SSH.",
        "launch_noterminal": "No terminal program found (gnome-terminal, konsole, xterm ...).",
        "launch_hint": "Opens in its own window; a terminal window next to it shows messages "
                       "(and is where you type debugger commands).",
    },
    "de": {
        "theme_title": "Dunkelmodus ein/aus", "trainer_view": "Trainer-Ansicht",
        "overview": "Übersicht", "trainer": "Trainer", "trainer_sheets": "Trainerblätter",
        "new": "nicht begonnen", "started": "in Arbeit", "done": "erledigt",
        "your_course": "Ihr Kurs",
        "lead": "Lesen Sie die Lektion, <strong>schreiben Sie Ihre Vorhersage auf, bevor Sie etwas "
                "starten</strong>, und prüfen Sie dann. Ihre Notizen werden beim Tippen in Ihrem Konto "
                "gespeichert.",
        "progress": "%d von %d erledigt &middot; %d in Arbeit",
        "continue": "Weiter mit", "next": "Als Nächstes:",
        "your_notes": "Ihre Notizen", "wider": "Notizen breiter", "lesson_done": "Lektion erledigt",
        "show_answers": "Lösungen zeigen",
        "no_answers": "Zu dieser Lektion gibt es kein Lösungsblatt - besprechen Sie sie mit Ihrem Trainer.",
        "trainer_sheet": "Trainerblatt",
        "answers_link": "Die Lösungen öffnen sich unter Ihren Notizen, sobald Sie etwas geschrieben haben",
        "on_notebook": "Auf Ihrem Notebook: %s",
        "write_first": "Schreiben Sie zuerst Ihre eigenen Antworten - dann vergleichen Sie.",
        "no_answers_api": "Keine Lösungen für diese Lektion.",
        "not_found": "Nicht gefunden", "back": "Zurück zur Übersicht",
        "untranslated": "Diese Seite ist noch nicht übersetzt - hier steht das englische Original.",
        "untranslated_any": "Diese Seite ist noch nicht übersetzt - hier steht das Original.",
        "lang_title": "Sprache",
        # accounts
        "login": "Anmelden", "logout": "Abmelden", "name": "Name", "password": "Passwort",
        "login_lead": "Melden Sie sich an, um dort weiterzumachen, wo Sie aufgehört haben.",
        "login_wrong": "Name oder Passwort ist falsch.",
        "setup": "Erster Start: das Konto des Trainers",
        "setup_lead": "Auf diesem Notebook gibt es noch keine Konten. Legen Sie zuerst das Konto des Trainers an - "
                      "der Trainer legt dann für jeden Auszubildenden ein Konto an.",
        "password2": "Passwort wiederholen", "create": "Anlegen",
        "pw_mismatch": "Die beiden Passwörter sind verschieden.",
        "err_name": "Bitte geben Sie einen Namen ein (bis 40 Zeichen).",
        "err_password": "Das Passwort braucht mindestens 4 Zeichen.",
        "err_exists": "Dieser Name ist schon vergeben.",
        "signed_in": "Angemeldet als %s",
        "trainees": "Auszubildende", "trainer_page": "Trainerseite",
        "trainer_lead": "Alle mit einem Konto auf diesem Notebook. Ein Punkt pro Lektion; klicken Sie auf einen "
                        "Namen, um die Notizen zu lesen.",
        "add_account": "Neues Konto", "role": "Rolle", "role_trainee": "Auszubildende/r", "role_trainer": "Trainer",
        "account_added": "Konto %s angelegt.",
        "new_password": "Neues Passwort", "set_password": "Setzen", "password_set": "Neues Passwort für %s gesetzt.",
        "delete": "Löschen", "deleted": "Konto %s gelöscht.",
        "delete_confirm": "Dieses Konto und alle seine Notizen löschen? Das lässt sich nicht rückgängig machen.",
        "no_self_delete": "Ihr eigenes Konto können Sie nicht löschen.",
        "nobody": "Noch keine Konten.",
        "notes_of": "Notizen von %s", "no_notes": "Noch nichts geschrieben.",
        "done_count": "%d erledigt", "last_change": "zuletzt geändert",
        "col_name": "Name",
        # start buttons
        "start_machine": "%s starten", "start_exercise": "Übung %s starten",
        "launch_running": "läuft - in einem eigenen Fenster", "launch_stop": "Stoppen",
        "launch_started": "startet - ein Terminalfenster und der Emulator öffnen sich",
        "launch_missing": "Noch nicht eingerichtet: %s fehlt. Führen Sie tools/prepare.sh --setup aus (oder fragen Sie Ihren Trainer).",
        "launch_display": "Kein Bildschirm gefunden: Starten Sie den Kurs vom Desktop aus, nicht über SSH.",
        "launch_noterminal": "Kein Terminalprogramm gefunden (gnome-terminal, konsole, xterm ...).",
        "launch_hint": "Öffnet sich in einem eigenen Fenster; ein Terminalfenster daneben zeigt Meldungen "
                       "(und dort tippen Sie Debugger-Befehle).",
    },
}


def t(key):
    return T[lang()][key]


def esc(s):
    return html.escape(str(s))


def localized(path):
    """The file in the current language: de/<same path> if it exists, else the source file."""
    if lang() != source_lang():
        alt = ROOT / lang() / path.relative_to(ROOT)
        if alt.exists():
            return alt
    return path


# ---------------------------------------------------------------- the course on disk

def first_heading(path):
    for line in localized(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def lessons():
    """All lessons in course order: {id: {...}} (insertion-ordered)."""
    found = {}
    for g in GROUPS:
        folder = g.get("folder", g["key"])
        items = []
        for f in sorted((ROOT / folder).glob("*.md")):
            m = re.match(r"(%s)-" % g["id"], f.name)
            if not m:
                continue
            lid = m.group(1)
            title = first_heading(f)
            # "B1: ...", "Unit 4: ...", "Einheit 4: ..." - the id in the heading is shown apart already
            num = re.sub(r"^\D*0*(?=\d)", "", lid)
            title = re.sub(r"^(?:%s|\w+ %s):\s*" % (re.escape(lid), re.escape(num)), "", title)
            items.append({"id": lid, "group": g["key"], "folder": folder, "file": f, "title": title})
        order = g.get("order", "number")
        if order == "readme":
            order = readme_order()
        if isinstance(order, list):
            order = [str(x) for x in order]
            items.sort(key=lambda it: (order.index(it["id"]) if it["id"] in order
                                       else order.index(it["id"].lstrip("0")) if it["id"].lstrip("0") in order
                                       else len(order), natural(it["id"])))
        else:
            items.sort(key=lambda it: natural(it["id"]))
        for it in items:
            found[it["id"]] = it
    return found


def natural(lid):
    """B2 before B10: the letters, then the number."""
    m = re.match(r"(\D*)(\d*)(.*)", lid)
    return (m.group(1), int(m.group(2) or 0), m.group(3))


def readme_order():
    """"Suggested order: 4 first, then 1, 16, ..." in the course's README.md, as a list of numbers."""
    f = ROOT / "README.md"
    if not f.exists():
        return []
    m = re.search(r"Suggested order:(.*?)\.\s*$", f.read_text(encoding="utf-8"), re.S | re.M)
    if not m:
        return []
    body = re.sub(r"\([^)]*\)", "", m.group(1))
    return re.findall(r"\b(\d+)\b", body)


def notes_pages():
    """Doc pages with notes beside them: those with a notes/<NAME>.md (e.g. a workshop's notes)."""
    return {name: f for name, f in DOCS.items() if (NOTES / ("%s.md" % name)).is_file()}


def answers_files(lid):
    """<group folder>/answers.md for a lesson, then any answers-*.md beside it (answers kept apart,
    e.g. for lessons added from another folder); for a doc page with notes, the same next to the page."""
    it = lessons().get(lid)
    if it:
        folder = ROOT / it["folder"]
    else:
        page_ = notes_pages().get(lid)
        if not page_:
            return []
        folder = page_.parent
    return [folder / "answers.md"] + sorted(folder.glob("answers-*.md"))


def answers_file(lid):
    """The file that holds the lesson's answers (for links in them), or the first place to look."""
    files = answers_files(lid)
    for f in files:
        if _answers_in(f, lid) is not None:
            return f
    return files[0] if files else None


def _answers_in(f, lid):
    if not f.exists():
        return None
    text = localized(f).read_text(encoding="utf-8")
    m = re.search(r"^## %s\b.*?$(.*?)(?=^## |\Z)" % re.escape(lid), text, re.S | re.M)
    return m.group(1).strip() if m else None


def answers_for(lid):
    for f in answers_files(lid):
        a = _answers_in(f, lid)
        if a is not None:
            return a
    return None


def trainer_sheet(lid):
    f = ROOT / "trainer" / ("%s.md" % lid)
    return f if f.exists() else None


def template(lid, lg=None):
    """The empty notes for a lesson in the current language: <lang>/notes/<lesson>.md for a
    translation if there is one, else notes/<lesson>.md."""
    lg = lg or lang()
    if lg != source_lang():
        t = _template_file("%s/notes/%s.md" % (lg, lid))
        if t is not None:
            return t
    return _template_file("notes/%s.md" % lid) or ""


@lru_cache(maxsize=None)
def _template_file(rel):
    """A notes template as committed (git HEAD), else the file; None if there is none."""
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:%s" % rel],
                           capture_output=True, text=True, timeout=5)
        if r.returncode == 0:
            return r.stdout
    except (OSError, subprocess.SubprocessError):
        pass
    f = ROOT / rel
    return f.read_text(encoding="utf-8") if f.exists() else None


def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


def work_of(user_id=None):
    """All work of a user ({lesson: row}); for the logged-in user cached for this request."""
    if user_id is None or (me() and user_id == me()["id"]):
        if getattr(CUR, "work", None) is None:
            CUR.work = STORE.all_work(me()["id"]) if me() else {}
        return CUR.work
    return STORE.all_work(user_id)


def written(lid, work):
    w = work.get(lid)
    # written = differs from the empty notes in every language (an untouched English template
    # doesn't count as written when the page is viewed in German)
    return bool(w) and w["text"] is not None and \
        _norm(w["text"]) not in {_norm(template(lid, lg)) for lg in COURSE["languages"]}


def status(lid, work=None):
    work = work_of() if work is None else work
    w = work.get(lid)
    if w and w["done"]:
        return "done"
    return "started" if written(lid, work) else "new"


# ---------------------------------------------------------------- links inside the Markdown

def make_linker(src):
    """Relative .md links to known pages become course links; other files are shown as paths."""
    known = {str(it["file"].resolve()): "/lesson/%s" % lid for lid, it in lessons().items()}
    for name, f in DOCS.items():
        known[str(f.resolve())] = "/doc/%s" % name
    if is_trainer():
        known[str((ROOT / "trainer" / "README.md").resolve())] = "/doc/trainer"
        for f in (ROOT / "trainer").glob("*.md"):
            if f.name != "README.md":
                known[str(f.resolve())] = ("/doc/%s#trainer" if f.stem in DOCS else "/lesson/%s#trainer") % f.stem

    def link(target):
        if re.match(r"^(https?:|mailto:)", target):
            return target, ""
        if target.startswith("#"):
            return target, ""
        path, _, frag = target.partition("#")
        full = (src.parent / unquote(path)).resolve()
        if str(full) in known:
            return known[str(full)] + ("#" + frag if frag and "#" not in known[str(full)] else ""), ""
        if full.name == "answers.md" or re.match(r"answers-.*\.md$", full.name):
            return None, t("answers_link")
        try:
            rel = os.path.relpath(full, ROOT)
        except ValueError:
            rel = target
        return None, t("on_notebook") % rel
    return link


def md(src, text=None):
    """Render src (an English path) in the current language; links resolve as in the original."""
    if text is None:
        text = localized(src).read_text(encoding="utf-8")
    return mdlite.render(text, make_linker(src))


def untranslated(src):
    if lang() != source_lang() and localized(src) == src:
        return '<p class="untranslated">%s</p>' % t("untranslated" if source_lang() == "en" else "untranslated_any")
    return ""


# ---------------------------------------------------------------- pages

FLAGS = {
    # drawn, not emoji: flag emojis don't show on every system
    "en": '<svg viewBox="0 0 60 30" aria-hidden="true"><clipPath id="uk"><path d="M0,0v30h60V0z"/></clipPath>'
          '<clipPath id="uk2"><path d="M30,15h30v15zv15H0zH0V0zV0h30z"/></clipPath><g clip-path="url(#uk)">'
          '<path d="M0,0v30h60V0z" fill="#012169"/><path d="M0,0 60,30M60,0 0,30" stroke="#fff" stroke-width="6"/>'
          '<path d="M0,0 60,30M60,0 0,30" clip-path="url(#uk2)" stroke="#C8102E" stroke-width="4"/>'
          '<path d="M30,0v30M0,15h60" stroke="#fff" stroke-width="10"/>'
          '<path d="M30,0v30M0,15h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    "de": '<svg viewBox="0 0 5 3" aria-hidden="true"><path d="M0,0h5v3H0z" fill="#000"/>'
          '<path d="M0,1h5v2H0z" fill="#D00"/><path d="M0,2h5v1H0z" fill="#FFCE00"/></svg>',
}
LANG_NAME = {"en": "English", "de": "Deutsch"}


def page(title, body, active=None, nav=True):
    navhtml = []
    if nav and me():
        groups = {}
        for lid, it in lessons().items():
            groups.setdefault(it["group"], []).append(it)
        navhtml = ['<a class="home%s" href="/">%s</a>' % (" on" if active == "home" else "", t("overview"))]
        for d in COURSE.get("docs", []):
            if d.get("nav") and d.get("name") in DOCS:
                navhtml.append('<a class="%s" href="/doc/%s">%s</a>' % ("on" if active == d["name"] else "",
                                                                       d["name"], esc(tr(d["nav"]))))
        for g in GROUPS:
            navhtml.append('<div class="navgroup">%s</div>' % esc(tr(g.get("title", g["key"]))))
            for it in groups.get(g["key"], []):
                st = status(it["id"])
                navhtml.append('<a class="%s" href="/lesson/%s"><span class="dot %s" title="%s"></span>'
                               '<b>%s</b> %s</a>' % ("on" if active == it["id"] else "", it["id"], st,
                                                     t(st), it["id"], esc(it["title"].split(" - ")[0])))
        if is_trainer():
            navhtml.append('<div class="navgroup">%s</div>' % t("trainer"))
            navhtml.append('<a class="%s" href="/trainer">%s</a>' % ("on" if active == "trainerpage" else "",
                                                                     t("trainer_page")))
            navhtml.append('<a class="%s" href="/doc/trainer">%s</a>' % ("on" if active == "trainer" else "",
                                                                         t("trainer_sheets")))
    flags = "".join('<button class="flag%s" data-lang="%s" title="%s" aria-label="%s"%s>%s</button>' % (
        " on" if l == lang() else "", l, LANG_NAME[l], LANG_NAME[l],
        ' aria-pressed="true"' if l == lang() else "", FLAGS[l]) for l in COURSE["languages"]) \
        if len(COURSE["languages"]) > 1 else ""
    who = ""
    if me():
        who = ('<form class="who" method="post" action="/logout"><span>%s</span>'
               '<button class="linkbutton">%s</button></form>' % (t("signed_in") % esc(me()["name"]), t("logout")))
    return """<!doctype html>
<html lang="%s"%s><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s - %s</title>
<link rel="stylesheet" href="/static/style.css">
<link rel="icon" href="/static/favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="/static/logo-icon.png">
</head><body class="%s">
<header><button id="navtoggle" aria-label="Menu">&#9776;</button>
<a class="brand" href="/"><img src="/static/logo-icon.png" alt="">%s <span>%s</span></a>%s%s<div class="langs" role="group" aria-label="%s"><button class="theme" type="button" title="%s" aria-label="%s"><svg class="moon" viewBox="0 0 24 24" fill="currentColor"><path d="M20 15.5A8.5 8.5 0 0 1 8.5 4a8.5 8.5 0 1 0 11.5 11.5z"/></svg><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><path d="M12 1.5v2.5M12 20v2.5M1.5 12H4M20 12h2.5M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/></svg></button>%s</div></header>
<nav id="nav">%s</nav>
<main>%s</main>
<script src="/static/app.js"></script>
</body></html>""" % (lang(), ' data-theme="%s"' % theme() if theme() else "", esc(title), esc(course_title()), " ".join(c for c in ("trainer" if is_trainer() else "",
                                                              "nonav" if not navhtml else "") if c),
                     esc(course_title()), esc(tr(COURSE.get("tagline"))), '<span class="badge">%s</span>' % t("trainer_view") if is_trainer() else "",
                     who, t("lang_title"), t("theme_title"), t("theme_title"), flags, "\n".join(navhtml), body)


def course_title():
    return tr(COURSE.get("title")) or "Coaching"


def overview():
    ls = lessons()
    counts = {"new": 0, "started": 0, "done": 0}
    rows = []
    for g in GROUPS:
        key = g["key"]
        cards = []
        for it in (x for x in ls.values() if x["group"] == key):
            st = status(it["id"])
            counts[st] += 1
            cards.append('<a class="card %s" href="/lesson/%s"><span class="id">%s</span>'
                         '<span class="t">%s</span><span class="st">%s</span></a>'
                         % (st, it["id"], it["id"], esc(it["title"]), t(st)))
        hint = tr(g.get("hint"))
        rows.append('<section><h2>%s</h2>%s<div class="cards">%s</div></section>'
                    % (esc(tr(g.get("title", key))), '<p class="hint">%s</p>' % esc(hint) if hint else "",
                       "".join(cards)))
    total = sum(counts.values())
    pct = round(100 * counts["done"] / total) if total else 0
    nxt = next((it for it in ls.values() if status(it["id"]) == "started"), None) or \
        next((it for it in ls.values() if status(it["id"]) == "new"), None)
    cont = ('<a class="button" href="/lesson/%s">%s %s: %s</a>' % (
        nxt["id"], t("continue") if status(nxt["id"]) == "started" else t("next"), nxt["id"],
        esc(nxt["title"]))) if nxt else ""
    body = """<div class="overview">
<h1>%s</h1>
<p class="lead">%s</p>
<div class="progress"><div class="bar"><span style="width:%d%%"></span></div>
<span>%s</span></div>
%s
%s
</div>""" % (t("your_course"), t("lead"), pct, t("progress") % (counts["done"], total, counts["started"]),
             cont, "".join(rows))
    return page(t("overview"), body, "home")


def launch_box(key):
    """A start button for one entry of launch.LAUNCHES (a machine: S1-S9, P1; or a B10 exercise)."""
    name = launch.LAUNCHES[key][2]
    label = t("start_machine") % name if key[0] in "SP" else \
        t("start_exercise") % key.split("-")[1] + ': <code>%s</code>' % esc(name)
    miss = launch.missing(key)
    note = ""
    if miss == "DISPLAY":
        note = t("launch_display")
    elif miss:
        note = t("launch_missing") % miss
    return ('<div class="launch" data-key="%s" data-running="%s"><button class="button small launchbtn"%s>&#9654; %s</button>'
            '<button class="button small danger stopbtn" hidden>%s</button>'
            '<span class="launchstate">%s</span><div class="hint">%s</div></div>' % (
                key, esc(t("launch_running")), " disabled" if miss else "", label, t("launch_stop"), esc(note), t("launch_hint")))


def with_launchers(lid, content):
    """S1-S9, P1: a button under section 6 (Try it). B10: one under each exercise that has one.
    Only in a course whose course.json says "launchers": true (the retro course's own)."""
    if not COURSE.get("launchers"):
        return content
    if lid in launch.LAUNCHES:
        return re.sub(r'(<h2 id="[^"]*">6\. [^<]*</h2>)', lambda m: m.group(1) + launch_box(lid), content,
                      count=1)
    if lid == "B10":
        def ex(m):
            key = "B10-%s" % m.group(2)
            return m.group(0) + (launch_box(key) if key in launch.LAUNCHES else "")
        return re.sub(r'<h2 id="[^"]*">(Exercise|Übung) (\d+)[^<]*</h2>', ex, content)
    return content


def lesson_page(lid):
    ls = lessons()
    it = ls[lid]
    content, _ = md(it["file"])
    content = untranslated(it["file"]) + with_launchers(lid, content)
    ids = list(ls)
    k = ids.index(lid)
    prev_l = ls[ids[k - 1]] if k > 0 else None
    next_l = ls[ids[k + 1]] if k + 1 < len(ids) else None
    pager = '<div class="pager">%s%s</div>' % (
        '<a href="/lesson/%s">&larr; %s %s</a>' % (prev_l["id"], prev_l["id"], esc(prev_l["title"])) if prev_l else "<span></span>",
        '<a href="/lesson/%s">%s %s &rarr;</a>' % (next_l["id"], next_l["id"], esc(next_l["title"])) if next_l else "")
    trainer = ""
    if is_trainer() and trainer_sheet(lid):
        th, _ = md(trainer_sheet(lid))
        trainer = '<section id="trainer" class="trainersheet"><div class="label">%s</div>%s%s</section>' % (
            t("trainer_sheet"), untranslated(trainer_sheet(lid)), th)
    body = """<div class="lesson">
<article class="md">%s%s%s</article>
%s
</div>""" % (content, trainer, pager, notes_aside(lid))
    return page("%s %s" % (lid, it["title"]), body, lid)


def notes_aside(lid):
    """The notes box: the user's notes for lid (a lesson, or a doc page with notes/<NAME>.md)."""
    has_answers = answers_for(lid) is not None
    w = work_of().get(lid) or {"text": None, "done": 0, "updated": 0.0}
    notes_text = w["text"] if w["text"] is not None else template(lid)
    side = """<aside class="notes" data-lesson="%s" data-mtime="%r" data-answers="%s" data-trainer="%s">
<div class="noteshead"><strong>%s</strong>
<span id="saved" class="saved"></span><button id="notesmax" title="%s">&#x2922;</button></div>
<textarea id="notes" spellcheck="false">%s</textarea>
<div class="notesfoot">
<label class="done"><input type="checkbox" id="done"%s> %s</label>
%s
</div>
<div id="answers" class="answers"></div>
</aside>""" % (lid, float(w["updated"]), "1" if has_answers else "0", "1" if is_trainer() else "0",
               t("your_notes"), t("wider"), esc(notes_text), " checked" if w["done"] else "", t("lesson_done"),
               '<button id="showanswers" class="button small">%s</button>' % t("show_answers") if has_answers else
               '<span class="hint">%s</span>' % t("no_answers"))
    return side


def doc_page(name):
    src = DOCS.get(name)
    if name == "trainer" and is_trainer():
        src = ROOT / "trainer" / "README.md"
    if not src or not src.exists():
        return None
    content, _ = md(src)
    trainer = ""
    if is_trainer() and name in DOCS and name != "README" and trainer_sheet(name):
        th, _ = md(trainer_sheet(name))
        trainer = '<section id="trainer" class="trainersheet"><div class="label">%s</div>%s%s</section>' % (
            t("trainer_sheet"), untranslated(trainer_sheet(name)), th)
    if name in notes_pages():
        return page(first_heading(src), '<div class="lesson"><article class="md">%s%s%s</article>%s</div>' % (
            untranslated(src), content, trainer, notes_aside(name)), name)
    return page(first_heading(src), '<div class="doc"><article class="md">%s%s%s</article></div>' % (
        untranslated(src), content, trainer), name)


def form_page(title, lead, fields, button, action, error=""):
    rows = "".join('<label>%s<input name="%s" type="%s"%s></label>' % (
        label, name, typ, ' autofocus' if i == 0 else "") for i, (label, name, typ) in enumerate(fields))
    body = """<div class="formpage"><img class="logo" src="/static/logo-256.png" alt="%s">
<form class="panel form" method="post" action="%s">
<h1>%s</h1><p class="hint">%s</p>%s%s
<button class="button">%s</button></form></div>""" % (
        esc(course_title()), action, title, lead, '<p class="error">%s</p>' % error if error else "", rows, button)
    return page(title, body, nav=False)


def login_page(error=""):
    return form_page(t("login"), t("login_lead"), [(t("name"), "name", "text"), (t("password"), "password", "password")],
                     t("login"), "/login", error)


def setup_page(error=""):
    return form_page(t("setup"), t("setup_lead"),
                     [(t("name"), "name", "text"), (t("password"), "password", "password"),
                      (t("password2"), "password2", "password")], t("create"), "/setup", error)


def account_error(e):
    return {"name": t("err_name"), "password": t("err_password"), "exists": t("err_exists")}.get(str(e), str(e))


def trainer_page(msg="", error=""):
    ls = list(lessons())
    head = "".join('<th class="lid">%s</th>' % lid for lid in ls)
    rows = []
    for u in STORE.users():
        work = STORE.all_work(u["id"])
        cells = "".join('<td><span class="dot %s" title="%s %s"></span></td>' % (
            st, lid, t(st)) for lid, st in ((lid, status(lid, work)) for lid in ls))
        done = sum(1 for lid in ls if status(lid, work) == "done")
        role = t("role_trainer") if u["role"] == "trainer" else ""
        actions = ('<form method="post" action="/trainer/password" class="inline">'
                   '<input type="hidden" name="id" value="%d"><input name="password" type="password" '
                   'placeholder="%s" aria-label="%s"><button class="button small">%s</button></form>' % (
                       u["id"], t("new_password"), t("new_password"), t("set_password")))
        if u["id"] != me()["id"]:
            actions += ('<form method="post" action="/trainer/delete" class="inline" data-confirm="%s">'
                        '<input type="hidden" name="id" value="%d"><button class="button small danger">%s</button>'
                        '</form>' % (esc(t("delete_confirm")), u["id"], t("delete")))
        rows.append('<tr><th class="who"><a href="/trainer/user/%d">%s</a> <small>%s</small><br><small>%s</small></th>'
                    '%s<td class="actions">%s</td></tr>' % (u["id"], esc(u["name"]), role,
                                                            t("done_count") % done, cells, actions))
    table = ('<div class="tablewrap"><table class="grid"><thead><tr><th>%s</th>%s<th></th></tr></thead>'
             '<tbody>%s</tbody></table></div>' % (t("col_name"), head, "".join(rows))) if rows else \
        '<p>%s</p>' % t("nobody")
    add = """<form class="panel form wide" method="post" action="/trainer/add">
<h2>%s</h2>
<div class="formrow"><label>%s<input name="name" type="text"></label>
<label>%s<input name="password" type="password"></label>
<label>%s<select name="role"><option value="trainee">%s</option><option value="trainer">%s</option></select></label>
<button class="button">%s</button></div></form>""" % (
        t("add_account"), t("name"), t("password"), t("role"), t("role_trainee"), t("role_trainer"), t("create"))
    body = '<div class="doc trainerpage"><h1>%s</h1><p class="lead">%s</p>%s%s%s%s</div>' % (
        t("trainees"), t("trainer_lead"), '<p class="ok">%s</p>' % msg if msg else "",
        '<p class="error">%s</p>' % error if error else "", table, add)
    return page(t("trainer_page"), body, "trainerpage")


def user_notes_page(uid):
    u = STORE.user(uid)
    if not u:
        return None
    work = STORE.all_work(uid)
    parts = []
    pages = [(lid, it["title"], "/lesson/" + lid) for lid, it in lessons().items()] + \
        [(name, first_heading(f), "/doc/" + name) for name, f in notes_pages().items()]
    for lid, title, href in pages:
        st = status(lid, work)
        if st == "new":
            continue
        w = work.get(lid) or {}
        text = w.get("text") if w.get("text") is not None else ""
        parts.append('<section class="usernotes"><h2><span class="dot %s"></span> <a href="%s">%s %s</a> '
                     '<small>%s</small></h2><pre class="notestext">%s</pre></section>' % (
                         st, href, lid, esc(title), t(st), esc(text) if written(lid, work) else
                         esc(t("no_notes"))))
    body = '<div class="doc"><p><a href="/trainer">&larr; %s</a></p><h1>%s</h1>%s</div>' % (
        t("trainer_page"), t("notes_of") % esc(u["name"]), "".join(parts) or "<p>%s</p>" % t("no_notes"))
    return page(t("notes_of") % u["name"], body, "trainerpage")


# ---------------------------------------------------------------- HTTP

class Handler(BaseHTTPRequestHandler):
    server_version = "coaching"

    def log_message(self, fmt, *args):
        if os.environ.get("COACHING_LOG"):
            super().log_message(fmt, *args)

    def send(self, code, body, ctype="text/html; charset=utf-8", headers=()):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def json(self, obj, code=200):
        self.send(code, json.dumps(obj), "application/json")

    def redirect(self, where, headers=()):
        self.send(303, "", "text/plain", [("Location", where)] + list(headers))

    def cookie(self, name):
        m = re.search(r"(?:^|;\s*)%s=([^;]+)" % re.escape(name), self.headers.get("Cookie") or "")
        return m.group(1).strip() if m else None

    def begin(self):
        """Language, logged-in user and an empty work cache for this request."""
        lg = self.cookie("lang")
        CUR.lang = lg if lg in COURSE["languages"] else source_lang()
        th = self.cookie("theme")
        CUR.theme = th if th in ("light", "dark") else ""
        CUR.user = STORE.session_user(self.cookie("cs"))
        CUR.work = None

    def lesson_id(self, part):
        lid = unquote(part)
        return lid if lid in lessons() or lid in notes_pages() else None

    def session_cookie(self, token, max_age):
        return ("Set-Cookie", "cs=%s; Path=/; HttpOnly; SameSite=Lax; Max-Age=%d" % (token, max_age))

    def do_GET(self):
        path = urlparse(self.path).path
        try:
            self.begin()
            m = re.fullmatch(r"/static/([\w-][\w.-]*)", path)
            # a course may bring its own logo-icon.png, logo-256.png, favicon.ico in <course>/static/
            f = next((d / m.group(1) for d in (ROOT / "static", WEB / "static") if m and (d / m.group(1)).is_file()), None)
            if f:
                ctype = {".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8",
                         ".png": "image/png", ".ico": "image/x-icon"}.get(f.suffix, "application/octet-stream")
                return self.send(200, f.read_bytes(), ctype)
            if STORE.count_users() == 0:
                return self.send(200, setup_page()) if path == "/setup" else self.redirect("/setup")
            if path == "/login":
                return self.redirect("/") if me() else self.send(200, login_page())
            if not me():
                if path.startswith("/api/"):
                    return self.json({"error": "login"}, 401)
                return self.redirect("/login")
            if path == "/":
                return self.send(200, overview())
            m = re.fullmatch(r"/lesson/([^/]+)", path)
            if m and self.lesson_id(m.group(1)):
                return self.send(200, lesson_page(m.group(1)))
            m = re.fullmatch(r"/doc/(\w+)", path)
            if m:
                p = doc_page(m.group(1))
                if p:
                    return self.send(200, p)
            if is_trainer() and path == "/trainer":
                return self.send(200, trainer_page())
            m = re.fullmatch(r"/trainer/user/(\d+)", path)
            if is_trainer() and m:
                p = user_notes_page(int(m.group(1)))
                if p:
                    return self.send(200, p)
            if path == "/api/launch":
                return self.json({"running": launch.running() if COURSE.get("launchers") else {}})
            m = re.fullmatch(r"/api/answers/([^/]+)", path)
            if m and self.lesson_id(m.group(1)):
                lid = m.group(1)
                if not is_trainer() and not written(lid, work_of()):
                    return self.json({"error": t("write_first")}, 403)
                a = answers_for(lid)
                if a is None:
                    return self.json({"error": t("no_answers_api")}, 404)
                h, _ = md(answers_file(lid), a)
                return self.json({"html": h})
            self.send(404, page(t("not_found"), "<div class='doc'><h1>%s</h1><p><a href='/'>%s</a></p></div>" % (
                t("not_found"), t("back"))))
        except Exception as e:  # show the problem instead of a dead page
            self.send(500, "<pre>%s</pre>" % esc(repr(e)))

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            self.begin()
            # a page on another site must not be able to post to this server
            origin = self.headers.get("Origin")
            if origin and urlparse(origin).netloc != self.headers.get("Host"):
                return self.json({"error": "forbidden"}, 403)
            n = int(self.headers.get("Content-Length") or 0)
            if n > 2_000_000:
                return self.json({"error": "too big"}, 413)
            raw = self.rfile.read(n)
            if path.startswith("/api/"):
                try:
                    data = json.loads(raw or b"{}")
                except ValueError:
                    return self.json({"error": "bad json"}, 400)
                return self.api(path, data)
            form = {k: v[0] for k, v in parse_qs(raw.decode("utf-8", "replace"), keep_blank_values=True).items()}
            return self.form(path, form)
        except Exception as e:
            self.send(500, "<pre>%s</pre>" % esc(repr(e)))

    def form(self, path, f):
        if path == "/setup":
            if STORE.count_users() != 0:
                return self.redirect("/login")
            if f.get("password", "") != f.get("password2", ""):
                return self.send(200, setup_page(t("pw_mismatch")))
            try:
                uid = STORE.add_user(f.get("name", ""), f.get("password", ""), "trainer")
            except ValueError as e:
                return self.send(200, setup_page(account_error(e)))
            return self.redirect("/trainer", [self.session_cookie(STORE.new_session(uid), SESSION_DAYS * 86400)])
        if path == "/login":
            u = STORE.check_password(f.get("name", ""), f.get("password", ""))
            if not u:
                return self.send(200, login_page(t("login_wrong")))
            return self.redirect("/", [self.session_cookie(STORE.new_session(u["id"]), SESSION_DAYS * 86400)])
        if path == "/logout":
            STORE.end_session(self.cookie("cs"))
            return self.redirect("/login", [self.session_cookie("", 0)])
        if not is_trainer():
            return self.redirect("/login" if not me() else "/")
        if path == "/trainer/add":
            try:
                STORE.add_user(f.get("name", ""), f.get("password", ""),
                               "trainer" if f.get("role") == "trainer" else "trainee")
            except ValueError as e:
                return self.send(200, trainer_page(error=account_error(e)))
            return self.send(200, trainer_page(msg=t("account_added") % esc(f.get("name", "").strip())))
        uid = int(f.get("id", "0") or 0)
        u = STORE.user(uid)
        if not u:
            return self.redirect("/trainer")
        if path == "/trainer/password":
            try:
                STORE.set_password(uid, f.get("password", ""))
            except ValueError as e:
                return self.send(200, trainer_page(error=account_error(e)))
            return self.send(200, trainer_page(msg=t("password_set") % esc(u["name"])))
        if path == "/trainer/delete":
            if uid == me()["id"]:
                return self.send(200, trainer_page(error=t("no_self_delete")))
            STORE.delete_user(uid)
            return self.send(200, trainer_page(msg=t("deleted") % esc(u["name"])))
        return self.redirect("/trainer")

    def api(self, path, data):
        if not me():
            return self.json({"error": "login"}, 401)
        m = re.fullmatch(r"/api/notes/([^/]+)", path)
        if m and self.lesson_id(m.group(1)):
            lid = m.group(1)
            text = str(data.get("text", ""))
            expect = None if data.get("force") else float(data.get("mtime", 0))
            new = STORE.save_notes(me()["id"], lid, text, expect)
            if new is None:
                cur = STORE.work(me()["id"], lid)
                return self.json({"error": "changed", "mtime": cur["updated"],
                                  "text": cur["text"] if cur["text"] is not None else template(lid)}, 409)
            CUR.work = None
            return self.json({"mtime": new, "written": written(lid, work_of()), "status": status(lid)})
        m = re.fullmatch(r"/api/(launch|stop)/([\w-]+)", path)
        if m and COURSE.get("launchers") and m.group(2) in launch.LAUNCHES:
            key = m.group(2)
            if m.group(1) == "stop":
                launch.stop(key)
                return self.json({"state": "stopped"})
            state, detail = launch.start(key)
            msg = {"started": t("launch_started"), "running": t("launch_running"),
                   "noterminal": t("launch_noterminal"),
                   "missing": t("launch_display") if detail == "DISPLAY" else t("launch_missing") % detail}[state]
            return self.json({"state": state, "message": msg}, 200 if state in ("started", "running") else 409)
        m = re.fullmatch(r"/api/done/([^/]+)", path)
        if m and self.lesson_id(m.group(1)):
            STORE.set_done(me()["id"], m.group(1), bool(data.get("done")))
            CUR.work = None
            return self.json({"status": status(m.group(1))})
        return self.json({"error": "not found"}, 404)


def main():
    global STORE
    ap = argparse.ArgumentParser(description="The coaching course in the browser.")
    ap.add_argument("--port", type=int, default=int(os.environ.get("COACHING_PORT", 8080)))
    ap.add_argument("--no-browser", action="store_true", help="don't open a browser window")
    ap.add_argument("--add-user", metavar="NAME", help="create an account and exit (asks for the password)")
    ap.add_argument("--role", choices=("trainee", "trainer"), default="trainee", help="with --add-user")
    ap.add_argument("--list-users", action="store_true", help="list the accounts and exit")
    ap.add_argument("--course", metavar="DIR", default=os.environ.get("COACHING_COURSE", str(ROOT)),
                    help="the course folder (with course.json); default: this coaching folder")
    ap.add_argument("--trainer", action="store_true", help=argparse.SUPPRESS)   # old flag: now a role
    a = ap.parse_args()
    set_course(a.course)
    STORE = Store(DB_PATH)
    if a.list_users:
        for u in STORE.users():
            print("%-8s %s" % (u["role"], u["name"]))
        return
    if a.add_user:
        pw = getpass.getpass("Password for %s: " % a.add_user)
        if pw != getpass.getpass("Again: "):
            sys.exit("The two passwords are different.")
        try:
            STORE.add_user(a.add_user, pw, a.role)
        except ValueError as e:
            sys.exit("Not created: %s" % {"name": "bad name", "password": "password too short (4+)",
                                          "exists": "name already taken"}.get(str(e), str(e)))
        print("Created %s (%s)." % (a.add_user, a.role))
        return
    if a.trainer:
        print("Note: --trainer is no longer needed - log in with a trainer account instead.")
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    except OSError as e:
        sys.exit("Port %d is busy (%s). Try: python3 web/serve.py --port %d" % (a.port, e.strerror, a.port + 1))
    url = "http://127.0.0.1:%d/" % a.port
    print("%s on %s - accounts in %s - Ctrl-C to stop" % (course_title(), url, DB_PATH))
    if not a.no_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
