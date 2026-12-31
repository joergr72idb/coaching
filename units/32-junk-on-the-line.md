# Unit 32: Junk on the line - measure before you repair

A self-built FujiNet hangs on the serial port of an old laptop. Half of all answers fail. A loose wire? A missing ground? Too
fast? Every one of these sounds right, and every one is wrong. In this unit you follow a real fault from the first guess to
the repair, and on the way you meet a repair that made everything look perfect and quietly delivered wrong data. Answers go
into `notes/32.md`.

**When:** after unit 26 (SLIP and serial lines) and B3 (hex). You need the folder `../poorman-fujinet-rs232`
(`tools/prepare.sh` fetches it) for two photos, and Python. No hardware. Stay in the course folder for all commands.

## What happened

On 30 December 2026 an IBM ThinkPad 390E ran its first disk drive over the [self-built FujiNet](https://github.com/joergr72idb/poorman-fujinet-rs232)
from [unit 33](33-four-wires.md). The driver loaded and set the clock. Then `DIR C:` showed parts of a listing, then errors. The FujiNet's own log
showed a **correct answer to every command**, and the driver asking again and again. Only 4 of 20 disk blocks were right at the
first try.

## Exercise 1 - bets first

Five suspects. For each one: how likely is it (your bet, in percent), and **what would you see** if it were guilty? A suspect without a
"then I would see ..." can't be tested.

| Suspect | My bet | Then I would see ... |
|---|---|---|
| a) a loose wire or a missing ground | | |
| b) the line is too fast for the PC, bytes get lost | | |
| c) noise from outside, a power supply for example | | |
| d) the FujiNet sends wrong answers | | |
| e) the driver on the PC | | |

One of them you can cross out now, with what is written above. Which one?

## Exercise 2 - read the measurement

A small DOS program, `FNLINE`, then talked to the FujiNet **without the driver** and showed the raw bytes. Look at the two photos of the screen:

```sh
ls ../poorman-fujinet-rs232/docs/images/fnline-first.jpg ../poorman-fujinet-rs232/docs/images/fnline-second.jpg
```

First photo: 5 seconds of silence brought 0 stray bytes. 123 of 140 answers were "wrong", but look at *how*: `17 of 12 bytes`. Second photo: the
same test, now counting two things separately.

1. Lost bytes would make an answer shorter. What do you see instead?
2. Where are the extra bytes: before, inside or behind the right answer? (A right answer starts and ends with `C0`, as in unit 26.)
3. How many answers of the second run are damaged *inside*?
4. Back to your table: what does each number do to each suspect? Cross out, or write "less likely".

The extra bytes come while the PC is sending. So they were taken to be a garbled echo of its own command. **Where** in the laptop or the module this echo
arises is still not known today. The repair didn't have to wait for that. Why not?

## Exercise 3 - the fault in a program

You don't need the laptop to go on. This program is the line: it sends the junk, and the answer comes after a delay you choose. Time is only
counted, not waited for, so 15 seconds pass at once.

```sh
mkdir -p sandbox/u32
cat > sandbox/u32/line.py <<'END'
"""A serial line with a FujiNet at the other end, in virtual time (milliseconds): nothing waits for real."""
import random, sys

END, SIZE, BYTE = 0xC0, 32, 0.5             # end mark, bytes in an answer, one byte at 19200 baud in ms

def answer_for(n):                          # 1 byte checksum, 31 bytes of data
    data = b"block %3d of the weather map...." % n
    return bytes([sum(data[:31]) % 191]) + data[:31]

def sum_ok(a):
    return len(a) == SIZE and a[0] == sum(a[1:]) % 191

class Line:
    def __init__(self, delay):
        self.rnd, self.delay = random.Random(32), delay
        self.now, self.coming, self.busy = 0, [], 0

    def ask(self, n):
        """send "block n, please"; the PC's own port hears garbage meanwhile, the answer comes after `delay`"""
        for i in range(self.rnd.choice([0, 1, 2, 3, 5, 8])):
            self.coming.append((self.now + i * BYTE, self.rnd.randrange(0x20, 0x80)))
        self.now += 12 * BYTE
        t = max(self.now + self.delay, self.busy)
        for b in bytes([END]) + answer_for(n) + bytes([END]):
            self.coming.append((t, b))
            t += BYTE
        self.busy = t
        self.coming.sort(key=lambda x: x[0])

    def get(self, wait):
        """the next byte, or None if none comes within `wait` ms"""
        if self.coming and self.coming[0][0] <= self.now + wait:
            t, b = self.coming.pop(0)
            self.now = max(self.now, t)
            return b
        self.now += wait
        return None

def test(read_block):
    print("answers after   blocks   asked again   given up   WRONG, and nobody noticed")
    for delay in [float(d) for d in sys.argv[1:]] or [5]:
        line, again, lost, wrong = Line(delay), 0, 0, 0
        for n in range(120):
            data, tries = read_block(line, n)
            again += tries
            if data is None:
                lost += 1
            elif data != answer_for(n)[1:]:
                wrong += 1
        print("%8d ms %9d %13d %10d %8d" % (delay, 120, again, lost, wrong))
END
```

And this reads the answers. It makes the same two mistakes as the real driver, in a few lines of Python:

```sh
cat > sandbox/u32/reader.py <<'END'
"""Reads blocks from the FujiNet. This is the part you repair."""
from line import END, SIZE, sum_ok, test

FIRST, GAP = 15000, 100                     # patience in ms: for the first byte, for each byte after it

def read_answer(line):
    b = line.get(FIRST)
    while b != END:                         # skip everything before the answer
        if b is None:
            return None
        b = line.get(GAP)
    answer = []
    while len(answer) < SIZE:
        b = line.get(GAP)
        if b is None:
            return None
        if b == END and answer:             # too short
            return None
        if b != END:                        # (two ENDs in a row are allowed)
            answer.append(b)
    return bytes(answer)                    # full

def read_block(line, n):
    for tries in range(6):
        line.ask(n)
        answer = read_answer(line)
        if answer and sum_ok(answer):
            return answer[1:], tries
        while line.get(GAP) is not None:    # bad answer: drop the rest of it, then ask again
            pass
    return None, tries

if __name__ == "__main__":
    test(read_block)
END
python3 sandbox/u32/reader.py
```

"Asked again" are the repeats: the reader got a bad answer and noticed it. Now find the first mistake **on paper**. The line brings, for two questions in a row,
with junk `2F 41` before the second answer:

```
C0 [32 bytes, block 0] C0        2F 41 C0 [32 bytes, block 1] C0
```

1. Follow `read_answer` byte by byte. After which byte does it return block 0? Which byte is still waiting?
2. What does the second call take for the start of its answer? What does it do at the next `C0`?
3. Some questions work at the first try all the same. When?

## Exercise 4 - the first repair

Repair it: **one line** in `read_answer`, right before the last `return`. Then run the test again.

```sh
python3 sandbox/u32/reader.py
```

Your goal: 0, 0, 0. Got it? Then write down honestly: would you hand this over now?

## Exercise 5 - the slow answer

A disk block doesn't always come after 5 milliseconds. If the FujiNet has to fetch it from the internet, it takes longer. **Predict** what your repaired reader does then,
and run it with 250 ms:

```sh
python3 sandbox/u32/reader.py 250
```

1. Look at the last column. These blocks have a correct checksum and the right length. What is wrong with them?
2. Draw a time line: at 0 ms the PC asks for block 7 and junk arrives; when does the reader lose its patience (`GAP`)? What does it do then? When do the
   answers arrive, and how many?
3. Who picks up the last one, and what does it take it for?
4. The unrepaired reader shows 0 in the last column at 250 ms. Is it better, then? Try 400.

That is the real story, too: a first, incomplete version of the driver's repair gave **39 wrong blocks out of 120, without an error message**, when the answers
came 250 ms late. (The real driver is C and assembler; this program is a model of it, so the numbers differ.) An error you see costs time.
What does an error cost that nobody sees, on a disk drive?

## Exercise 6 - the second repair, and a test worth its name

The second mistake is in `read_answer` as well: a junk byte counts as the beginning of the answer, and from there on the reader has only 100 ms of patience. Change one word.
Then test with many delays:

```sh
python3 sandbox/u32/reader.py 5 50 120 250 400 1000
```

1. All zeros now? If not, compare with exercise 5, question 2.
2. Take the *first* repair out again and keep the second. What does the table say? Put it back.
3. Which delays would have been enough to find the half repair? Which would never have found it?
4. Finish the sentence for your notes: "A test only shows that ..."

## Exercise 7 - so that it can't happen again

Both repairs make mix-ups rare. The answer itself still doesn't say **which** question it belongs to.

1. What would you add to the question and the answer, so that the reader can recognise a late one?
2. In this model the block's text happens to contain its number. Take out the second repair, and let `read_block` also check
   `answer[1:10] == b"block %3d" % n`. Run the test from exercise 6. What is gone, what isn't?
3. Which of the protocols you know number their messages? (B6, unit 7)

Then put the second repair back.

## Check questions

1. "Bytes are missing" and "there are too many bytes": why was this difference worth more than any guess?
2. Why was the FujiNet's log not enough to find the fault?
3. What is worse, 168 repeats or 14 wrong blocks? Why?
4. A colleague says: "I changed it, and now all tests are green." What do you ask?
5. The cause of the echo is unknown. Is the fault repaired? What do you write into the documentation?

## If you get stuck

Unit 26 for frames and `C0`. Exercise 3: move a pencil along the bytes. Exercise 5: put `print(line.now, ...)` into `read_answer`.
The whole story with all numbers: `../poorman-fujinet-rs232/docs/the-problem.md` - after exercise 6.
