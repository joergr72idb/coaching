#!/usr/bin/env python3
"""Make and look after a course of your own with the coaching framework.

    python3 framework/coursetool.py new DIR [--title "My course"]   an empty course in DIR, ready to run
    python3 framework/coursetool.py lesson DIR ID "Title" [--de]    the files of a new lesson
    python3 framework/coursetool.py check DIR                       what is missing, which links are broken
    python3 framework/coursetool.py update DIR                      the course's web app from this folder again
    python3 framework/coursetool.py logo DIR TEXT                   a plain logo (needs Pillow)

`new` copies framework/template/ and the web app (web/serve.py and friends) into DIR, so the course
stands on its own: `cd DIR && python3 web/serve.py`. Your lessons are plain Markdown files; this
tool only saves typing and checks. Everything it makes can just as well be written by hand -
framework/LESSONS.md says how. Standard library only (except `logo`).
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent             # framework/
COACHING = HERE.parent                             # the coaching folder: its web/ is the app
TEMPLATE = HERE / "template"
APP = ["serve.py", "store.py", "mdlite.py", "launch.py"]
APP_STATIC = ["app.js", "style.css"]               # the logo is the course's own: <course>/static/


def die(msg):
    sys.exit("coursetool: " + msg)


def load(course):
    f = course / "course.json"
    if not f.is_file():
        die("no course.json in %s" % course)
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        die("%s is not valid JSON: %s" % (f, e))


def slug(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower().split(" - ")[0]).strip("-")
    return s[:40].rstrip("-") or "lesson"


def copy_app(course):
    (course / "web" / "static").mkdir(parents=True, exist_ok=True)
    for f in APP:
        shutil.copy2(COACHING / "web" / f, course / "web" / f)
    for f in APP_STATIC:
        shutil.copy2(COACHING / "web" / "static" / f, course / "web" / "static" / f)


# ---------------------------------------------------------------- new / update

def cmd_new(a):
    course = Path(a.dir).resolve()
    if course.exists() and any(course.iterdir()):
        die("%s exists and is not empty - pick a new folder" % course)
    shutil.copytree(TEMPLATE, course, dirs_exist_ok=True, ignore=shutil.ignore_patterns("data", "__pycache__"))
    copy_app(course)
    if a.title:
        cfg = load(course)
        cfg["title"] = a.title
        (course / "course.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        for name, old in (("README.md", "# My course"), ("de/README.md", "# Mein Kurs")):
            f = course / name
            if f.exists():
                f.write_text(f.read_text(encoding="utf-8").replace(old, "# " + a.title, 1), encoding="utf-8")
    print("A new course in %s\n" % course)
    print("  cd %s" % course)
    print("  python3 web/serve.py                       # http://127.0.0.1:8080 (--port N for another)")
    print("  python3 %s lesson . L2 \"My second lesson\"" % Path(__file__).resolve())
    print("\nNext: edit course.json (title, groups), README.md and INTRO.md, then replace lesson L1.")
    print("How to write lessons: %s" % (HERE / "LESSONS.md"))


def cmd_update(a):
    course = Path(a.dir).resolve()
    load(course)
    if course == COACHING:
        die("this is the coaching folder itself")
    copy_app(course)
    print("Web app in %s/web updated from %s/web (lessons, notes and data untouched)." % (course, COACHING))


# ---------------------------------------------------------------- lesson

LESSON = """# {id}: {title}

In one sentence: what the trainee can do after this lesson.

## 1. The idea

## 2. Try it

Before you run it: write down in your notes what you expect.

## Exercises

1. a)
   b)
2.

## Questions

-

## If you get stuck
"""

NOTES = """# Notes - {id}: {short}

Write your prediction before you try anything.

## 2. Try it
My prediction:
What happened:

## Exercise 1
a)
b)

## Exercise 2

## Where it stopped making sense
"""

TRAINER = """# Trainer sheet {id}: {short}

**Goal:** ... **Time:** 90 min. **Lesson:** [{id}](../{folder}/{file})

## Bring

## Refresh

## Flow

| min | |
|---|---|
| 0-10 | **Opening:** |
| 10-75 | |
| 75-90 | One sentence each: what was new? |

## Typical mistakes

-

## The aha moment
"""


def translations(cfg):
    """The translation folders: every language of course.json but the first (the source)."""
    return (cfg.get("languages") or ["en", "de"])[1:]


def group_for(cfg, lid, key=None):
    for g in cfg.get("groups", []):
        if (key is None or g["key"] == key) and re.fullmatch(g["id"], lid):
            return g
    return None


def cmd_lesson(a):
    course = Path(a.dir).resolve()
    cfg = load(course)
    g = group_for(cfg, a.id, a.group)
    if not g:
        pats = ", ".join("%s (%s)" % (g["key"], g["id"]) for g in cfg.get("groups", []))
        die("%s fits no group's id pattern in course.json: %s" % (a.id, pats or "no groups yet"))
    folder = g.get("folder", g["key"])
    name = "%s-%s.md" % (a.id, slug(a.title))
    existing = list((course / folder).glob("%s-*.md" % a.id))
    if existing:
        die("lesson %s exists already: %s" % (a.id, existing[0]))
    short = a.title.split(" - ")[0]
    made = []

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            print("  kept     %s (exists)" % path.relative_to(course))
            return
        path.write_text(text, encoding="utf-8")
        made.append(path)
        print("  made     %s" % path.relative_to(course))

    write(course / folder / name, LESSON.format(id=a.id, title=a.title))
    write(course / "notes" / ("%s.md" % a.id), NOTES.format(id=a.id, short=short))
    write(course / "trainer" / ("%s.md" % a.id), TRAINER.format(id=a.id, short=short, folder=folder, file=name))
    ans = course / folder / "answers.md"
    if not ans.exists():
        ans.write_text("# Solutions\n\nTry first, then compare.\n", encoding="utf-8")
    if not re.search(r"^## %s\b" % re.escape(a.id), ans.read_text(encoding="utf-8"), re.M):
        with ans.open("a", encoding="utf-8") as f:
            f.write("\n## %s - %s\n\n1.\n" % (a.id, short))
        print("  added    ## %s in %s" % (a.id, ans.relative_to(course)))
    if a.de and "de" in translations(cfg):
        write(course / "de" / "notes" / ("%s.md" % a.id), NOTES.format(id=a.id, short=short).replace(
            "# Notes - ", "# Notizen - ").replace("Write your prediction before you try anything.",
                                                   "Schreiben Sie Ihre Vorhersage auf, bevor Sie etwas ausprobieren."))
    if a.de and "de" not in translations(cfg):
        print("  (no de/ file: German is not a translation in this course - see \"languages\")")
    elif a.de:
        write(course / "de" / folder / name, LESSON.format(id=a.id, title=a.title).replace(
            "In one sentence: what the trainee can do after this lesson.", "(Deutsche Übersetzung)"))
    print("\nNow: write the lesson, then add a line for it to README.md and trainer/README.md.")


# ---------------------------------------------------------------- check

def cmd_check(a):
    course = Path(a.dir).resolve()
    cfg = load(course)
    errors, warnings = [], []
    langs = translations(cfg)
    seen = {}
    lessons = []
    for g in cfg.get("groups", []):
        for k in ("key", "id"):
            if not g.get(k):
                errors.append("course.json: a group without \"%s\"" % k)
        folder = course / g.get("folder", g.get("key", ""))
        if not folder.is_dir():
            errors.append("group %s: folder %s/ is missing" % (g.get("key"), folder.name))
            continue
        for f in sorted(folder.glob("*.md")):
            if f.name in ("answers.md", "README.md") or f.name.startswith("answers-"):
                continue
            m = re.match(r"(%s)-" % g["id"], f.name)
            if not m:
                warnings.append("%s: not a lesson - the name must start with an id (%s) and '-'" % (
                    f.relative_to(course), g["id"]))
                continue
            lid = m.group(1)
            if lid in seen:
                errors.append("id %s twice: %s and %s" % (lid, seen[lid].relative_to(course), f.relative_to(course)))
            seen[lid] = f
            lessons.append((lid, f))
    for d in cfg.get("docs", []):
        if not (course / d.get("file", "")).is_file():
            errors.append("course.json: doc %s -> %s is missing" % (d.get("name"), d.get("file")))
    for lid, f in lessons:
        miss = []
        if not f.read_text(encoding="utf-8").startswith("# "):
            errors.append("%s: the first line must be the title, '# %s: ...'" % (f.relative_to(course), lid))
        if not (course / "notes" / ("%s.md" % lid)).is_file():
            miss.append("notes")
        if not any(re.search(r"^## %s\b" % re.escape(lid), a.read_text(encoding="utf-8"), re.M)
                   for a in [f.parent / "answers.md"] + sorted(f.parent.glob("answers-*.md")) if a.is_file()):
            miss.append("answers")
        if not (course / "trainer" / ("%s.md" % lid)).is_file():
            miss.append("trainer sheet")
        for lg in langs:
            if not (course / lg / f.relative_to(course)).is_file():
                miss.append("%s translation" % lg)
        print("  %-6s %-45s %s" % (lid, f.relative_to(course), "missing: " + ", ".join(miss) if miss else "complete"))
    # relative links in every Markdown file (translations link as their English original does)
    unused = [lg for lg in ("en", "de") if (course / lg).is_dir() and lg not in langs]
    for lg in unused:
        warnings.append("%s/ is not used: %r is not a translation in course.json's \"languages\" %s - "
                        "delete the folder or add the language" % (lg, lg, cfg.get("languages") or ["en", "de"]))
    nested = [c.parent for c in course.rglob("course.json") if c.parent != course]   # other courses inside
    for md in sorted(course.rglob("*.md")):
        rel = md.relative_to(course)
        if rel.parts[0] in ("data", "web", "node_modules", *unused) or any(n in md.parents for n in nested):
            continue
        orig = course / Path(*rel.parts[1:]) if rel.parts[0] in langs else md
        text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
        text = re.sub(r"(`+).+?\1", "", text)           # examples in `code` are not links
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            path = target.split("#")[0]
            if path and not (orig.parent / path).exists():
                errors.append("%s: link to %s goes nowhere" % (rel, target))
    if not lessons:
        warnings.append("no lessons yet")
    for w in warnings:
        print("warning: " + w)
    for e in errors:
        print("ERROR:   " + e)
    print("%d lessons, %d errors, %d warnings" % (len(lessons), len(errors), len(warnings)))
    sys.exit(1 if errors else 0)


# ---------------------------------------------------------------- logo

def cmd_logo(a):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        die("needs Pillow: sudo apt install python3-pil (or pip install pillow)")
    course = Path(a.dir).resolve()
    load(course)
    text = a.text.upper()[:3]
    bg, panel, ink, on, off = (53, 40, 121), (0, 0, 0), (255, 255, 255), (108, 94, 181), (68, 68, 68)
    n = 64
    img = Image.new("RGB", (n, n), bg)
    d = ImageDraw.Draw(img)
    bits = "".join(format(ord(c), "08b") for c in a.text.upper()) or "0"
    k = 0                                          # a frame of bits: the text in ASCII, clockwise
    edge = [(x, 1) for x in range(1, n - 2, 2)] + [(n - 2, y) for y in range(1, n - 2, 2)] + \
           [(x, n - 2) for x in range(n - 2, 1, -2)] + [(1, y) for y in range(n - 2, 1, -2)]
    for x, y in edge:
        d.point((x, y), fill=on if bits[k % len(bits)] == "1" else off)
        k += 1
    d.rectangle([5, 5, n - 6, n - 6], fill=panel)
    size = {1: 34, 2: 26, 3: 18}[len(text)] if text else 20
    font = ImageFont.load_default(size=size)
    box = d.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).text(((n - w) // 2 - box[0], (n - h) // 2 - box[1]), text, font=font, fill=255)
    img.paste(Image.new("RGB", (n, n), ink), (0, 0), mask.point(lambda v: 255 if v > 110 else 0))
    out = course / "static"
    out.mkdir(exist_ok=True)
    img.resize((256, 256), Image.NEAREST).save(out / "logo-256.png")
    img.save(out / "logo-icon.png")
    img.save(out / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("Logo for %r in %s/ (logo-256.png, logo-icon.png, favicon.ico)" % (text, out))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new", help="an empty course in a new folder")
    p.add_argument("dir")
    p.add_argument("--title")
    p.set_defaults(fn=cmd_new)
    p = sub.add_parser("lesson", help="the files of a new lesson")
    p.add_argument("dir")
    p.add_argument("id", help="the lesson's id, e.g. L2 - must fit a group's id pattern")
    p.add_argument("title", help='e.g. "Fractions - adding them by hand"')
    p.add_argument("--group", help="the group's key, if the id fits more than one")
    p.add_argument("--de", action="store_true", help="also a German file under de/ to translate")
    p.set_defaults(fn=cmd_lesson)
    p = sub.add_parser("check", help="what is missing, which links are broken")
    p.add_argument("dir")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("update", help="copy the web app into the course again")
    p.add_argument("dir")
    p.set_defaults(fn=cmd_update)
    p = sub.add_parser("logo", help="a plain logo: up to 3 letters in a frame of bits")
    p.add_argument("dir")
    p.add_argument("text")
    p.set_defaults(fn=cmd_logo)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
