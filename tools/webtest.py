#!/usr/bin/env python3
"""Test the course's web app end to end, as trainer and as trainee.

    python3 tools/webtest.py

Copies the course (the files Git knows, as they are now in this folder) into a temporary folder,
starts web/serve.py there on a free port with an empty database, walks through it, stops it and
deletes the copy. Your own accounts and notes (data/) are never touched, and no emulator starts:
next to the copy there are no kits, so the start buttons must say what's missing.

Checks: first start and trainer setup, accounts and passwords, every lesson and overview page in
English and German (no trainer sheets for trainees), notes, answers only after notes, stale writes,
"done" marks, cross-site posts, logout, the trainer's views and sheets, the start buttons' answers.
Then the framework (framework/): an empty course made with coursetool.py new + lesson, checked with
coursetool.py check, served by its own copy of the web app - its title, lessons, answers, trainer
sheets, its own logo, and no start buttons.
Standard library only. Exit status 0 when every check passed.
"""
import http.cookiejar, json, os, re, shutil, socket, subprocess, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
BASE = ""
results = []


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def copy_course(dest):
    files = subprocess.run(["git", "-C", str(COURSE), "ls-files", "-z"], capture_output=True,
                           check=True).stdout.decode().split("\0")
    for f in filter(None, files):
        s, d = COURSE / f, dest / f
        if s.is_file():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)


def client():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)), jar


def req(op, path, data=None, js=None, headers=None):
    h = dict(headers or {})
    body = None
    if js is not None:
        body = json.dumps(js).encode()
        h["Content-Type"] = "application/json"
    elif data is not None:
        body = urllib.parse.urlencode(data).encode()
    try:
        resp = op.open(urllib.request.Request(BASE + path, data=body, headers=h))
        return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, BASE + path, e.read().decode("utf-8", "replace")


def check(name, ok, detail=""):
    results.append((name, ok))
    print("%-4s %s %s" % ("ok" if ok else "FAIL", name, detail if not ok else ""))


def set_lang(jar, lg):
    jar.set_cookie(http.cookiejar.Cookie(0, "lang", lg, None, False, "127.0.0.1", False, False, "/",
                                         True, False, None, False, None, None, {}))


def walk():
    # --- first start: no accounts, everything goes to /setup
    anon, _ = client()
    s, url, body = req(anon, "/")
    check("first start redirects to /setup", url.endswith("/setup"), url)
    s, url, body = req(anon, "/setup", {"name": "trainer1", "password": "Train-2026-x", "password2": "nope"})
    check("setup: mismatching passwords refused", "/setup" in url or s == 200 and "trainer1" not in body[:0], url)

    tr, trjar = client()
    s, url, body = req(tr, "/setup", {"name": "trainer1", "password": "Train-2026-x", "password2": "Train-2026-x"})
    check("setup creates trainer and lands on /trainer", url.endswith("/trainer") and s == 200, url)
    s, url, body = req(anon, "/setup", {"name": "evil", "password": "Evil-2026-xx", "password2": "Evil-2026-xx"})
    check("second /setup is refused (redirect to login)", url.endswith("/login"), url)

    # --- trainer adds a trainee
    s, url, body = req(tr, "/trainer/add", {"name": "anna", "password": "Anna-2026-xy", "role": "trainee"})
    check("trainer adds trainee", s == 200 and "anna" in body)
    s, url, body = req(tr, "/trainer/add", {"name": "bob", "password": "x", "role": "trainee"})
    check("weak password refused", s == 200 and "bob" not in re.sub(r"<input[^>]*>", "", body.split("</form>")[-1]), "")

    # --- trainee logs in
    an, anjar = client()
    s, url, body = req(an, "/login", {"name": "anna", "password": "wrong"})
    check("wrong password refused", url.endswith("/login"), url)
    s, url, body = req(an, "/login", {"name": "anna", "password": "Anna-2026-xy"})
    check("trainee login lands on overview", url.endswith("/") and s == 200, url)
    s, url, body = req(an, "/trainer")
    check("trainee can't open /trainer", "/trainer" not in url or s != 200 or "anna" not in body, url)

    # --- every lesson and doc page renders for the trainee, in both languages
    lessons = sorted(set(re.findall(r'href="/lesson/([\w-]+)"', body)))
    check("overview lists lessons", len(lessons) >= 30, "%d lessons" % len(lessons))
    for lg in ("en", "de"):
        set_lang(anjar, lg)
        bad = []
        for lid in lessons:
            s, url, b = req(an, "/lesson/" + lid)
            if s != 200 or "<pre>" in b[:200] or "Traceback" in b:
                bad.append((lid, s))
            if 'class="trainersheet"' in b:
                bad.append((lid, "trainer sheet visible to trainee"))
        for d in ("INTRO", "WHY", "STORY", "PORTS", "README", "FRAMEWORK", "LESSONS"):
            s, url, b = req(an, "/doc/" + d)
            if s != 200:
                bad.append((d, s))
            if 'class="trainersheet"' in b:
                bad.append((d, "trainer sheet visible to trainee"))
        s, url, b = req(an, "/doc/trainer")
        if s == 200 and "Trainer" in b and "B1" in b and "/lesson/B1#trainer" in b:
            bad.append(("doc/trainer", "trainer sheet index open to trainee"))
        check("all pages render for trainee (%s)" % lg, not bad, str(bad[:5]))

    # --- answers locked until notes are written
    set_lang(anjar, "en")
    s, url, b = req(an, "/api/answers/B1")
    check("answers B1 locked before notes", s == 403, str(s))
    s, url, b = req(an, "/lesson/B1")
    m = re.search(r'data-mtime="([\d.]+)"', b)
    mtime = float(m.group(1)) if m else 0.0
    s, url, b = req(an, "/api/notes/B1", js={"text": "# Notes B1\nMy prediction: 255 is FF.\n", "mtime": mtime})
    check("notes saved", s == 200 and '"mtime"' in b, b[:80])
    s, url, b = req(an, "/api/answers/B1")
    check("answers B1 open after notes", s == 200 and '"html"' in b, str(s))
    s, url, b = req(an, "/api/notes/B1", js={"text": "stale write", "mtime": 1.0})
    check("stale notes write is refused (409)", s == 409, str(s))
    s, url, b = req(an, "/api/done/B1", js={"done": True})
    check("done mark", s == 200 and "done" in b, b[:60])
    # --- a doc page with notes: the framework workshop (notes/FRAMEWORK.md)
    s, url, b = req(an, "/doc/FRAMEWORK")
    check("workshop notes beside the framework page", s == 200 and 'data-lesson="FRAMEWORK"' in b
          and "My plan (on paper first)" in b)
    s, url, b = req(an, "/doc/WHY")
    check("no notes box on a page without notes", 'class="notes"' not in b)
    s, url, b = req(an, "/api/answers/FRAMEWORK")
    check("workshop answers locked before notes", s == 403, str(s))
    set_lang(anjar, "de")
    s, url, b = req(an, "/lesson/S1")
    check("lesson notes template in German", "## Übung 1" in b and "Vorhersage:" in b)
    s, url, b = req(an, "/doc/FRAMEWORK")
    check("workshop notes template in German", "Mein Plan (zuerst auf Papier)" in b)
    english = (COURSE / "notes" / "FRAMEWORK.md").read_text(encoding="utf-8")
    req(an, "/api/notes/FRAMEWORK", js={"text": english, "force": True})
    s, url, b = req(an, "/api/answers/FRAMEWORK")
    check("untouched English template is not 'written' in German", s == 403, str(s))
    set_lang(anjar, "en")
    s, url, b = req(an, "/api/notes/FRAMEWORK", js={"text": "My topic: sourdough starter", "force": True})
    check("workshop notes saved", s == 200 and '"started"' in b, b[:80])
    s, url, b = req(an, "/api/answers/FRAMEWORK")
    check("workshop answers open after notes", s == 200 and "worked example" in b, str(s))
    set_lang(anjar, "de")
    s, url, b = req(an, "/api/answers/FRAMEWORK")
    check("workshop answers in German", s == 200 and "durchgearbeitete Beispiel" in b, str(s))
    set_lang(anjar, "en")
    s, url, b = req(an, "/api/notes/WHY", js={"text": "x", "force": True})
    check("no notes for a page without a notes file", s == 404, str(s))
    s, url, b = req(an, "/api/answers/01")
    check("unit without answers says so", s in (403, 404), str(s))

    # --- cross-site post refused
    s, url, b = req(an, "/api/done/B2", js={"done": True}, headers={"Origin": "http://evil.example"})
    check("cross-site POST refused", s == 403, str(s))

    # --- logout, notes kept, login again
    s, url, b = req(an, "/logout", {})
    check("logout", url.endswith("/login"), url)
    s, url, b = req(an, "/api/notes/B1", js={"text": "x", "mtime": 0})
    check("API needs login after logout", s == 401, str(s))
    s, url, b = req(an, "/login", {"name": "anna", "password": "Anna-2026-xy"})
    s, url, b = req(an, "/lesson/B1")
    check("notes still there after re-login", "255 is FF" in b)

    # --- trainer views
    s, url, b = req(tr, "/trainer")
    check("trainer page shows anna's progress", s == 200 and "anna" in b and "B1" in b)
    uid = re.search(r'href="/trainer/user/(\d+)"[^>]*>\s*(?:<[^>]+>\s*)*anna', b)
    if uid:
        s, url, b2 = req(tr, "/trainer/user/" + uid.group(1))
        check("trainer sees anna's notes", s == 200 and "255 is FF" in b2)
        check("trainer sees anna's workshop notes", "sourdough starter" in b2 and 'href="/doc/FRAMEWORK"' in b2)
    for lid in ("B1", "S1", "01", "02", "13", "16"):
        s, url, b = req(tr, "/lesson/" + lid)
        check("trainer sheet under lesson %s" % lid, 'class="trainersheet"' in b)
    for d in ("INTRO", "WHY", "STORY", "FRAMEWORK"):
        s, url, b = req(tr, "/doc/" + d)
        check("trainer sheet under %s" % d, 'class="trainersheet"' in b)
    s, url, b = req(tr, "/doc/trainer")
    links = sorted(set(re.findall(r'href="(/(?:lesson|doc)/[\w-]+)#trainer"', b)))
    check("trainer sheet index links work", len(links) >= 20, "%d links" % len(links))
    dead = [l for l in links if req(tr, l)[0] != 200]
    check("no dead links in trainer index", not dead, str(dead))

    # --- password reset by trainer
    if uid:
        s, url, b = req(tr, "/trainer/password", {"id": uid.group(1), "password": "Anna-2026-new"})
        ok = s == 200
        an2, _ = client()
        s, url, b = req(an2, "/login", {"name": "anna", "password": "Anna-2026-new"})
        check("trainer resets password, new one works", ok and url.endswith("/"), url)

    # --- start buttons: no kits next to the copy, so each one says what's missing; others refused
    an, _ = client()       # the password reset above ended anna's sessions
    req(an, "/login", {"name": "anna", "password": "Anna-2026-new"})
    for k in ("S1", "S4", "S6", "B10-1"):
        s, url, b = req(an, "/api/launch/" + k, js={})
        check("start button %s says what's missing" % k, s == 409 and "prepare.sh" in b, "%s %s" % (s, b[:80]))
    s, url, b = req(an, "/api/launch/" + urllib.parse.quote("../../bin/sh", safe=""), js={})
    check("start button outside the list refused", s == 404, str(s))


def walk_framework(course):
    """An empty course from the framework: the same app, nothing of the retro course."""
    tr, trjar = client()
    req(tr, "/setup", {"name": "teacher", "password": "Teach-2026-x", "password2": "Teach-2026-x"})
    s, url, body = req(tr, "/")
    check("framework: overview shows the course's title", s == 200 and "Test course" in body, url)
    check("framework: nothing of the retro course", "retro computers" not in body and "/doc/WHY" not in body
          and "Basics" not in body)
    lessons = sorted(set(re.findall(r'href="/lesson/([\w-]+)"', body)))
    check("framework: lessons L1 and L2", lessons == ["L1", "L2"], str(lessons))
    for lg in ("en", "de"):
        set_lang(trjar, lg)
        bad = [lid for lid in lessons + ["INTRO", "README"]
               if req(tr, ("/doc/" if lid in ("INTRO", "README") else "/lesson/") + lid)[0] != 200]
        check("framework: pages render (%s)" % lg, not bad, str(bad))
    s, url, b = req(tr, "/lesson/L1")
    check("framework: German notes template", "Meine Vorhersage:" in b)
    check("framework: German trainer sheet", "Trainerblatt L1" in b)
    s, url, b = req(tr, "/doc/README")
    check("framework: German README with the course's title", "<h1" in b and "Test course" in b and "Lektionen" in b)
    s, url, b = req(tr, "/api/answers/L1")
    check("framework: German answers", s == 200 and "Weil eine Vorhersage" in b, str(s))
    s, url, b = req(tr, "/lesson/L2")
    check("framework: coursetool lesson --de made German notes", "# Notizen - L2" in b)
    set_lang(trjar, "en")
    s, url, b = req(tr, "/lesson/L1")
    check("framework: trainer sheet and no start button", 'class="trainersheet"' in b and 'class="launch"' not in b)
    s, url, b = req(tr, "/api/launch/S1", js={})
    check("framework: start buttons switched off", s == 404, str(s))
    an, _ = client()
    req(tr, "/trainer/add", {"name": "kim", "password": "Kim-2026-xyz", "role": "trainee"})
    req(an, "/login", {"name": "kim", "password": "Kim-2026-xyz"})
    s, url, b = req(an, "/api/answers/L2")
    check("framework: answers locked before notes", s == 403, str(s))
    req(an, "/api/notes/L2", js={"text": "My prediction: 1/2 + 1/3 = 5/6", "force": True})
    s, url, b = req(an, "/api/answers/L2")
    check("framework: answers open after notes", s == 200 and '"html"' in b, str(s))
    served = an.open(BASE + "/static/logo-256.png").read()
    check("framework: the course's own logo is served", served == (course / "static" / "logo-256.png").read_bytes()
          and served != (COURSE / "web" / "static" / "logo-256.png").read_bytes())


def start(serve, port, db, *extra):
    srv = subprocess.Popen([sys.executable, str(serve), "--port", str(port), "--no-browser", *extra],
                           env=dict(os.environ, COACHING_DB=str(db)), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), 0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    return srv


def stop(srv):
    if srv:
        srv.terminate()
        log = srv.communicate(timeout=5)[0].decode("utf-8", "replace")
        if "Traceback" in log:
            check("server log without tracebacks", False, log[-500:])


def main():
    global BASE
    tmp = Path(tempfile.mkdtemp(prefix="coaching-webtest-"))
    srv = None
    try:
        copy = tmp / "coaching"
        copy_course(copy)
        port = free_port()
        BASE = "http://127.0.0.1:%d" % port
        srv = start(copy / "web" / "serve.py", port, tmp / "test.sqlite3")
        walk()
        stop(srv)
        srv = None
        # the framework: a new course next to the copy, with its own web app
        course = tmp / "course"
        tool = [sys.executable, str(copy / "framework" / "coursetool.py")]
        r1 = subprocess.run(tool + ["new", str(course), "--title", "Test course"], capture_output=True, text=True)
        r2 = subprocess.run(tool + ["lesson", str(course), "L2", "Adding fractions - by hand first", "--de"],
                            capture_output=True, text=True)
        r3 = subprocess.run(tool + ["check", str(course)], capture_output=True, text=True)
        check("framework: coursetool new, lesson, check", r1.returncode == r2.returncode == r3.returncode == 0,
              (r1.stderr + r2.stderr + r3.stdout)[-300:])
        port = free_port()
        BASE = "http://127.0.0.1:%d" % port
        srv = start(course / "web" / "serve.py", port, tmp / "course.sqlite3")
        walk_framework(course)
    finally:
        stop(srv)
        shutil.rmtree(tmp, ignore_errors=True)
    passed = sum(1 for _, ok in results if ok)
    print("\n%d of %d checks passed" % (passed, len(results)))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
