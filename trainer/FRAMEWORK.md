# Trainer sheet: The coaching framework - a course of your own

**Goal:** the participants make a course of their own on a topic they know, write one real
lesson with notes, answers and a trainer sheet, check it, and see it as a trainee would. They can
say why the lesson has its shape (prediction first, numbered exercises, answers locked).
**Time:** 90 min. **Page:** [framework/README.md](../framework/README.md), with
[framework/LESSONS.md](../framework/LESSONS.md)

**Who:** colleagues who want to teach something else with the same method - other trainers,
teachers, someone from the club. Also works as a **teach-back project for trainees** at the end
of the course (see "Variant" below): writing a lesson shows whether you have understood a topic
better than any test.

## Before the session

- **One PC per participant** (or per pair) with this repository and Python 3. Nothing else: no
  kits, no `prepare.sh`. Pillow (`python3-pil`) only if they want to make a logo.
- **Ask in advance for a topic** each participant knows well and could explain in 45 minutes:
  a hobby, a part of their job, a recipe. Small is better: "sourdough starter", not "baking".
- Port 8080 is the retro course's: on PCs where it runs, the participants' courses use
  `--port 8090` (and up, one per course).
- **Accounts** in this course's web app for the participants, on the PCs they use. The page
  "Your own course" in the menu is the framework guide with the **workshop notes** beside it
  (`notes/FRAMEWORK.md`): their topic, the plan, the swap. You read them on the trainer page.
  The answers (`framework/answers.md`) open once they've written something: criteria and a worked
  example (a lesson on a sourdough starter) - good to know before you walk round at minute 30.
- Run through it once yourself (below, 10 minutes), so you know what `check` prints.

## Bring

- `framework/LESSONS.md` printed, one per participant - section 1 (the shape) and 7 (the
  checklist) are what they will look at most. Participants who prefer German: `de/framework/`.
- A finished retro lesson on the projector for the opening, as a trainee sees it: B1 with notes
  half written, the answers still locked.
- Paper for the planning step.

## Refresh

- **What the app knows:** lessons, notes beside them, answers that open once the notes differ
  from the empty template (whitespace doesn't count), trainer sheets for trainers only. Topic and
  structure come from `course.json` and Markdown files.
- **The five files of a lesson:** `lessons/L2-....md` (required), `notes/L2.md`,
  `## L2` in `lessons/answers.md`, `trainer/L2.md`, `de/lessons/L2-....md`.
- **The commands:**
  - `python3 framework/coursetool.py new DIR --title "..."` - copies the template and the app; the
    folder stands on its own.
  - `coursetool.py lesson DIR L2 "Title - subtitle"` - the files from skeletons. The id must fit a
    group's `id` pattern, or it says which patterns exist.
  - `coursetool.py check DIR` - per lesson what's missing, every link that goes nowhere; exit 1 on
    errors.
  - `cd DIR && python3 web/serve.py --port 8090` - first start asks for the trainer account.
- **`check` checks presence, not quality:** right after `lesson` everything is "complete" -
  because the skeletons exist. Say it before they are surprised by it.
- **Changes:** Markdown is read fresh on every page view; `course.json` only at the start.
- **Languages:** default `["en", "de"]`. A course in German only: `"languages": ["de"]` and delete
  the template's `de/` folder (`check` warns if it's left over).
- **No images, no HTML** in lessons - on purpose (nothing in a lesson can run).
- **Accounts and notes** live in `DIR/data/coaching.sqlite3`: back it up, never commit it.

## Flow

| min | |
|---|---|
| 0-10 | **Opening:** B1 on the projector, as a trainee. Type a prediction into the notes - now the answers open. "Everything you see here is five text files. In 90 minutes you will have your own." |
| 10-20 | The method in three sentences: predict before trying; one idea per section; the answers come after your own attempt. Show `framework/README.md`, the table of the five files in `LESSONS.md`. |
| 20-30 | Everyone: `coursetool.py new`, start it, create the trainer account, open L1 (the example lesson). Then make a trainee account and look at L1 again as the trainee - no trainer sheet. |
| 30-45 | **Plan on paper** (or in the workshop notes), not in the editor: the one sentence "after this lesson you can ...", two or three sections, one "try it" with a prediction, two exercises. Pairs read each other's plan: is every exercise answerable from the sections? |
| 45-75 | **Write:** `coursetool.py lesson . L2 "..."`, then the lesson, the notes (same exercise numbers), the answers with reasons, the trainer sheet. Reload the page as they go. |
| 75-85 | `check`, then swap seats: each one does the partner's lesson as a trainee, with a real prediction. The author watches and keeps quiet. |
| 85-90 | One sentence each: where did the partner get stuck? That's what the second version of the lesson fixes. Homework: L3, and `course.json` (title, groups). |

## Typical mistakes

- **The topic is too big.** "Photography" can't be done in a lesson; "why a picture gets blurred
  when the shutter is slow" can. Cut it down in the planning step, not while writing.
- **Answers in the notes template** ("Exercise 1: the starter needs ___"): then the trainee only
  fills gaps, and the template barely changes - the answers open after one word. The notes give
  structure, no content.
- **Exercise numbers differ** between lesson, notes and answers. Then nobody knows which answer
  belongs to which question.
- **Exercises the lesson doesn't prepare.** The author knows it, so it "is obvious". The swap at
  minute 75 finds these.
- **Renaming an id** (`L2` -> `L3`) after trainees started: their notes are stored under the old
  id and seem lost. The words after the `-` can change, the id can't.
- **Links in a translation** written as `../README.md`: they are written as in the original.
  `check` reports them.
- Editing `course.json` and wondering why nothing changes: restart the server.
- Two courses on one port: the second start says the port is busy - take the next one.

## The aha moment

At the swap: the author watches someone else stumble over an exercise that was "obvious" - and
sees why the method wants the prediction written down first. Most people rewrite their lesson
afterwards without being asked.

## Variant: teach-back for trainees (2 × 90 min)

At the end of the course, each trainee writes a two-lesson course on something from it - a
machine from S1-S8, a project unit, a basic like two's complement - for the next group of
trainees. Same flow; the second session is for L2 and the swap with a partner. What it shows you:
whether they can explain it, choose a good "try it", and predict where a beginner gets stuck.
The best ones can become part of the course.
