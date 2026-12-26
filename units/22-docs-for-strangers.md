# Unit 22: Writing docs for strangers - the reader can't ask you

The getting-started guide (`../retro-getting-started/GETTING-STARTED.md`) said it plainly: "Please don't
download the kits as ZIP files from GitHub." Then came the first test on Windows. Its shell history
showed kits downloaded as ZIPs, `Zone.Identifier` files deleted by hand, setups started with `sudo`, and
`apt install` lines typed by hand, with typos. Later, in the workbench, came the question "Where should I
find the icon to click? There were messages to trust the folder." The tester was no beginner. The
guide had the right facts. They just weren't where a reader would see them, in the form a reader
would follow. This unit is about writing for someone who can't ask you: what the guide changed after
watching a real reader, how a good error message works, and how to test a text on a person. Answers go
into `notes/22.md`.

**When:** any time after unit 17. It's best after a trainee has followed someone else's instructions and
got stuck. Nothing needs to be built.

## What the reader really does

- **Skims.** A reader looks for the next command, not for the paragraph around it. A warning inside a
  paragraph is often never read.
- **Takes the obvious path.** On GitHub, the green *Code* button offers *Download ZIP*. If the guide doesn't
  name that button, the reader won't connect "don't download ZIP files" with it.
- **Tries the strongest tool when stuck.** "Permission denied" → `sudo`. That works once and breaks
  everything after (unit 17).
- **Reads the screen, not the guide.** A dialog ("Do you trust the authors?") or an icon nobody mentioned
  is a dead end.
- **Arrives with a symptom.** When something goes wrong, the reader knows what they *see* ("Permission
  denied", a folder called `...-main`), not what caused it.

## Five rules, and where the guide uses them

1. **One action per step, and what you'll see after it.** Step 3: run `make check`, it says "the kit is
   ready". The reader can tell whether they are still on track.
2. **Name things as they appear on screen.** "GitHub's green *Code* button, *Download ZIP*", not "an
   archive".
3. **A warning says why and what to do if it already happened.** The new ZIP box (commit `7785ff4`): no
   version, no updates, a `-main` folder, a second copy. And then: "Already have a ZIP copy? Delete its
   folder and get the kit again."
4. **Troubleshooting by symptom.** Section 8: every entry starts with what the reader sees: "**Permission
   denied** in a kit:", "**The kit's folder ends in `-main`:**". The cause and the fix follow.
5. **Facts that age get a date or a general word.** "tested on Ubuntu 26.04" is honest with a version.
   "all nine kits" is wrong the day a tenth comes. "four kits on macOS" was still wrong in seven places
   before going public (unit 21).

## Messages are documentation too

The reader sees a script's messages *instead* of the guide. A good message answers three questions: **what
happened, what to do, and can I copy the next step?**

```
$DIR is on a Windows drive: use a folder in the Linux home, e.g. ~/retro
```
```
VS Code belongs on the Windows side. In PowerShell:
  winget install -e --id Microsoft.VisualStudioCode
then in VS Code the extension 'WSL' (by Microsoft). Open a new WSL terminal and run this script again.
```
```
missing packages: libsdl2-dev
  sudo apt install libsdl2-dev
```

The last one also keeps `sudo` where it belongs: on the one line that needs it, typed by the person. The
root check from unit 17 says what, why, what to do instead, and names the one exception.

## Exercise 1 - before and after (read only)

```sh
git -C ../retro-getting-started show 7785ff4 -- GETTING-STARTED.md
```

The old text already said "Please don't download the kits as ZIP files". Compare the old sentence with the
new box. List every difference in form, not only in content: where it stands, how it looks, which words name
the thing on screen, what it says happens, what it says to do afterwards. Which of the five rules does each
difference follow? Why didn't the old sentence work?

## Exercise 2 - from advice to symptom

Here are three troubleshooting entries as people often write them:

- "Make sure the file permissions are correct."
- "Avoid downloading ZIP archives."
- "Emulator problems: check your configuration."

Rewrite each as **symptom: cause. Fix.** Write the symptom in the words the reader sees on the screen,
and make the fix a command or a click. Then compare the first two with section 8 of
`../retro-getting-started/GETTING-STARTED.md`. Why can't the third be rewritten without knowing what really
went wrong?

## Exercise 3 - grade the messages

```sh
grep -n 'die "' ../retro-getting-started/get-workbench.sh
```

Pick five messages. For each, answer the three questions (what happened? what to do? can I copy the next
step?). Rewrite the two weakest. For example, `curl is missing` says what, but not what to type on Ubuntu,
macOS or WSL. Keep each rewrite short enough to read in one glance.

## Exercise 4 - find the real gap

After `sh get-workbench.sh` in WSL, the tester wrote: "Where should I find the icon to click? There were
messages to trust the folder." Read step 7 as it was then (the paragraph that ends with the Get Started
page):

```sh
git -C ../retro-getting-started show 498d0c1~1:GETTING-STARTED.md | sed -n '/^## 7\./,/^## 8\./p'
```

 What does a first-time VS Code user see after the window
opens that the guide doesn't mention? Write the missing paragraph, at most six lines. Say what appears,
what to click, where the workbench is in the window and what it looks like, and what the reader should see
when it worked. (If you don't know the workbench's icon, start it and look: say what you see, not what you
think.) Afterwards, compare yours with the paragraph the guide got from this lesson: `git -C
../retro-getting-started show 498d0c1`.

## Exercise 5 - facts that will go stale

```sh
grep -n -E "[0-9]+ kits|four|nine|v[0-9]+\.[0-9]+|tested on|26\.04" ../retro-getting-started/README.md ../retro-getting-started/GETTING-STARTED.md
```

Sort the hits: which are fine (a dated test result, an example), which will be wrong after the next kit or
the next version? For two of them, write a version that stays true longer, or say why the number should
stay (sometimes a number is the clearest thing for the reader).

## Exercise 6 - the stranger test

Write a short guide (at most eight steps) for a task a classmate hasn't done yet. Choose one:

- start the Atari 800XL from this course (`tools/machine.sh atari`) and make BASIC print `6*7`;
- open the course's web app, find lesson B3, write one note and mark it done;
- take a `make shot` in a kit and find the text it read off the screen.

Follow the five rules. Then **swap**: your partner follows only your text. You watch and say **nothing**.
Write down every moment they hesitate, scroll back, ask, or do something you didn't expect. Then fix your
text, and swap back for one more try.

## Check questions

1. The guide said "don't download ZIP files" and the tester did it anyway. Name two reasons why that
   happened.
2. Why does a warning need "what to do if it already happened"?
3. Why are troubleshooting entries sorted by symptom and not by cause?
4. Name the three questions a good error message answers. Which message from the kits answers all three?
5. In the stranger test, why must the author stay silent?
6. Which fact in a guide of yours would go stale first, and how would you notice?

## If you get stuck

`../retro-getting-started/GETTING-STARTED.md` (steps 1, 2 and 8), `git -C ../retro-getting-started log
--oneline` (what changed after each test), and the messages in `get-workbench.sh` and in a kit's
`tools/setup-linux.sh`. Write down where you got stuck: that's the same thing the stranger test looks for.
