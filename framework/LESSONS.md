# Writing lessons by hand

A lesson is up to five plain text files. Only the first is required; the others switch on parts of
the page. Write them in any editor; reload the page to see the result.

| File | What it does | Required |
|---|---|---|
| `lessons/L3-fractions.md` | the lesson, shown on the left | yes |
| `notes/L3.md` | the empty notes a trainee starts with, on the right | no, but use it |
| `## L3` in `lessons/answers.md` | the answers, under the notes once the trainee has written something | no |
| `trainer/L3.md` | the trainer sheet, under the lesson, trainers only | no |
| `de/lessons/L3-fractions.md` | the German version (same path under `de/`) | no |

`python3 framework/coursetool.py lesson DIR L3 "Fractions - adding them by hand"` makes all of
them from skeletons. Then `coursetool.py check DIR` shows what is still missing.

## 1. The lesson file

**Name:** `<id>-<words>.md` in the group's folder: `L3-fractions.md`, `B1-number-systems.md`,
`04-ports-and-instances.md`. The id must fit the group's `id` pattern in `course.json`, and must
be unique in the whole course - it is the lesson's address (`/lesson/L3`), the name of its notes,
its answers and its trainer sheet. Don't rename an id once trainees have started: their notes are
stored under it. The words after the `-` can change any time.

**First line:** the title, `# L3: Fractions - adding them by hand`. The `L3:` prefix is removed
in the menu; the part before ` - ` is the short title shown in the menu, the whole line on the
overview card.

**The shape that works** (the retro course uses it in every lesson):

```markdown
# L3: Fractions - adding them by hand

One or two sentences: what the trainee can do after this lesson, and why it matters.

## 1. The idea
Explanation, short paragraphs, an example right away.

## 2. A closer look
One idea per numbered section. A table, a worked example.

## 3. Try it
Something to do - with "before you start, write down what you expect".

## Exercises
1. a) ... b) ...
2. A thinking question.

## Questions
- Can you explain ... in your own words?

## If you get stuck
Where to look, whom to ask.
```

Rules of thumb:

- **One lesson = one session** (45-90 minutes). Bigger topics: two lessons, or "2 × 90 min" on the
  trainer sheet.
- **Predict before trying.** Every "try it" asks for a prediction first, and the notes file has a
  line for it. This is the core of the method: the surprise between prediction and result is where
  learning happens.
- **Concrete first, abstract after.** Start with something the trainee can see or do, then the rule.
- **Number the exercises and their parts** (1. a) b)) - the notes and the answers use the same
  numbers, so trainee, answers and trainer talk about the same thing.
- **Link back** to earlier lessons instead of repeating them: `see [L1](L1-how-this-course-works.md)`.
- End with "If you get stuck" - trainees work alone between sessions.

## 2. What the Markdown can do

The page shows a small, safe subset of Markdown:

| Works | Write |
|---|---|
| headings | `## 2. Try it` (`#` only for the title) |
| bold, italic, code | `**bold**`, `*italic*`, `` `code` `` |
| lists, nested by indent | `- item`, `1. item`, `   a) part` |
| tables | `\| a \| b \|` with a `\|---\|---\|` line, `:---:` to centre |
| code blocks | three backticks, optionally with a language |
| quotes, lines | `> a quote`, `---` |
| links | `[text](other-file.md)`, `[text](https://...)`, `<https://...>` |

**Not:** images and raw HTML (HTML is shown as text, on purpose - nothing in a lesson can run).

**Links between pages** are written as relative file links, exactly as on GitHub:
`[L1](L1-how-this-course-works.md)`, `[the intro](../INTRO.md)`, `[answers](answers.md)`. The app
turns links to lessons and `docs` pages into page links; a link to `answers.md` becomes "answers
open under your notes"; a link to any other file is shown as "On your notebook: path" - good for
exercise files that lie next to the course. Links to sections: `[x](L1-how-this-course-works.md#1-the-idea)`
(the anchor is the heading in lower case, spaces as `-`, other signs dropped).

## 3. The notes file

`notes/L3.md` is what the trainee sees in the notes box before writing anything. Give the
structure, leave the answers empty:

```markdown
# Notes - L3: Fractions

Write your prediction before you try anything.

## 3. Try it
My prediction:
What happened:

## Exercise 1
a)
b)

## Where it stopped making sense
```

Important: the answers open when the notes **differ** from this file (spaces don't count). So
the template must not contain anything the trainee would only need to keep. And once trainees have
started, change it only a little: if the course is in Git, the committed version counts.

"Where it stopped making sense" is the most useful line for the trainer: it shows what to explain
again.

## 4. The answers

One `answers.md` per group folder (`lessons/answers.md`), one section per lesson. The heading
starts with the id - `## L3` followed by anything. Answers can also be kept apart in more files
next to it, `answers-<anything>.md` (for example for lessons linked in from another folder); the app
and `coursetool.py check` look there too:

```markdown
# Solutions

Try first, then compare.

## L3 - Fractions

1. a) 5/6  b) 1 1/12
2. Because 1/2 and 1/3 count different pieces: first cut both into sixths.
```

Everything up to the next `## ` heading is shown. Give the reasoning, not only the result - a
trainee who got it wrong needs to see *where*. A lesson without a section shows "talk it through
with your trainer".

## 5. The trainer sheet

`trainer/L3.md`, shown under the lesson to trainers only. The shape the retro course uses:

| Part | Content |
|---|---|
| first lines | **Goal**, **Time**, link to the lesson |
| Bring | material, hardware, printouts, accounts made beforehand |
| Refresh | the facts the trainer should have ready - a cheat sheet |
| Flow | a table `min` / what happens, starting with an **opening** that makes them curious |
| Typical mistakes | where trainees go wrong, so you see it coming |
| The aha moment | how you can tell it landed |

`trainer/README.md` is the overview of all sheets (time and material per lesson) - keep it by hand;
trainers reach it as "Trainer sheets" in the menu. A sheet named like a `docs` page
(`trainer/INTRO.md`) appears under that page.

## 6. Translations

The top-level files are in the course's source language (the first of `languages` in
`course.json`, English by default). A translation has the **same path** under the language's
folder: `de/lessons/L3-fractions.md`, `de/lessons/answers.md`, `de/trainer/L3.md`, `de/INTRO.md`.
Keep the headings and numbering identical to the original.

- **Links in a translation are written exactly as in the original** (they are resolved from the
  original's place): in `de/INTRO.md`, `[README](README.md)`, not `../README.md`.
- Untranslated pages are shown in the source language with a note. Translate when the original is
  stable.
- The notes file can be translated too (optional): `de/notes/L3.md`. A trainee's notes are kept
  once, whichever language they were written in; empty notes count as empty in every language.

## 7. Adding a lesson - the checklist

1. Pick the id: the next free one in its group (`L4`), or a new group in `course.json`.
2. `coursetool.py lesson DIR L4 "Title - subtitle"` (or write the files by hand).
3. Write the lesson: goal sentence, numbered sections, "try it" with a prediction, exercises,
   questions, "if you get stuck".
4. Write the notes file with the same exercise numbers.
5. Write the answers section, with reasons.
6. Write the trainer sheet; add a line to `trainer/README.md`.
7. Add a line to the course's `README.md`.
8. `coursetool.py check DIR` - no errors, then read the page in the browser as a trainee would:
   is every exercise answerable from the lesson?
9. Do every exercise yourself once. Things that "obviously work" are where trainees get stuck.
10. Commit (if the course is in Git).

## 8. A new group

Add it to `groups` in `course.json`, make its folder, restart the server:

```json
{"key": "projects", "folder": "projects", "id": "P\\d+", "title": "Projects", "hint": "After L3."}
```

Groups are shown in the order of the list. `"order": ["P3", "P1", "P2"]` sets your own order
inside a group; without it, lessons are sorted by number (P2 before P10).
