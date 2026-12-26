# Unit 18: Tags and releases - "what exactly did we test?"

A kit changes every week: a new emulator version, a fix, a new sample. Someone who downloads it on
a Tuesday may get a state nobody has ever built from scratch. That's why every kit has **tags**:
`v1.0`, `v1.1`, ... Each one marks a **tested set**, the kit together with the exact tool versions its
setup builds, checked with `make check` on a fresh machine. The workbench's **Get kits** and
`get-kits.sh` never fetch the newest state, only the newest tag. The Retro Workbench itself comes
as a **release** on GitHub: a file to download plus a checksum to prove it arrived intact. Answers go
into `notes/18.md`.

**When:** after unit 3 (git basics, the sandbox). Everything happens in `sandbox/`, with local
copies. Exercise 6 needs the internet, the others don't.

**You need a git name** for exercise 4 (annotated tags record who made them). If `git config
user.name` prints nothing, see unit 3 or ask the trainer.

## Commits, branches, tags

- A **commit** is one saved state, named by its hash (`db80be4...`). It never changes.
- A **branch** (`main`) is a name that *moves*: every new commit carries it forward.
- A **tag** (`v1.1`) is a name that *stays*: it points at one commit, for good. You don't move a
  tag. If someone has already fetched it, moving it means two people have different `v1.1`s.

Two kinds of tags:

| | lightweight | annotated |
|---|---|---|
| made with | `git tag v1.1` | `git tag -a v1.1 -m "message"` |
| is | just a name for a commit | its own object: who, when, a message, and the commit |
| `git cat-file -t` | `commit` | `tag` |
| used by | GitHub, when a release creates its tag | the kits: the message lists the tested versions |

## A kit's tag, read

```
$ git show v1.1 --no-patch
tag v1.1
Tagger: joergr72idb <...>
Date:   Sat Dec 26 12:11:04 2026 +0100

v1.1: tested set (2026-12-26)

Only change since v1.0: the setup scripts stop when run as root or with sudo
...
Built from these versions (make versions):

CPCSyntaxError: v0.16.0
fujinet-network-cpc: c7592dd
idsk: v0.20
rasm: v3.3.3
SDCC: 4.5.0
```

There are two levels of pinning here. The setup script pins every tool it downloads (`RASM_TAG=v3.3.3`,
`FNCPC_REV=c7592dd` at the top of `tools/setup-linux.sh`). The kit's tag pins the setup script. One
tag therefore fixes everything down to the last tool. `make versions` prints what is really built, and
that list went into the tag's message.

## How "the newest tag" is found

`get-kits.sh` asks the server for its tags without downloading anything, then sorts them:

```sh
git ls-remote --tags --refs URL | sed 's#.*refs/tags/##' \
    | grep -E '^v[0-9]+(\.[0-9]+)*$' | sort -V | tail -1
```

- `ls-remote --tags --refs`: the tags, without the `^{}` lines (exercise 2 shows what those are).
- `grep`: only names like `v1`, `v1.2`, `v1.2.3`. A tag like `test` or `v2-beta` never counts.
- `sort -V`: **version** sort. A plain `sort` compares letters, and `v1.10` would come before `v1.9`.

Then it clones and checks out the tag. That leaves the clone on a **detached HEAD**: no branch, just a
commit. That's fine for using a kit. For changing one, you'd go back to a branch first
(`git switch main`).

## A release and its checksum

A GitHub **release** is a tag plus files to download (*assets*) plus notes. The workbench's
release `v0.1.0` has two assets: `retro-workbench-0.1.0.vsix` (the extension) and `SHA256SUMS`:

```
30db7147b2845ef498aaa7c49e119dc873920715fc254b39dc7570bb190b5850  retro-workbench-0.1.0.vsix
```

SHA-256 turns any file into 64 hex digits. Change one bit of the file and about half of the 256 bits change: nearly every digit is different.
`get-workbench.sh` downloads both and runs `sha256sum -c`: if the file was cut off, damaged or swapped,
it stops. A checksum from the *same* place as the file proves "arrived intact". It doesn't prove
"made by the right person": for that you'd need a signature.

**A story from 2026-12-26:** the macOS test brought fixes after `v0.1.0` had been released. The
release was deleted, the fixed `.vsix` built, and the release made again under the same number. So the tag
moved to the new commit, and the checksum changed. It was acceptable because the repository was
still private and nobody else had a copy. Once it is public, a fix gets a new number (`v0.1.1`), and
`v0.1.0` stays what it was. That happened the same evening: `v0.1.1` brought the fix for kits linked into
`devkits/` (unit 23), and `releases/latest` moved on to it.

## Exercise 1 - read the tags (read only)

```sh
K=../development-kit-cpc-and-m4
git -C $K tag -n1 --sort=v:refname
git -C $K show v1.1 --no-patch
```

Which tags does the CPC kit have, and when were they made? Which tool versions does `v1.1` list?
Find the same versions at the top of `$K/tools/setup-linux.sh`.

## Exercise 2 - what the server tells, and the `^{}` lines

```sh
git ls-remote --tags $K
git ls-remote --tags --refs $K
git -C $K cat-file -t v1.1
git -C $K rev-parse v1.1 v1.1^{commit}
```

Predict: how many lines does each `ls-remote` print? The first one has extra lines ending in `^{}`.
Compare their hashes with what `rev-parse` prints. What is the first hash of `v1.1`, and what is
the `^{}` hash? (A local folder works like a URL here: `ls-remote` doesn't care.)

## Exercise 3 - trust the log, not the message

The `v1.1` message says: "Only change since v1.0: the setup scripts stop when run as root". Check it:

```sh
git -C $K log --oneline v1.0..v1.1
git -C $K diff --stat v1.0 v1.1
```

Is the message right? What else changed? Why is a message written by a person less reliable
than `git log`? Write one sentence on what the message *should* have said.

## Exercise 4 - a clone at a tag, and tags of your own

```sh
mkdir -p sandbox/u18
git clone -q $K sandbox/u18/cpc
cd sandbox/u18/cpc
git describe --tags
git -c advice.detachedHead=false checkout -q v1.0
git status | head -1
grep -c RETRO_ALLOW_ROOT tools/setup-linux.sh
git checkout -q v1.1
grep -c RETRO_ALLOW_ROOT tools/setup-linux.sh
git switch main
```

Predict the two `grep` counts before you run them. What does `git status` say on a tag? Then make one tag of
each kind and compare:

```sh
git tag mine-light
git tag -a mine-annotated -m "my first annotated tag"
git cat-file -t mine-light
git cat-file -t mine-annotated
git cat-file -p mine-annotated
git tag --contains 78abc18
cd ../../..
```

What does `--contains` answer, and why is `v1.0` not in its list?

## Exercise 5 - version sort

```sh
printf 'v1.9\nv1.10\nv1.2\nv2.0\n' | sort
printf 'v1.9\nv1.10\nv1.2\nv2.0\n' | sort -V
printf 'v1.9\nv1.10\nv1.2\nv2.0\ntest\nv2.1-beta\n' | grep -E '^v[0-9]+(\.[0-9]+)*$' | sort -V | tail -1
```

Predict each output. Which tag would `get-kits.sh` pick in the last line, and why not `v2.1-beta`?
The workbench does the same in JavaScript (`newestTag` in `../retro-workbench/extension/src/getkits.js`):
find the line that turns `v1.10` into numbers.

## Exercise 6 - a checksum, broken on purpose (the last part needs the internet)

```sh
cd sandbox/u18
printf 'hello\n' > a.txt
sha256sum a.txt > SHA256SUMS
cat SHA256SUMS
sha256sum -c SHA256SUMS
printf 'hellp\n' > a.txt
sha256sum -c SHA256SUMS; echo "exit code: $?"
```

One letter changed: how many of the 64 digits do you expect to change? Now the real release:

```sh
R=https://github.com/joergr72idb/retro-workbench/releases/download/v0.1.0
curl -sfLO $R/SHA256SUMS
curl -sfLO $R/retro-workbench-0.1.0.vsix
sha256sum -c SHA256SUMS
cd ../..
```

Why does `R` name the tag `v0.1.0` and not `latest`? (Try `latest` with this `.vsix` name.) What would a person
need to do to swap the `.vsix` for a bad one *without* `sha256sum -c` noticing?
What does that tell you about where a checksum should come from?

## Check questions

1. What's the difference between a branch and a tag? Why must a tag never move once others have it?
2. What does a kit's tag pin, and what does the setup script pin? Why does one tag fix everything?
3. Why does `get-kits.sh` use `sort -V` and a `grep`, and not just the last line of `ls-remote`?
4. Exercise 3: the tag message wasn't quite right. What would you check before trusting a release note?
5. What does a matching SHA-256 prove, and what doesn't it prove?
6. The workbench release was made a second time under the same number. When is that acceptable, and
   what should happen instead after a project is public?

## If you get stuck

`git help tag`, `git help ls-remote`, the "Tags" part of a kit's README (`../development-kit-cpc-and-m4/README.md`),
and `../retro-getting-started/get-kits.sh` (the function that picks the tag). Write down the command
and its output.
