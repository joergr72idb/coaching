# Unit 34: Never trust the client - a high score list and its cheats

*Solder Bugs* keeps one high score list for nine machines. Every machine sends its score with a single line of text. So can you, without playing. In
this unit you cheat first, then you become the doorkeeper. You find out which rules help, which ones hit honest players, and why no rule at the door
can tell a true score from a false one. Answers go into `notes/34.md`.

**When:** after B6 (HTTP by hand) and unit 7 (the Quest protocol). You need the folders `../solder-bugs` and, for exercise 5, the Atari kit, built.
Everything runs on your own PC, in a copy. Stay in the course folder for all commands.

**The rule for this unit:** you attack **your own copy**, on `127.0.0.1`, and nothing else. The same commands against somebody else's server can be a crime, for example
if they delete data there or disrupt the service. "Just to try" is no excuse, and an open door is no permission. If you find an open door somewhere, tell its owner.

## Exercise 1 - a score without a game

Start a copy of the server that only your own PC can reach, and let three honest players send their scores:

```sh
mkdir -p sandbox/u34; rm -f sandbox/u34/*.json
cp ../solder-bugs/server/scores.py sandbox/u34/
python3 sandbox/u34/scores.py --bind 127.0.0.1 --port 18034 --file sandbox/u34/first.json &
sleep 1
S=http://127.0.0.1:18034
curl -s "$S/add?n=ANN&s=420&m=c64"
curl -s "$S/add?n=BEN&s=380&m=atari-xl"
curl -s "$S/add?n=CEM&s=510&m=cpc"
```

`127.0.0.1` in the first line of the server: who can reach it? Who could if `--bind` were missing? Now you, in one line:

```sh
curl -s "$S/add?n=EVE&s=999999&m=c64"
```

1. How long did the honest players work for their points, and how long did you?
2. The list says that EVE played on a C64. How does the server know?
3. The README of Solder Bugs says about the server: "there is no password, and anybody who reaches the port can send any score." Is it a fault, then? For whom would it be one?

## Exercise 2 - what the server does check

It isn't careless. **Predict** for each line: in or out?

```sh
for q in "n=EVELYN&s=100&m=c64" "n=EVE&s=-5&m=c64" "n=EVE&s=1000000&m=c64" "n=EVE&s=123&m=toaster" "n=EVE&s=100&m=%3Cu%3Eoops%3C/u%3E"
do printf '%-40s ' "$q"; curl -s "$S/add?$q" | head -1; done
```

Find the lines in `sandbox/u34/scores.py` that decide this. Then finish the sentence: "The server checks whether a score is ..., but not whether it is ...".

## Exercise 3 - be the doorkeeper

This puts your own function in front of the server. At first it lets everybody in:

```sh
kill %1
cat > sandbox/u34/guard.py <<'END'
"""The score server with a doorkeeper. You write refuse(); everything else stays."""
import time
from urllib.parse import parse_qs, urlsplit
import scores

def refuse(name, score, machine, caller):
    """a reason to turn this score away, or None to let it in"""
    return None

class Guard(scores.Handler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/add":
            q = parse_qs(url.query)
            name, score, machine = (q.get(k, [""])[0] for k in "nsm")
            why = refuse(name, int(score), machine, self.client_address[0]) if score.isdigit() else None
            if why:
                return self.answer(400, "text/plain", "REFUSED: " + why + "\n")
        super().do_GET()

scores.Handler = Guard
scores.main()
END
```

And these are the visitors, two honest ones first:

```sh
cat > sandbox/u34/attacks.py <<'END'
"""Honest players and cheats knock at the door. Who gets in?"""
import urllib.error, urllib.request

def send(query):
    try:
        with urllib.request.urlopen("http://127.0.0.1:18034/add?" + query, timeout=5) as r:
            return r.read().decode().split("\n")[0]
    except urllib.error.HTTPError as e:
        return e.read().decode().strip()

for who, query in [
        ("honest: Ann on the C64", "n=ANN&s=420&m=c64"),
        ("honest: Ben, right after her", "n=BEN&s=380&m=atari-xl"),
        ("cheat: a number with a 9 at the end", "n=EVE&s=999999&m=c64"),
        ("cheat: a toaster", "n=EVE&s=500&m=toaster"),
        ("cheat: huge, but a multiple of ten", "n=EVE&s=999990&m=c64"),
        ("cheat: modest", "n=EVE&s=2150&m=c64")]:
    print("%-38s %s" % (who, send(query)))
got = sum(send("n=BOT&s=%d0&m=pc" % (900 + i)).startswith("PLACE") for i in range(200))
print("%-38s %d of 200 got in" % ("cheat: a robot with 200 scores", got))
END
rm -f sandbox/u34/guard.json
python3 sandbox/u34/guard.py --bind 127.0.0.1 --port 18034 --file sandbox/u34/guard.json > sandbox/u34/guard.log &
sleep 1
python3 sandbox/u34/attacks.py
```

Now write rules into `refuse()`. After each one: stop the server (`kill %1`), start both again with the last four lines above.

1. Every bug is worth 10 points. (`number(0, 6, score)` and the comment `in tens` in `../solder-bugs/core/main.c`.) Who can't come in any more?
2. There are nine machines: `atari-xl c64 apple2 cpc zx-spectrum atari-st ql pc amiga`.
3. A highest score that you believe. Which number do you take, and how do you justify it to somebody who is really good?
4. Who still gets in? Why can't any rule of this kind stop that one?

## Exercise 4 - the robot

The robot sent 200 scores, and all of them came in. Look at `KEEP` in `sandbox/u34/scores.py`: how many scores are kept? **Predict** what a robot with 1000 good scores does to Ann, Ben and Cem.
Then try it (a server without your doorkeeper, with a list of its own):

```sh
rm -f sandbox/u34/flood.json
python3 sandbox/u34/scores.py --bind 127.0.0.1 --port 18035 --file sandbox/u34/flood.json > sandbox/u34/flood.log &
sleep 1
F=http://127.0.0.1:18035
for q in "n=ANN&s=420&m=c64" "n=BEN&s=380&m=atari-xl" "n=CEM&s=510&m=cpc"; do curl -s "$F/add?$q" | head -1; done
for i in $(seq 1000); do echo "url = \"$F/add?n=BOT&s=$((9000 + i))0&m=pc\""; done | curl -s -K - > /dev/null
curl -s $F/top
python3 -c "import json; l = json.load(open('sandbox/u34/flood.json')); print(len(l), 'scores,', sum(e['name'] != 'BOT' for e in l), 'of them honest')"
kill %%
```

1. Where are the honest players now? Can you get them back?
2. Write a rule against it into `refuse()`: one score per caller in 20 seconds. `caller` is the address, `time.time()` the clock; a dictionary remembers who came when. Run the visitors again.
3. Look at Ben. What happened to him? Think of a class behind **one** router, or of this course room.
4. You can't have both at once. What would you choose for a school, what for the whole internet?

`jobs` shows which servers are still running; `kill $(jobs -p)` ends them all.

## Exercise 5 - a secret inside the game?

An idea that everybody has: the game adds a secret password to its score, and the server only accepts scores with the password. Look at what an outsider finds in a finished game first:

```sh
mkdir -p sandbox/u34/game
cp -r ../solder-bugs/core ../solder-bugs/platforms ../solder-bugs/scores.mk sandbox/u34/game/
make -s -C sandbox/u34/game/platforms/atari-xl DEV="$(cd ../development-kit-atari-xl-and-fujinet && pwd)" SCORES=127.0.0.1:18034
strings sandbox/u34/game/platforms/atari-xl/bugs.xex | grep -i -E "tcp|add"
```

1. What can you read? You didn't need the source for it.
2. Where would the password be? Who can read it, if a million people have the program?
3. Better: the game doesn't send the secret, but a check value calculated from secret and score. What does somebody do who has the program and a debugger? (Unit 29!)
4. And what does somebody do who simply records an honest message and sends it again?

## Exercise 6 - two walls

The list is also a web page. What if somebody's "machine" is a piece of HTML? Two places in the server prevent that. Tear them down in copies, one after the other:

```sh
sed 's/\[A-Za-z0-9-\]{1,12}/.{1,40}/' sandbox/u34/scores.py > sandbox/u34/wall1.py
sed 's/html.escape(\([^)]*\))/\1/g' sandbox/u34/wall1.py > sandbox/u34/wall2.py
for w in 1 2; do
    python3 sandbox/u34/wall$w.py --bind 127.0.0.1 --port 1804$w --file sandbox/u34/wall$w.json > sandbox/u34/wall$w.log &
    sleep 1
    curl -s "http://127.0.0.1:1804$w/add?n=EVE&s=100&m=%3Cu%3Eoops%3C/u%3E" | head -1
    curl -s http://127.0.0.1:1804$w/ | grep -o "EVE.*"
done
```

1. Which wall holds in the first copy? Open <http://127.0.0.1:18041> and <http://127.0.0.1:18042> in the browser. What is different? (Then `kill $(jobs -p)`.)
2. `<u>` only underlines. What could stand there instead, and in *whose* browser would it run?
3. The first wall alone would be enough, and so would the second. Why build both?

## Exercise 7 - who is the referee?

In Quest of the Four a client can't cheat like this. It doesn't send "I have won", it sends "I pressed this key". The server knows the map and the rules and works out the rest. Read
decision 13 in `../quest-of-the-four/docs/protocol.md` (the row with "in the player's viewport").

1. Sort: *who may move where*, *how the figure looks*, *how many points*, *which sound*. What belongs to the server, what may the client decide?
2. What could a modified Quest client have seen before decision 13? Did the player have to send anything false for it?
3. How could Solder Bugs become honest? What would it have to send instead of the score, and what would the server have to be able to do? What would that cost?
4. And what is left even then? (A robot that plays very well.)
5. Your decision, in three sentences for the README: for whom is the list as it is good enough, and from when on isn't it?

## Check questions

1. "Valid" and "true": explain the difference with a score.
2. Why does a check in the game (the client) not protect the server?
3. Name a rule that hits honest players, too. How do you weigh that?
4. Why is a secret in a program that you give away not a secret?
5. A web shop gets the price from the browser. What do you do with your next hour?

## If you get stuck

B6 for HTTP, unit 7 for who decides what. `Address already in use`: an old server is still running, `kill $(jobs -p)`. A changed rule has no effect? The server has to be
started again.
