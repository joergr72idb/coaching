# Unit 35: Says who? - what "tested" really means

"Works." "Tested." "63 lessons." Sentences like these stand in every README, every ticket and every handover, and sooner or later somebody relies on them. This unit takes five such
sentences from these projects, all written in good faith, and asks each one the same question: **how do we know?** No hardware, hardly any code, and the tool you
take home is a way of writing. Answers go into `notes/35.md`.

**When:** after unit 20 (kinds of tests) and unit 22 (writing for strangers). You need this course as a git clone and the folder `../poorman-fujinet-rs232`. Stay in the
course folder for all commands.

## Five kinds of sentences

| Kind | Example | What it needs |
|---|---|---|
| **measured** | "ran on a ThinkPad 390E on 30 December" | who, what, where, when |
| **concluded** | "should run on other PCs with a serial port" | the reason, and a word like *should* |
| **copied** | "the README says 63" | the source: did *that one* measure? |
| **stale** | "next comes the breadboard" (written in spring, read in winter) | a date |
| **unknown** | "why the echo happens is not known" | nothing. The most honest line of all |

A false sentence is rarely a lie. Mostly it was true once, or somebody copied it, or it says a little more than was tested.

## Exercise 1 - sort them

Which kind is each one, and which **one question** would you ask its author?

1. "The game runs on all nine machines."
2. "I have run every exercise myself." (The course has got six new lessons since then.)
3. "At 115200 baud: 247,624 requests, 0 repeats, on a ThinkPad 390E."
4. "Everything that was on the board is overwritten."
5. "The spare board has the old firmware on it."
6. "The fault can't come back."
7. "Not tested on a real Amiga."
8. "All tests are green."

## Exercise 2 - the number that was copied

On 31 December 2026 this course's README said "63 lessons". The author's start page on GitHub still said 57, so it was to be corrected. The new number was "checked": somebody looked into
the README, read 63, and wrote 63. Now count:

```sh
mkdir -p sandbox/u35
cat > sandbox/u35/count.py <<'END'
"""How many lessons does the README claim, and how many are there? For a few versions of this course."""
import re, subprocess

def git(*args):
    return subprocess.run(("git",) + args, capture_output=True, text=True, check=True).stdout

LESSON = r"(basics|programming|hands|digital|systems|units)/[A-Z]?\d+-[^/]+\.md"
for version, what in (("12cf3f6", "first public version"), ("8c21698", "unit 25"), ("3a3affa", "unit 29"),
                      ("8dd807a", "unit 30"), ("6727c2f", "unit 31")):
    claimed = re.search(r"(\d+) lessons", git("show", version + ":README.md")).group(1)
    files = git("ls-tree", "-r", "--name-only", version).splitlines()
    print("%s %-22s README says %s, counted %d" % (
        version, what, claimed, sum(1 for f in files if re.fullmatch(LESSON, f))))
END
python3 sandbox/u35/count.py
```

1. How many lessons were there really? Since which version has the number been wrong?
2. Every new number was "the old one plus one". Why does a mistake never go away like this?
3. What was wrong with the check on 31 December? Which of the five kinds was the README's sentence?
4. A story to go with it: while this unit was being written, two commands counted the lessons. One said 64, the other 36. What would you do? What would you **not** do?
   (The second one used a faulty search tool. That came out when somebody looked at the list itself instead of the number.)

## Exercise 3 - let the number check itself

A number that a program can count shouldn't be looked after by hand. Write a test (unit 28): it reads the number from today's `README.md`, counts the lessons, and ends with an error if they
differ. This is the frame:

```sh
cat > sandbox/u35/claim.py <<'END'
"""Does the README claim the right number of lessons?   python3 claim.py [README]"""
import re, subprocess, sys

readme = sys.argv[1] if len(sys.argv) > 1 else "README.md"
claimed = 0         # TODO: the number in front of " lessons" in the file `readme`
counted = 0         # TODO: the lesson files Git knows today: git("ls-files"), as in count.py

print("README says %d, counted %d" % (claimed, counted))
sys.exit(claimed != counted)
END
python3 sandbox/u35/claim.py; echo "exit code $?"
```

1. Before you change anything: the empty frame is green already. Why is that dangerous?
2. Fill in the two lines. Red or green? Read the message. Would it help a stranger?
3. Prove that it can fail: change the number in a **copy** of the README, `cp README.md sandbox/u35/`, and give the test the copy's path.
4. Is there a better way than a correct number? Think of a sentence without one.

## Exercise 4 - "no errors found"

A board's log is searched for errors after flashing. This is the test:

```sh
cat > sandbox/u35/check.sh <<'END'
#!/bin/sh
# any errors in a board's log?
if grep -q -i "error" "$1"; then echo "$1: ERROR"; else echo "$1: fine"; fi
END
printf 'FujiNet v1.6.2-dev Started @ 11\nLittleFS mounted.\nSetup complete @ 479 (468ms)\n' > sandbox/u35/board1.log
: > sandbox/u35/board2.log
sh sandbox/u35/check.sh sandbox/u35/board1.log
sh sandbox/u35/check.sh sandbox/u35/board2.log
```

1. Two logs, twice "fine". What do you know about the first board, what about the second?
2. This really happened: the recording of a board's start came back **completely empty**. The program had simply recorded nothing. What would the script have reported?
3. Repair the test: it may only say "fine" if it has **seen** a good start. Which line of the log proves one? Run it again with both logs.
4. Where do you know this pattern from? A smoke detector without a battery, for example. Find two more, one of them from your own work.

## Exercise 5 - which board is it?

Two boards of the same kind lie on the bench. Somebody wants to try out a flash script on "the second board, the spare one with the old firmware". A board is plugged in. The
facts, in order:

| | |
|---|---|
| 1 | Somebody wrote in the morning: "the second board still has the old firmware on it". |
| 2 | The board that is plugged in has the USB serial number ending in `716`. |
| 3 | The notes on the *second* board say: serial number ending in `873`. |
| 4 | Other notes, from the evening before: board `873` was flashed again and has been doing its duty at a PC since then. |
| 5 | The chip's own address (MAC) is read. It belongs to the *first* board. |
| 6 | The first board has the old firmware on it. |

1. Which sentence was wrong, and which kind was it?
2. What would have happened if board `873` had been plugged in, and somebody had believed the sentence?
3. Up to which fact would you have stopped, and from which one on would you have flashed? What would you have done *before* that, all the same?
4. Reading the number took ten seconds. Write a rule for your own work from it, one sentence.

## Exercise 6 - before and after (read only)

After the test the limits in the project's README were rewritten:

```sh
git -C ../poorman-fujinet-rs232 show 4718c3b
```

1. What did the author measure, on what, and when? What do they say about the things they did **not** try?
2. Why does it still say that the second board was never on a serial port?
3. Rewrite these three in the same way. Invent nothing: where something is missing, write what is missing.
   a) "Works on all PCs." (one ThinkPad 390E)
   b) "The installation has been tested." (on Linux, by the author)
   c) "Writing to the disk drives works." (nobody has tried it)

## Exercise 7 - your own

Take something you have written yourself: a README, a handover, a ticket, an application. Mark every sentence that claims something: **M**easured, **C**oncluded, co**P**ied, **S**tale,
**U**nknown. Then rewrite the three weakest ones. Swap with somebody, and ask each other only one question, again and again: *how do you know?*

## Check questions

1. "Tested" - which four things are missing?
2. Why is "not tested" more useful to a reader than nothing?
3. What is the difference between "no error found" and "found that there is no error"?
4. When may you copy a number?
5. An AI assistant reports: "Done, all tests pass." Which question do you ask? (Unit 16)

## If you get stuck

Unit 20 for "exit code or a real check", unit 22 for facts that go stale, unit 28 for tests that have to be red first. Exercise 1 has no single right answer. A good question is worth more than the
right letter.
