# Unit 20: Testing in layers - what each kind of test can catch

The Retro Workbench has 114 unit tests that run in 5 seconds, an integration test that drives a real VS
Code through 25 steps, and a test sheet that a person works through on a Mac and on Windows. Each
layer found bugs that the others missed. On the first Mac run, the unit tests found the
`/private/var` path bug (unit 19). The test sheet found what no program saw: a WSL shell that was root,
kits downloaded as ZIPs, and a view that needed a manual Refresh. This unit is about why
you need all the layers, and how to tell a good test from one that only looks good. Answers go into
`notes/20.md`.

**When:** after unit 18 (the newest-tag code is tested here) and unit 1 (`make shot`). Exercise 4 needs
the Atari kit built (`tools/prepare.sh --setup`). The other exercises need only the workbench folder.

## The layers

```
                 /\          a person with a real Mac, a real Windows   few, slow, expensive;
                /  \         (the test sheet, Q1-Q8)                    sees what nobody thought of
               /----\
              /      \       the whole thing, end to end: a real VS Code, real kits,
             /        \      builds and screenshots (itest.sh, make shot + its text)
            /----------\
           /            \    one function at a time, no window, no kits:
          /              \   114 unit tests in 5 seconds (test.sh)        many, fast, cheap
         /----------------\
```

| Layer | In the projects | How long | Catches | Misses |
|---|---|---|---|---|
| **unit** | `../retro-workbench/extension/tools/test.sh` (114 tests) | 5 s | a wrong sort, a bad path, a parser that misreads an error line | whether VS Code really calls the function, whether the kit really builds |
| **integration** | `extension/tools/itest.sh` (24 steps, 25 with `RWB_VSIX=`) | minutes, opens VS Code | the pieces together: kits found, builds, shots, the Problems view, the **installed** `.vsix` | another operating system, a person's mistakes |
| **end to end, per kit** | `make check`, `make shot` + `build/shot.txt`, RGB's `tools/handsfree_test.sh` | seconds to minutes | the program really runs and shows the right text | whether the text is the *right* screen at the right time (exercise 4) |
| **by hand** | `docs/TEST-macos-windows.md` (Q1-Q8 and the steps) | an evening | real machines, real people: a root shell, a ZIP, a confusing message | anything not on the sheet: and it can't run every day |

The rule of thumb: **many fast tests at the bottom, few slow ones at the top.** Each bug should be caught
as low as possible. A bug that only the test evening finds costs an evening.

## What makes a test good

- **It fails when the code is wrong.** A test that never fails tests nothing. The only proof is to break the
  code on purpose and watch the test go red (exercise 2).
- **It checks the result, not just "no crash".** `make shot` returns 0 even when the screen isn't ready
  yet: only the text check notices (exercise 4).
- **It is fast enough to run every time.** The unit tests run before every commit. An integration test runs
  before a release.
- **It touches nothing real.** `itest.sh` starts VS Code with its own settings and extension folders.
  `tools/webtest.py` here works in a temporary copy. Neither ever sees your own VS Code or your notes. (Unit 4:
  a test must never reach the live BBS.)
- **It says what went wrong.** `expected: 'v1.10', actual: 'v1.9'` is a clue. "FAIL" alone is not.

## A unit test, read

From `../retro-workbench/extension/test/unit/getkits.test.js` (the code from unit 18):

```js
test('newestTag: version tags only, numbers compared as numbers', () => {
  const ls = (...t) => t.map((x, i) => `${'a'.repeat(39)}${i}\trefs/tags/${x}`).join('\n');
  assert.strictEqual(g.newestTag(ls('v1.0', 'v1.10', 'v1.9', 'v1.2')), 'v1.10');
  assert.strictEqual(g.newestTag(ls('v1.0', 'v2', 'latest', 'nightly-v3.0', 'v1.5.1')), 'v2');
  assert.strictEqual(g.newestTag(ls('v1.0', 'v1.0.1')), 'v1.0.1');
  assert.strictEqual(g.newestTag(ls('latest', 'release-1')), null);
  assert.strictEqual(g.newestTag(''), null);
});
```

`ls(...)` builds fake `git ls-remote` output: no network, no git, no waiting. Each `assert` is one case:
input, expected output. The cases are chosen to break wrong code: `v1.10` vs `v1.9` (sorting as text),
`latest` and `nightly-v3.0` (not version tags), an empty answer.

## Exercise 1 - run the unit tests

```sh
../retro-workbench/extension/tools/test.sh 2>&1 | tail -8
```

How many tests, how many pass, how long does it take? (`tools/node.sh` uses a `node` if you have one,
else the Node inside VS Code.) Would you wait for this before every commit?

## Exercise 2 - break the code on purpose

Work on a copy, never on the real repository:

```sh
mkdir -p sandbox/u20
cp -r ../retro-workbench/extension sandbox/u20/ext
cd sandbox/u20/ext
sed -i '/v3.0-beta/d' test/unit/getkits.test.js     # the test as it was before 2026-12-26 (exercise 3)
T="tools/node.sh --test --test-name-pattern newestTag test/unit/getkits.test.js"
$T 2>&1 | grep -E "ℹ (pass|fail)"
grep -n "const key = \|return (y\[i\]" src/getkits.js
```

**Mutation A:** take out the conversion to numbers, so the parts stay text:

```sh
sed -i "s/split('.').map(Number)/split('.')/" src/getkits.js
$T 2>&1 | grep -E "ℹ (pass|fail)|expected|actual"
cp ../../../../retro-workbench/extension/src/getkits.js src/
```

**Mutation B:** compare the parts as text instead of subtracting them:

```sh
sed -i "s/return (y\[i\] || 0) - (x\[i\] || 0);/return String(y[i] || 0) < String(x[i] || 0) ? -1 : 1;/" src/getkits.js
$T 2>&1 | grep -E "ℹ (pass|fail)|expected|actual"
cp ../../../../retro-workbench/extension/src/getkits.js src/
```

**Mutation C:** drop the `$` at the end of the regular expression (line 48), so a tag only has to
*start* like a version:

```sh
sed -i 's/(v\\d+(?:\\.\\d+)\*)\$\//(v\\d+(?:\\.\\d+)*)\//' src/getkits.js
grep -n 'refs\\/tags' src/getkits.js
$T 2>&1 | grep -E "ℹ (pass|fail)"
```

Predict each result before you run it. One mutation is caught. Two *survive*, for different reasons. For
A: what does JavaScript do with `'10' - '9'`? Is A really a bug, then? For C: which tag name would now
count that shouldn't? Leave C in place for exercise 3.

## Exercise 3 - close the gap

Mutation C survived because no test has a tag like `v3.0-beta`. Write one, in the copy:

```sh
cat > test/unit/mine.test.js <<'EOF'
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const g = require('../../src/getkits');

const ls = (...t) => t.map((x, i) => `${'a'.repeat(39)}${i}\trefs/tags/${x}`).join('\n');

test('newestTag: a beta is not a version tag', () => {
  assert.strictEqual(g.newestTag(ls('v1.0', 'v3.0-beta')), 'v1.0');
});
EOF
tools/node.sh --test test/unit/mine.test.js 2>&1 | grep -E "ℹ (pass|fail)|expected|actual"
cp ../../../../retro-workbench/extension/src/getkits.js src/
tools/node.sh --test test/unit/mine.test.js 2>&1 | grep -E "ℹ (pass|fail)"
cd ../../..
grep -n "v3.0-beta" ../retro-workbench/extension/test/unit/getkits.test.js
```

The new test must fail on the mutant and pass on the real code. Only then does it prove anything. Why
both? Add one more case of your own that would catch another wrong version of `newestTag`.

This gap was real: it turned up while this unit was written, and the workbench got the same kind of test
(commit `8ad88fa`, the line exercise 2 removed from your copy). The last `grep` shows it. Compare it with
yours: what does its third tag add?

## Exercise 4 - a screenshot as a test

```sh
K=../development-kit-atari-xl-and-fujinet
make -s -C $K ports
make -s -C $K shot > /dev/null 2>&1; echo "make: exit $?"
grep -q "Hello from cc65" $K/build/shot.txt && echo PASS || echo FAIL
make -s -C $K shot SHOT_MS=500 > /dev/null 2>&1; echo "make: exit $?"
grep -q "Hello from cc65" $K/build/shot.txt && echo PASS || echo FAIL
make -s -C $K shot > /dev/null 2>&1
```

(`make ports` first, as in unit 4: it refuses if something holds the kit's ports.) Predict all four lines.
What does `make`'s exit code say after the 500 ms shot, and what does the text check say? What would a test
that only checked the exit code have reported? And what would `grep -q "READY"` prove, or `grep -q ""`?

## Exercise 5 - what only a person sees (read only)

Read the quick-way table (Q1-Q8) in `../retro-workbench/docs/TEST-macos-windows.md`. Then these
findings from the real test runs in December 2026:

1. On the first Mac run, the new-project code computed `../../private/var/...` (unit 19).
2. A WSL shell was root without anyone typing `sudo` (unit 17).
3. The kits had been downloaded as ZIP files, not cloned: no tags, folders named `...-main`.
4. After the kits were pulled again, the workbench view showed none until **Refresh** was clicked.
5. The package must not contain the test files. Only the installed `.vsix` shows it (`itest.sh` with
   `RWB_VSIX=` checks "tests were packed").
6. The setups were run with `sudo` (seen in the WSL shell history): the guide hadn't said not to.

For each: which layer caught it, or could have? Which ones could a program never find, and why? For
number 4: write one sentence for a test that would catch it in the future, and say in which layer it
belongs.

## Check questions

1. Why many unit tests and few test evenings, and not the other way round?
2. Mutation A survived. Was the test bad, or was A not a bug? How can you tell the two apart?
3. Why must a new test fail on broken code before you trust it?
4. `make shot` returned 0, but the screen was wrong. What does that tell you about using exit codes as tests?
5. Why do `itest.sh` and `webtest.py` use their own settings or a temporary copy, never your real ones?
6. Name one bug from this course that only a person could have found.

## If you get stuck

`../retro-workbench/extension/test/unit/` (every unit test, one file per module), the header of
`extension/tools/itest.sh`, the "Results so far" part of `docs/TEST-macos-windows.md`, and
`tools/webtest.py` in this course. Write down the command, the prediction and the output.
