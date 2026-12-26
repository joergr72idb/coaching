#!/usr/bin/env python3
"""Print the project cards for the story session (trainer/STORY.md) as a PDF.

    python3 tools/story_cards.py            # -> trainer/story-cards.pdf and de/trainer/story-cards.pdf

A4, 8 cards per page (17 cards: pages 1-3) (90 x 66 mm, dashed cut lines), then an answer page for the trainer with the
dates. The cards carry no date and no colour by layer: the same cards are placed in the four
layers in the WHY session, so they must not give anything away. They are printed in a fixed
shuffled order, not by date. Needs pycairo (python3-cairo) and the DejaVu fonts.
"""
import os
import cairo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = 72 / 25.4
W, H = 210 * MM, 297 * MM
CW, CH = 90 * MM, 66 * MM
MX, MY = (W - 2 * CW) / 2, (H - 4 * CH) / 2

# date, repository to check (None: ask the trainer), English, German
CARDS = [
    ("2026-09-11", "retro-tron-battle",
     ("Retro Tron Battle", "A light-cycle duel for Atari, C64 and CPC, built for a computer show."),
     ("Retro Tron Battle", "Ein Lichtrenner-Duell für Atari, C64 und CPC, gebaut für eine Computer-Messe.")),
    ("2026-09-20", "retro-game-battle",
     ("Retro Game Battle", "Several games for the same machines; new games plug in without changing the clients."),
     ("Retro Game Battle", "Mehrere Spiele für dieselben Rechner; neue Spiele lassen sich einstecken, ohne die Clients zu ändern.")),
    ("2026-09-27", "atari-xl-mqtt",
     ("Atari XL MQTT", "An Atari BASIC program that talks to a smart home, byte by byte."),
     ("Atari XL MQTT", "Ein Atari-BASIC-Programm, das mit einem Smart Home redet, Byte für Byte.")),
    ("2026-09-27", None,
     ("ACC Pokey", "A club's disk magazine from 1987, read byte by byte."),
     ("ACC Pokey", "Das Diskettenmagazin eines Clubs von 1987, Byte für Byte gelesen.")),
    ("2026-10-10", None,
     ("Classic Computing 2026", "The computer show in Celle: visitors play about 100 battles."),
     ("Classic Computing 2026", "Die Computer-Messe in Celle: Besucher spielen etwa 100 Duelle.")),
    ("2026-10-15", "neon-grid",
     ("NEON GRID", "The light-cycle duel in a web browser, also on phones."),
     ("NEON GRID", "Das Lichtrenner-Duell im Webbrowser, auch auf Handys.")),
    ("2026-11-01", "atari-fujinet-berlin-blues-bbs",
     ("Blues BBS", "A mailbox from 1987, revived on an Atari with FujiNet."),
     ("Blues BBS", "Eine Mailbox von 1987, wiederbelebt auf einem Atari mit FujiNet.")),
    ("2026-11-14", "development-kit-atari-xl-and-fujinet",
     ("Four development kits", "Atari XL, C64, CPC, Apple II: compiler, emulator and make shot, one folder each."),
     ("Vier Entwicklungskits", "Atari XL, C64, CPC, Apple II: Compiler, Emulator und make shot, je ein Ordner.")),
    ("2026-11-15", "cpc-telnet",
     ("CPC TELNET", "A telnet program for the CPC with the M4 board. It can call the BBS."),
     ("CPC TELNET", "Ein Telnet-Programm für den CPC mit dem M4-Board. Es kann die BBS anrufen.")),
    ("2026-11-16", ".",
     ("This course", "Lessons to understand all the projects, with notes and trainer sheets."),
     ("Dieser Kurs", "Lektionen, um alle Projekte zu verstehen, mit Notizen und Trainerblättern.")),
    ("2026-11-28", "quest-of-the-four",
     ("Quest of the Four", "A game for four players on different computers, in C with one shared core."),
     ("Quest of the Four", "Ein Spiel für vier Spieler an verschiedenen Computern, in C mit einem gemeinsamen Kern.")),
    ("2026-11-29", None,
     ("FujiNet for the CPC", "A new FujiNet interface for the CPC's expansion port: emulator first, then a breadboard."),
     ("FujiNet für den CPC", "Eine neue FujiNet-Schnittstelle für den Erweiterungsport des CPC: erst im Emulator, dann auf dem Steckbrett.")),
    ("2026-12-05", "development-kit-ql-and-fujinet",
     ("Kits for QL, ST, PC and ZX Spectrum", "Four more machines in four days."),
     ("Kits für QL, ST, PC und ZX Spectrum", "Vier weitere Rechner in vier Tagen.")),
    ("2026-12-09", "development-kit-atari-xl-and-fujinet:MCP",
     ("MCP", "Every kit gets a server through which an AI agent drives the running emulator."),
     ("MCP", "Jedes Kit bekommt einen Server, über den ein KI-Agent den laufenden Emulator bedient.")),
    ("2026-12-09", None,
     ("The logic analyser", "A Pico 2 that measures the real hardware: what the AI can't see."),
     ("Der Logikanalysator", "Ein Pico 2, der die echte Hardware misst: das, was die KI nicht sieht.")),
    ("2026-12-09", None,
     ("Retro demos", "Small demos made with the kits and MCP, like a C64 demo with SID music."),
     ("Retro-Demos", "Kleine Demos, gemacht mit den Kits und MCP, etwa eine C64-Demo mit SID-Musik.")),
    ("2026-12-12", None,
     ("The coaching framework", "The course's web app for any topic: an empty course, a guide to writing lessons, a workshop."),
     ("Das Coaching-Framework", "Die Web-App des Kurses für jedes Thema: ein leerer Kurs, eine Anleitung für Lektionen, ein Workshop.")),
]
ORDER = [10, 3, 14, 0, 7, 12, 5, 15, 1, 9, 16, 13, 4, 11, 6, 2, 8]   # fixed shuffle, not by date

TEXT = {
    "en": {"check": "Check", "ask": "ask the trainer", "here": "this folder",
           "log": "the log of ../%s, look for \"%s\"", "log_here": "the log of this folder, look for \"%s\"",
           "answers": "Project cards: the answers (for the trainer)",
           "how": "Check each with:  git -C ../<repository> log --reverse --format='%ad %s' --date=short | head -3",
           "cols": ("Date", "Card", "Check"),
           "foot": "Cut along the dashed lines. No dates on the cards: the order is the exercise (trainer/STORY.md)."},
    "de": {"check": "Prüfen", "ask": "den Trainer fragen", "here": "dieser Ordner",
           "log": "das Log von ../%s, nach \"%s\" suchen", "log_here": "das Log dieses Ordners, nach \"%s\" suchen",
           "answers": "Projektkarten: die Lösungen (für den Trainer)",
           "how": "Prüfen mit:  git -C ../<Repository> log --reverse --format='%ad %s' --date=short | head -3",
           "cols": ("Datum", "Karte", "Prüfen"),
           "foot": "An den gestrichelten Linien schneiden. Keine Daten auf den Karten: Die Reihenfolge ist die Übung (trainer/STORY.md)."},
}


def check_text(repo, t):
    if repo is None:
        return t["ask"]
    if repo == ".":
        return t["here"]
    if ":" in repo:
        r, word = repo.split(":")
        return t["log_here"] % word if r == "." else t["log"] % (r, word)
    return "../" + repo


def wrap(cr, text, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if cr.text_extents(trial).x_advance > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def font(cr, size, bold=False):
    cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def card(cr, x, y, title, line, check, t):
    pad = 7 * MM
    inner = CW - 2 * pad
    cr.set_source_rgb(0.15, 0.15, 0.15)
    size = 17
    font(cr, size, True)
    while len(wrap(cr, title, inner)) > 2 and size > 11:
        size -= 1
        font(cr, size, True)
    ty = y + pad + size
    for ln in wrap(cr, title, inner):
        cr.move_to(x + pad, ty)
        cr.show_text(ln)
        ty += size * 1.2
    font(cr, 10.5)
    ty += 4
    for ln in wrap(cr, line, inner):
        cr.move_to(x + pad, ty)
        cr.show_text(ln)
        ty += 10.5 * 1.35
    cr.set_source_rgb(0.4, 0.4, 0.4)
    font(cr, 7.5)
    fy = y + CH - pad + 2
    for ln in reversed(wrap(cr, "%s: %s" % (t["check"], check), inner)):
        cr.move_to(x + pad, fy)
        cr.show_text(ln)
        fy -= 7.5 * 1.3


def cut_lines(cr):
    cr.set_source_rgb(0.6, 0.6, 0.6)
    cr.set_line_width(0.5)
    cr.set_dash([3, 3])
    ext = 6 * MM
    for i in range(3):
        cr.move_to(MX + i * CW, MY - ext)
        cr.line_to(MX + i * CW, H - MY + ext)
    for j in range(5):
        cr.move_to(MX - ext, MY + j * CH)
        cr.line_to(W - MX + ext, MY + j * CH)
    cr.stroke()
    cr.set_dash([])


def make(lang, out):
    t = TEXT[lang]
    li = 2 if lang == "en" else 3
    surf = cairo.PDFSurface(out, W, H)
    surf.set_metadata(cairo.PDF_METADATA_TITLE, t["answers"].split(":")[0])
    cr = cairo.Context(surf)
    for page in range((len(ORDER) + 7) // 8):
        cut_lines(cr)
        for k, idx in enumerate(ORDER[page * 8:page * 8 + 8]):
            date, repo = CARDS[idx][:2]
            title, line = CARDS[idx][li]
            card(cr, MX + (k % 2) * CW, MY + (k // 2) * CH, title, line, check_text(repo, t), t)
        cr.set_source_rgb(0.5, 0.5, 0.5)
        font(cr, 7)
        cr.move_to(MX, H - MY + 11 * MM)
        cr.show_text(t["foot"])
        cr.show_page()
    # answer page
    cr.set_source_rgb(0.1, 0.1, 0.1)
    font(cr, 15, True)
    cr.move_to(20 * MM, 25 * MM)
    cr.show_text(t["answers"])
    font(cr, 8)
    cr.move_to(20 * MM, 33 * MM)
    cr.show_text(t["how"])
    y = 45 * MM
    cols = (20 * MM, 45 * MM, 110 * MM)
    font(cr, 9, True)
    for cx, name in zip(cols, t["cols"]):
        cr.move_to(cx, y)
        cr.show_text(name)
    y += 7 * MM
    font(cr, 9)
    for date, repo, *texts in CARDS:
        title = texts[li - 2][0]
        cr.move_to(cols[0], y)
        cr.show_text(date)
        cr.move_to(cols[1], y)
        cr.show_text(title)
        lines = wrap(cr, check_text(repo, t), W - cols[2] - 15 * MM)
        for k, ln in enumerate(lines):
            cr.move_to(cols[2], y + k * 11)
            cr.show_text(ln)
        y += 9 * MM + (len(lines) - 1) * 11
    cr.show_page()
    surf.finish()


if __name__ == "__main__":
    for lang, out in (("en", "trainer/story-cards.pdf"), ("de", "de/trainer/story-cards.pdf")):
        make(lang, os.path.join(ROOT, out))
        print(out)
