# Unit 23: The workbench as course environment - every button is a command

The Retro Workbench puts code, machines and screens into one VS Code window: Build, Run, Shot,
Verify, the screens side by side, "same text" or "differs" under each one. It looks like magic, but
it isn't. Every button runs a command a kit already has, and each kit's `retrokit.json` says which one.
This unit does a workbench project by hand in the terminal: two machines, one program, a
reference to check against. Then it opens the same folder in the workbench. Afterwards you can use the
workbench as your course environment *and* know what it does when it says "differs". Answers go into
`notes/23.md`.

**When:** after units 1 and 18. You need the C64 and Atari XL kits set up (`tools/prepare.sh --setup`).
Exercise 7 needs VS Code with the workbench (`tools/prepare.sh --workbench`). Everything else runs in a
terminal, in `sandbox/u23`.

## Why use it in a course

- **One window** instead of a terminal per kit: edit `core/main.c`, press Verify, see every machine.
- **A reference to check against:** the workbench keeps a "good" shot per machine and compares every
  new shot with it, the picture pixel by pixel and the text line by line. If the trainer commits
  those good shots into an exercise project, they become an **answer key**: your Verify says whether
  your screen matches.
- **Nothing hidden:** the workbench only calls the kits. Every result can be repeated in a terminal,
  and that's what this unit does first.

## Exercise 1 - what does a button do? (read only)

```sh
python3 -c "import json; [print(f'{k:9} {v}') for k, v in json.load(open('../development-kit-c64-and-fujinet/retrokit.json'))['commands'].items()]"
```

Make a table: workbench button (Refresh, Build, Run, Shot, Stop, Check ports, New project, the
versions under a machine) → the command it runs. What do `{file}`, `{ms}` and `{keys}` become? Run the
same line for `../development-kit-atari-xl-and-fujinet`: which commands are the same, which differ? Why
does that make it easy to add a tenth machine without changing the workbench?

## Exercise 2 - a project by hand

```sh
mkdir -p sandbox/u23 && cd sandbox/u23
P=$PWD/hello
make -s -C ../../../development-kit-c64-and-fujinet new DIR=$P NAME=hello
make -s -C ../../../development-kit-atari-xl-and-fujinet new DIR=$P NAME=hello
find hello -type f | sort
cd hello
make -s -C platforms/c64
```

What did the second `make new` keep, and why? What is shared between the machines, what belongs to
each one? The build stops. Read its message: what does it tell you, and what are the three ways out?
Then:

```sh
mkdir -p devkits
ln -s ../../../../../development-kit-c64-and-fujinet ../../../../../development-kit-atari-xl-and-fujinet devkits/
ls -l devkits
make -s -C platforms/c64 && make -s -C platforms/c64 program
make -s -C platforms/atari-xl && make -s -C platforms/atari-xl program
```

Why five times `../`? (Count from `devkits/` up to the folder where the kits are.)

## Exercise 3 - Shot from the terminal

```sh
make -s -C platforms/c64 shot KEYS='wait 6000ms; type AB'
make -s -C platforms/atari-xl shot KEYS='wait 6000ms; type AB'
cat platforms/c64/build/shot.txt platforms/atari-xl/build/shot.txt | sed '/^ *$/d'
```

Predict the last line of each screen before you run it. Which line differs between the two machines,
and where does that difference come from (`core/main.c` or `platforms/`)?

## Exercise 4 - the project file

The workbench needs one file to know this folder is a project. Write it:

```sh
cat > retroworkbench.json <<'EOF'
{
  "retroworkbench": "0.1",
  "name": "hello",
  "shot": { "ms": 8000, "keys": "wait 6000ms; type AB" },
  "machines": {
    "c64":      { "dir": "platforms/c64",      "build": "make", "program": "platforms/c64/hello.prg" },
    "atari-xl": { "dir": "platforms/atari-xl", "build": "make", "program": "platforms/atari-xl/hello.xex" }
  },
  "compare": { "reference": "c64", "ignore": ["^HELLO FROM THE "] },
  "good": { "dir": "reference", "ignore": ["^\\*+$"] }
}
EOF
python3 -m json.tool retroworkbench.json > /dev/null && echo "valid JSON"
```

For every line: which button or which part of the screen uses it? Look up `compare` and `good` at the top of
`../../../retro-workbench/extension/src/project.js`. Why `\\*` with two backslashes in the file?

## Exercise 5 - a reference as answer key

The trainer keeps today's screens as the reference, in the same form the workbench's **Keep as good**
writes:

```sh
for m in c64 atari-xl; do
  mkdir -p reference/$m
  cp platforms/$m/build/shot.png platforms/$m/build/shot.txt reference/$m/
  printf '{\n  "when": "2026-12-26 trainer"\n}\n' > reference/$m/good.json
done
find reference -type f | sort
```

Now a trainee changes the program and presses different keys:

```sh
sed -i 's/rp_print("ON EVERY MACHINE.\\n\\n");/rp_print("ON EVERY MACHINE.\\n");\n    rp_print("MY FIRST CHANGE.\\n\\n");/' core/main.c
grep -n "FIRST CHANGE" core/main.c
make -s -C platforms/c64 && make -s -C platforms/c64 shot KEYS='wait 6000ms; type ABC'
diff reference/c64/shot.txt platforms/c64/build/shot.txt
```

`diff` shows two changes. Only one of them matters. The workbench compares without trailing blanks and empty
lines, and leaves out lines that match the project's `good.ignore`. The same in the shell:

```sh
clean() { sed 's/ *$//; /^$/d' "$1" | grep -v -E "${2:-^$}"; }
diff <(clean reference/c64/shot.txt '^\*+$') <(clean platforms/c64/build/shot.txt '^\*+$'); echo "exit: $?"
```

What does the workbench's card say now, in your words? Which ignore pattern would be **too wide**? Try
`'MACHINE'` instead of `'^\*+$'` and explain what it would hide.

## Exercise 6 - one program, two machines

```sh
make -s -C platforms/atari-xl && make -s -C platforms/atari-xl shot KEYS='wait 6000ms; type ABC'
diff <(clean platforms/c64/build/shot.txt) <(clean platforms/atari-xl/build/shot.txt)
diff <(clean platforms/c64/build/shot.txt '^HELLO FROM THE ') <(clean platforms/atari-xl/build/shot.txt '^HELLO FROM THE ') && echo same
cd ../../..
```

That is **Compare text screens** with the C64 as reference machine. What does it check that exercise 5
doesn't? Name a bug that the comparison with `reference/` would miss but this one would find. (Think of a
port to a machine that has no reference yet.)

## Exercise 7 - the same in the workbench

`make` found the kits through the links in `devkits/`. The workbench doesn't follow links there, so tell it
where the kits are: the course folder, four levels up from the project (`hello` → `u23` → `sandbox` →
`coaching` → the folder with all repositories).

```sh
mkdir -p sandbox/u23/hello/.vscode
printf '{\n  "retroWorkbench.kitFolders": ["../../../.."]\n}\n' > sandbox/u23/hello/.vscode/settings.json
grep -n "isDirectory" ../retro-workbench/extension/src/kits.js
```

(Why no links? Read the `grep` line: `readdirSync` with `withFileTypes` describes each entry as it is,
and a link is a link, not a folder.) Open `sandbox/u23/hello` in VS Code with the workbench
(`../start-workbench.sh sandbox/u23/hello` if `prepare.sh --workbench` made it, or **File > Open Folder**).
Trust the folder.

1. The **Retro Workbench** view (the robot head on the left): which machines does it show as the
   project's, and which as other kits? Why all nine?
2. **Verify all target machines.** What do the two cards say under "vs good"? Does it match your result from
   exercise 5?
3. Open a machine in the view: which versions does it list? Which command produced them (exercise 1)?
4. **Don't** press **Keep as good** yet. First answer: where would it write (`good.dir`)? What would that do to
   the trainer's answer key? Then press it on one machine and run `find reference -newer retroworkbench.json` in VS Code's
   terminal (it opens in the project folder).

## Check questions

1. Where does the workbench learn which command builds, runs and shoots a machine?
2. Why can a project only build when its kits are next to it, in `devkits/`, or named with `DEV=`?
3. What is the difference between "vs good" and "Compare text screens"?
4. What does an ignore pattern give you, and what can it cost?
5. You want to use the workbench for your own course exercise. Which three files or folders do you commit,
   and which do you keep out of git?
6. The workbench says "same picture; same text". Name one thing that can still be wrong (unit 20).

## If you get stuck

`../retro-workbench/docs/FEATURES.md` (Projects, Build run shot), `../retro-workbench/extension/src/project.js`
(the project file, commented at the top), a kit's `retrokit.json` (`commands`, `template`) and its README
section "A new project: `make new`".
