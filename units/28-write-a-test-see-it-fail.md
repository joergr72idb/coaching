# Unit 28: Write a test, see it fail, fix it

After every change you start the program, press a few keys and look: does it still work? On one machine that's boring.
On nine machines nobody does it. Since version 0.1.7 the Retro Workbench presses the keys for you: a **test** in the
project file says which keys, and which text has to be on the screen then. Writing one takes a minute. Writing a *good*
one is the subject of this unit: you write the test first, watch it fail, repair the program, and learn to distrust
green as much as red. Answers go into `notes/28.md`.

**When:** after B4 (two's complement), unit 20 (what makes a test good) and unit 23 (the project file). You need the C64
kit (v1.7 or newer), the ZX Spectrum kit (v1.8 or newer) and the Atari ST kit (v1.7 or newer) set up, and
`../retro-workbench`. Exercise 8 needs VS Code with the workbench 0.1.7 or newer (`tools/prepare.sh --workbench` fetches the
newest). Stay in the course folder for all commands, and in **one** terminal: later exercises use `P`, `t` and `add`.

## What a test looks like

```json
{ "name": "counts a treasure", "keys": "type A", "ms": 1500, "expect": ["SCORE 10000"], "not": ["ERROR"] }
```

- `keys`: what is pressed once the program is up. Without `keys` the test only looks at the first screen.
- `ms`: how long the program gets to answer (1500 if you leave it out).
- `expect`: texts that all have to be on the screen. `not`: texts that must not be there. `"/.../"` is a regular expression.
- `machines`: only these machines. Without it, all of them.

Upper and lower case count the same, and every run of spaces and line ends counts as *one* space. **Red** means
failed, **green** means passed.

## Exercise 1 - two green tests

```sh
P=$PWD/sandbox/u28/treasure
mkdir -p $P/devkits
for k in c64-and-fujinet zx-spectrum-and-spectranet atari-st-and-sting; do ln -sfn ../../../../../development-kit-$k $P/devkits/; done
for k in $P/devkits/*; do make -s -C $k new DIR=$P NAME=treasure > /dev/null; done
cat > $P/core/main.c <<'END'
/* Every key finds a treasure: 10000 points. */
#include "retro_platform.h"

int score;

void print_number(long n)
{
    static char text[12];
    unsigned char i = 11;

    if (n < 0) {
        rp_print("-");
        n = -n;
    }
    do {
        text[--i] = '0' + (char)(n % 10);
        n /= 10;
    } while (n);
    rp_print(text + i);
}

void found(void)
{
    score += 10000;
}

int main(void)
{
    rp_init();
    rp_clear();
    rp_print("TREASURE HUNT\nPRESS KEYS\n");
    score = 0;
    while (rp_wait_key() != RP_KEY_ENTER) {
        found();
        rp_print("SCORE ");
        print_number(score);
        rp_print("\n");
    }
    rp_exit();
    return 0;
}
END
cat > $P/retroworkbench.json <<'END'
{
  "retroworkbench": "0.1",
  "name": "Treasure",
  "machines": {
    "zx-spectrum": { "dir": "platforms/zx-spectrum", "build": "make", "program": "platforms/zx-spectrum/treasure.tap" },
    "c64":         { "dir": "platforms/c64",         "build": "make", "program": "platforms/c64/treasure.prg" },
    "atari-st":    { "dir": "platforms/atari-st",    "build": "make", "program": "platforms/atari-st/build/TREASURE.TOS" }
  },
  "tests": [
    { "name": "says what to do", "expect": ["PRESS KEYS"] },
    { "name": "counts a treasure", "keys": "type A", "expect": ["SCORE 10000"] }
  ]
}
END
t() { ../retro-workbench/extension/tools/node.sh tools/project_tests.js $P "$@"; }
t
```

`t` builds the program for all three machines and runs the tests, with the workbench's own code, but in the terminal.
`t c64` does it for one machine. A round takes half a minute now, and over a minute with all five tests.

All green. Write down what these two tests *prove*, and three things they don't.

## Exercise 2 - the test first

The rules of the game say: **after four treasures the score is 40000.** Don't look for a bug in the program. Turn the rule
into a test, on paper: name, keys, expect. Then compare with this one, and put it into the project file:

```sh
add() { sed -i "s|^  \"tests\": \[\$|&\n    $1,|" $P/retroworkbench.json; }
add '{ "name": "four treasures", "keys": "type ABCD", "expect": ["SCORE 40000"] }'
t
```

Before you press RETURN: what do you expect on each machine? Then read the red ones: what was missing, and what was on the
screen instead? The program is the same file on all three machines, and one of them is green. Which one, and
why? (B4: what is the largest number in 16 bits with a sign? How many bits does an `int` have on each machine?)

## Exercise 3 - make it green, with as little as possible

```sh
sed -i 's/^int score;/unsigned int score;/' $P/core/main.c
t
```

One word. Why is that enough for 40000? Up to which number of treasures is it enough on the C64, and what comes after that? Why do
the *old* tests run again too, although nobody touched them?

## Exercise 4 - a test that is green too early

A new rule: **the score stops at 60000. More treasures don't change it.** The program knows nothing about this rule yet. So a
test for it has to be red:

```sh
add '{ "name": "stops at 60000", "keys": "type ABCDEFGH", "expect": ["SCORE 60000"] }'
t
```

Eight keys, and green everywhere. What does that say about the test? Write down all eight lines the
C64 must have on its screen now, and find the one that fooled the test.

What does the screen look like when the rule *is* kept? Say it so that only the right program can do it:

```sh
sed -i 's|"expect": \["SCORE 60000"\]|"expect": ["/SCORE 60000 SCORE 60000 SCORE 60000/"]|' $P/retroworkbench.json
t
```

Red on all three, for the right reason. Compare the last two lines of the C64 and the ST: where does the 4464 come from?
Somebody suggests `"not": ["SCORE 70000"]` instead. On which machines would that test have been green, without the rule in the program?

## Exercise 5 - half a fix

```sh
sed -i 's/^    score += 10000;/&\n    if (score > 60000u)\n        score = 60000u;/' $P/core/main.c
sed -n '/^void found/,/^}/p' $P/core/main.c
t
```

Read it aloud: "add 10000; if that's more than 60000, make it 60000". It sounds right, and the ST agrees. Play the seventh
treasure on paper for the C64: what is in `score` at the moment of the `if`? Then change the order:

```sh
sed -i '/^    score += 10000;/,/score = 60000u;/c\    if (score < 60000u)\n        score += 10000;' $P/core/main.c
sed -n '/^void found/,/^}/p' $P/core/main.c
t
```

If you had only the ST on your desk, when would you have found out about the first version, and from whom?

## Exercise 6 - who watches the tests?

Everything is green. Would the tests notice if somebody broke the program tomorrow? Break it yourself (unit 20: mutations), four
times. The Spectrum is enough for that:

```sh
cp $P/core/main.c $P/good.c
try() { echo "== $1"; sed -i "$1" $P/core/main.c; cmp -s $P/core/main.c $P/good.c && echo "nothing changed"; t zx-spectrum | grep '^zx'; cp $P/good.c $P/core/main.c; }
try 's/^unsigned int score;/int score;/'
try 's/score < 60000u/score <= 60000u/'
try 's/    score = 0;/    score = 10000;/'
try 's/!= RP_KEY_ENTER/!= 0/'
```

Predict before each run: which tests turn red? Make a table, tests across, broken programs down. In the third one, "four treasures"
stays green although every score is wrong: why? And which broken program does nobody notice?

The missing test: ENTER ends the game, so a key after it finds nothing any more.

```sh
add '{ "name": "ENTER ends the game", "keys": "type A; key RETURN; type B", "expect": ["SCORE 10000"], "not": ["SCORE 20000"] }'
try 's/!= RP_KEY_ENTER/!= 0/'
t
```

Now the broken program is caught. But the right program is red on the ST. Look at its screen: where is the ST? Who is
wrong here, the program or the test? Two ways out:

1. leave out `expect` and keep only `not`. Try it in your head with a program that crashes at the start and shows nothing at all.
2. run this test only where the last screen stays:

```sh
sed -i '/ENTER ends the game/s/"keys"/"machines": ["zx-spectrum", "c64"], "keys"/' $P/retroworkbench.json
t
```

What do you lose with the second one? Write that down as one honest sentence for the project's README.

## Exercise 7 - red, and the program is right

A test can be red because the program is wrong, because the test is wrong, or because the *tool* is wrong. In this copy of the game
digging takes two seconds, on purpose:

```sh
Q=$PWD/sandbox/u28/slow
rm -rf $Q; cp -r $P $Q
sed -i '/ENTER ends\|stops at\|says what/d' $Q/retroworkbench.json
sed -i 's/^        found();/        dig();\n&/; s/^int main(void)/\/* Digging takes two seconds. *\/\nvoid dig(void)\n{\n    unsigned int start = rp_clock();\n\n    while ((unsigned int)(rp_clock() - start) < 2 * RP_HZ)\n        ;\n}\n\n&/' $Q/core/main.c
slow() { ../retro-workbench/extension/tools/node.sh tools/project_tests.js $Q "$@"; }
slow
```

How much time does a test without `ms` give the program, and how much does four times digging need? One test may even be green on some
machines: the emulators don't look at exactly the same moment. Would you rely on that? Give both tests enough time:

```sh
sed -i 's/"keys": "type A",/"keys": "type A", "ms": 4000,/; s/"keys": "type ABCD",/"keys": "type ABCD", "ms": 10000,/' $Q/retroworkbench.json
slow
```

One machine is still red, and more time won't help it: try `"ms": 20000` if you like. Where do the keys go that you
type while the program is digging? (The C64 and the ST have something the Spectrum doesn't.) So is *this* red the test's
fault, or does it tell you something about the game?

A real case, from the day before this unit was written. The final test before the workbench's release 0.1.7 was red: on the C64
the screen said `LOADING` instead of the program's text. Program right, test right. Run again, it would probably have been
green. Instead the release waited. The C64 kit's `make shot` had counted time by the *computer's* clock, and on a busy computer the
picture came before the C64 had finished loading. Since `v1.7` the kit counts the C64's own time. What would have happened with "run it
again until it's green"?

## Exercise 8 - the same in the workbench

Open `sandbox/u28/treasure` in VS Code with the workbench and trust the folder.

1. **Verify**. Where do the results of the tests appear on each machine's card?
2. Put the half fix from exercise 5 back into `core/main.c` by hand, save, and **Verify** again. Read the red cards. Which machine
   leaves you in the dark this time?
3. Open the **Problems** view and click the entry of the failed test. Where does it take you, and why there and not into
   `main.c`?
4. Repair the program and Verify until all is green. Then add a test of your own for a rule *you* make up. See it red first.
5. **Run the tests** in a machine's menu does less than Verify. What does it leave out, and when is that useful, when dangerous?

## Check questions

1. Why should you see a new test fail once before you trust it?
2. "SCORE 60000" was on the screen, and the rule was still broken. What is the general lesson for `expect`?
3. Why is a test with only `not` weak?
4. The half fix was right on the ST and wrong on the C64. What exactly is different?
5. A test is red. Name the three possible culprits, and one question that tells them apart.
6. What's wrong with running a red test again until it's green?
7. The screen's text is all these tests can see. Name two bugs in a game that they'll never find.

## If you get stuck

`../retro-workbench/extension/README.md` (search for `tests`), the comment at the top of `../retro-workbench/extension/src/tests.js`
(how a test is run), and `tools/project_tests.js` here (the `t` command). "The name is there twice" means `add` ran
twice: take one of the two lines out of `retroworkbench.json`.
