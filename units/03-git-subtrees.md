# Unit 3: Git - subtrees, and rewriting history

Retro Game Battle (RGB) contains the four development kits, and the CPC network library, as
copies inside its own repository. Each of them is also a repository of its own on GitHub. This
unit explains how that works (**git subtree**), and why rewriting history - as done for the
author names in mid-November - is a big step. Answers go into `notes/03.md`.

## The problem subtrees solve

RGB's clients are built with the kits. Someone who clones RGB should get a working game without
cloning five other repositories into the right folders. But the kits must stay separate projects
too: other people use them without RGB.

```
GitHub: development-kit-cpc-and-m4          GitHub: retro-game-battle
  its own history, 30+ commits                devkits/development-kit-cpc-and-m4/   <- a copy
         |                                    devkits/development-kit-atari-xl-and-fujinet/
         |   git subtree pull --squash        devkits/...c64..., ...apple2...
         +----------------------------------> lib/fujinet-network-cpc/              <- a copy
              "bring the kit's new commits      clients/, server/, ...
               over as ONE commit"
```

- **A subtree is just files in a folder.** Someone cloning RGB needs no special command - unlike
  a *submodule*, which is only a pointer and must be fetched separately.
- **`--squash`**: the kit's whole history arrives as one commit ("Squashed '...' changes from
  13be060..ef6694a"), so RGB's log isn't flooded with kit commits.
- **The rule** (RGB's `CLAUDE.md`): change a kit **in its own repository**, then pull it into RGB.
  Never edit `devkits/...` inside RGB directly - the next pull would mix things up.

## Exercise 1 - read a subtree commit (read only)

```sh
cd ~/retro/retro-game-battle
git log --oneline --grep="Squashed" | head
git show --stat e6d30cb | head -20
```

1. Which folder does `e6d30cb` update, and from which kit commit to which?
2. The commit message ends with `git-subtree-dir:` and `git-subtree-split:`. What do you think
   git uses them for on the *next* pull?
3. Compare: `git -C ../development-kit-cpc-and-m4 log --oneline -3`. Is the kit's newest commit
   the same hash as `git-subtree-split`? What does it mean if it isn't?

## Exercise 2 - try it in a sandbox

Nothing here touches a real project. Make two small repositories and join them.

If git has never been used on this PC, the first commit stops with "Author identity unknown". Set
a name once (your handle is enough, it goes into every commit you make):
`git config --global user.name "yourhandle"` and `git config --global user.email "you@example.invalid"`.

```sh
mkdir -p ~/retro/coaching/sandbox && cd ~/retro/coaching/sandbox
git init -q kit  && echo "v1" > kit/tool.txt  && git -C kit add . && git -C kit commit -qm "kit v1"
git init -q game && echo "game" > game/main.txt && git -C game add . && git -C game commit -qm "game"

cd game
git subtree add --prefix=devkits/kit ../kit master --squash   # new repos here start on 'master'
ls devkits/kit; git log --oneline

echo "v2" > ../kit/tool.txt && git -C ../kit commit -qam "kit v2"
git subtree pull --prefix=devkits/kit ../kit master --squash -m "pull kit v2"
cat devkits/kit/tool.txt; git log --oneline
```

**Predict before each `git log`:** how many commits, and which messages?

Then the mistake on purpose: edit `devkits/kit/tool.txt` *inside* `game`, commit it, change the
same line in `kit` differently, and pull again. What happens? Write down how you'd fix it.

`sandbox/` is in `.gitignore`: delete it whenever you like (`rm -rf ~/retro/coaching/sandbox`).

## Part 2: rewriting history

Every commit stores an author name and e-mail, and its hash is computed **from** them (and from
the parent's hash). In November several repositories were rewritten so the public ones show the
handle `joergr72idb` instead of a real name. The old states were kept: `../backups/` holds them
as `...-before-name-fix-2026-11-15.git` and `...-prename-20261116-0843.git`.

What a rewrite does:

```
before:  A --- B --- C          (C's hash depends on B's, B's on A's)
                                 change the author in A ...
after:   A' --- B' --- C'       ... and every later hash changes too
```

- Anyone who cloned before has A-B-C; GitHub now has A'-B'-C'. A plain `git pull` fails or
  merges both histories together.
- The push needs `--force`, which overwrites what is on GitHub.
- That's why there was a backup first, every time.

## Exercise 3 - think it through (paper)

1. RGB's squash commits name kit hashes (`git-subtree-split: ef6694a...`). The kits were
   rewritten too. What happens to RGB's next `git subtree pull` if the kit's old hashes no longer
   exist? (Hint: what does git look for in exercise 1, question 2?)
2. On 2026-12-01 new real-name commits were found, made on another computer. The decision was
   **not** to rewrite again, only to make future commits right. Give two reasons why that can be
   the better choice for a public repository.
3. How do you check, before a push, which name your commits carry?
   (`git log --format='%h %an <%ae>' -5`.) Run it in one of your repositories.

## Check questions

1. Subtree or submodule: what does someone who clones RGB get with each?
2. Why "change the kit in its own repo, then pull" and never the other way round?
3. What makes a history rewrite on a public repository risky, in one sentence?
4. What does a backup before a rewrite let you do that nothing else does?

## If you get stuck

`git help subtree` (the examples at the end), and RGB's `docs/howto-devkits.md`. Write down the
command whose result surprised you.
