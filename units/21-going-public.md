# Unit 21: Going public - what to check before anyone can see it

On 2026-12-26 two repositories went from private to public: the Retro Workbench and the getting-started
guide. Before the switch there was a checklist: are the docs still true, who is named in the
commits, does the description fit. After the switch: do the downloads work for a stranger? Public
means anyone can clone it, copy it, and search it, and you can't take any of that back. This unit
goes through that checklist and lets you find and fix leaks in a practice repository before they
become public. Answers go into `notes/21.md`.

**When:** after units 3 and 18 (git). Everything happens in `sandbox/u21`, with a made-up person, *Anna*.

## What "public" really means

- **Everyone can read all of it:** every file, *every old version*, every commit message, every name and
  email address in the history.
- **It gets copied:** clones, forks, search engines, archives, AI training data. Making the repository private
  again or deleting it doesn't remove those copies.
- **History is forever.** Deleting a file in a new commit leaves it in all the old ones. `git log -p` shows
  it to anyone who looks.

So the checking has to happen **before** the switch. After it, there's only damage control: a leaked
password gets changed, not deleted.

## The checklist

What was checked for the Workbench, sorted into five questions:

**1. Who am I in it?**
- Every commit has an author name and an email. The projects use a handle (`joergr72idb`) and GitHub's
  **noreply address** (`NUMBER+handle@users.noreply.github.com`), never a real name or a private
  mailbox. Checked: all commits of both repositories.
- Set it *before* the first commit: `git config user.name` / `user.email`. Changing it later only
  changes new commits.

**2. What's in it that shouldn't be?**
- **Secrets:** passwords, tokens, keys, also in old commits.
- **Your machine:** home paths (`/home/anna/...`), host names, IP addresses from your network.
- **Other people's property:** ROM images (the PC kit: "put your own IBM AT ROMs in `roms/`", which
  is in `.gitignore`), Amiga Kickstart ROMs (never downloaded or committed), scanned books (the
  reference library never goes into git), disk images you don't have the rights to.
- **Things not ready to be named:** the projects' public texts don't name private work that isn't
  ready yet.

**3. What does it say?**
- The README is **true today**. Before the switch, seven places still said "four kits on macOS", though
  all nine worked by then.
- A **licence** (`LICENSE`): without one, nobody may legally use the code, even though they can see it.
  The getting-started guide is MIT, the Workbench GPL-3. The Amiga kit has both: MIT for the kit and GPL-3
  for the FujiNet parts it shares with other projects.
- The **"Made with AI"** note at the top of every public README: readers should know how it was made.
- The repository's **description** on GitHub (the Workbench's still said "Concept: ...").

**4. Does it work for a stranger?**
- While private, `releases/latest/download/...` returns 404 to anyone without access. The `curl` lines in
  the guide could only be tested *after* the switch, and that was on the checklist too.

**5. Who decides?**
- The switch is the owner's decision and click (`gh repo edit --visibility public`, or Settings on GitHub).
  Not a helper's, and never an assistant's.

## Licences in two sentences each

- **MIT:** do what you want with it, keep the copyright note. Others may even build closed products on it.
- **GPL-3:** use and change it freely, but if you give a changed version to others, you must give them the
  source too, under the GPL. Code stays open.

## Exercise 1 - who is in the history? (read only)

```sh
git -C ../retro-workbench log --format='%an <%ae>' | sort | uniq -c
git -C ../retro-getting-started log --format='%an <%ae>' | sort | uniq -c
git config user.name; git config user.email
```

How many commits, how many different identities? What kind of email address is it, and why that one?
What would *your* commits show right now?

## Exercise 2 - Anna's first repository

Anna made a small project with everything going wrong at once:

```sh
mkdir -p sandbox/u21 && cd sandbox/u21
git init -q demo && cd demo
git config user.name "Anna Example"; git config user.email "anna.example@example.com"
printf '# Demo game\n\nA small game for the C64.\n' > README.md
printf '[server]\nhost = 192.168.1.20\npassword = hunter2\n' > config.ini
printf 'make -C /home/anna/retro/development-kit-c64-and-fujinet\n' > build.sh
mkdir roms && printf 'not really a ROM\n' > roms/kernal.rom
git add -A && git commit -qm "First version"
```

Then she noticed the password, and her real name:

```sh
git rm -q --cached config.ini && echo config.ini > .gitignore
git add .gitignore && git commit -qm "Remove the config"
git config user.name "anna-dev"; git config user.email "12345+anna-dev@users.noreply.github.com"
printf '# Demo game\n\nA small game for the C64. Made with AI.\n' > README.md
git commit -qam "README: AI note"
```

(`git config` without `--global` only changes this one practice repository.) List at least five
problems before you go on. Which ones did Anna's two fixes really solve?

## Exercise 3 - the history remembers

```sh
git log --format='%an <%ae>' | sort | uniq -c
git ls-files
git log --oneline -S hunter2
git grep -n hunter2 $(git rev-list --all)
```

Predict each: is `config.ini` still in the repository? Is "Anna Example" gone? What does `-S hunter2`
find, and what does `git rev-list --all` hand to `git grep`?

## Exercise 4 - scan for leaks

```sh
P='/home/[a-z]|192\.168\.|password *=|@[a-z0-9.-]+\.(com|de|org)'
git grep -n -I -E "$P"
git grep -n -I -E "$P" $(git rev-list --all) | sort -u
cd ../../..
git -C ../retro-workbench grep -n -I -E "$P" | head
cd sandbox/u21/demo
```

The first `grep` looks at today's files, the second at every version. Which leaks only show up in the second?
The scan of the real Workbench finds one line: is it a leak? (Read it.) Why does every scanner need a
person to read its results?

## Exercise 5 - `.gitignore` comes too late

```sh
echo "roms/" >> .gitignore
git status --short
git ls-files roms
git check-ignore -v roms/kernal.rom; echo "exit: $?"
git check-ignore -v --no-index roms/kernal.rom
```

Anna added `roms/` to `.gitignore`. Is the ROM out of the repository now? What's the difference between the
two `check-ignore` lines? Look at `../development-kit-pc-and-fujinet/.gitignore`: why was `roms/` there
from the start?

## Exercise 6 - clean up, and start a clean history

The files first:

```sh
git rm -q --cached roms/kernal.rom
sed -i 's#/home/anna/retro#..#' build.sh
git add -A && git commit -qm "No ROM, no home path"
```

The files are clean now, but the history isn't. Before anything is public, the simplest fix is a new history
that starts with today's files:

```sh
git checkout -q --orphan public
git commit -qm "Demo game, first public version"
git log --oneline public
git log --format='%an <%ae>' public | sort -u
git grep -n -I -E "$P|hunter2" $(git rev-list public); echo "scan exit: $?"
cd ../../..
```

(`$P` is the pattern from exercise 4: set it again if this is a new terminal.) What does `--orphan` do? What is lost with the old history, and why is that acceptable *before* going public?
What does a scan exit code of 1 mean here? And if the old history had already been public: what would
Anna have to do about `hunter2`?

## Check questions

1. Name three things a public repository shows besides today's files.
2. Why doesn't deleting a file in a new commit help? What does help, before and after going public?
3. Why `.gitignore` before the first commit, and not after?
4. A repository has no `LICENSE`. What may a stranger do with the code?
5. Why could the download links only be tested after the switch?
6. Write your own checklist: five lines you would check before making your next project public.

## If you get stuck

`git help log` (`-S`), `git help check-ignore`, `git help checkout` (`--orphan`), `git help config`, and
GitHub's help page "Setting your commit email address". Write down the command and what it showed.
