# Unit 8: NEON GRID - a game server that keeps time and plays fair

NEON GRID is the light-cycle duel in the browser: two players, a 120×80 grid, and every cell a
cycle passes becomes a wall. The browser only draws and sends turns; the **server** decides
everything. This unit looks at three things a game server must get right: moving both players
fairly, keeping a steady speed, and keeping passwords safe. Answers go into `notes/08.md`.

Code: `../neon-grid/server/server.py` (one file, ~780 lines, lots of comments),
`../neon-grid/public/game.js` (the browser side), `../neon-grid/tests/smoke_test.py`.

## The idea: the server owns the game

```
browser A                        server (Python, aiohttp)                     browser B
  key "up" --WebSocket-->  turn(0, "up"): queue it
                           every tick:
                             step(): move both cycles, check crashes
                             broadcast {"type":"tick", "heads":[...], "crashed":[...]}
  draws the heads  <------------------------------------------------------>  draws the heads
```

If each browser decided for itself, two players could see two different games - and a modified
browser could cheat. So the browsers are only screens and keyboards.

## Exercise 1 - run the end-to-end test

```sh
cd ~/retro/neon-grid
.venv/bin/python tests/smoke_test.py
```

It plays two whole matches between two test accounts ("alice" and "bob"), over a real WebSocket,
on a temporary database - the real accounts in `server/neongrid.sqlite3` are never touched.

1. **Predict first:** what will the highscore list say at the end?
2. Read `smoke_test.py`. How does the test make one player lose on purpose?
3. Why does the test use `tempfile` and a 2-second countdown? Name the two problems that avoids.

## Part 2: fair moves

`step()` in `server.py` moves both cycles **at the same time**:

```
1. compute both new head positions (apply at most one queued turn each)
2. check both: outside the grid, or the cell already taken -> crashed
3. both heads in the same cell -> both crashed (head-on)
4. only now write the trails into the grid
```

## Exercise 2 - play `step()` on paper

A tiny 6×4 grid (not 120×80). Cycle 0 is at (1,1) driving right; cycle 1 at (5,1) driving left.
Nothing else is on the grid.

1. Tick 1: where are the heads, did anyone crash?
2. Tick 2: both drive on. What happens? (Read step 3 above.)
3. Now change the order: suppose the server moved cycle 0 completely (move + write its trail)
   **before** looking at cycle 1. What would be different in tick 2? Who would win, and why is
   that unfair?
4. `turn()` refuses a 180° turn and queues at most 3 turns. Why compare with the last *queued*
   direction instead of the current one? (The comment in `turn()` gives an example.)

## Part 3: a steady tick

The loop in `Match.run` does not just `sleep(1/hz)`:

```python
next_t = loop.time()
while not self.done:
    ... step, broadcast ...
    hz = min(TICK_HZ_MAX, TICK_HZ_START + self.tick // SPEEDUP_EVERY)
    next_t += 1 / hz
    await asyncio.sleep(max(0.0, next_t - loop.time()))
```

## Exercise 3 - why "plan ahead"?

1. At the start, how many ticks per second? After how many ticks is the speed at its maximum,
   and how many seconds into a match is that roughly? (`TICK_HZ_START`, `TICK_HZ_MAX`,
   `SPEEDUP_EVERY`.)
2. Suppose sending the tick to both browsers takes 5 ms each time. With a plain `sleep(1/14)`,
   how long is one tick really? How many ticks per second does that give?
3. With `next_t` planned ahead, what happens to those 5 ms?
4. Compare with the Atari demo's VBI (unit 2): who keeps the time there?

## Part 4: passwords and tokens

```python
hashlib.scrypt(password, salt=salt, n=2**14, r=8, p=1, dklen=32)   # passwords
hashlib.sha256(token).hexdigest()                                   # session tokens
```

## Exercise 4 - read the two comments

Read `hash_password()` and `hash_token()` in `server.py`.

1. Why is scrypt *deliberately slow*? Who does that slow down - you, or someone else?
2. What is the salt for? What would two users with the password `blues1987` look like in the
   database without one?
3. Why may the token use a fast hash, when the password must not?
4. scrypt takes about 50 ms. Why does the server run it in a worker thread, and what would the
   players in a running match notice if it didn't?

## Check questions

1. Name two things that would go wrong if each browser computed the game itself.
2. Head-on collision: why "both lose" and not a coin toss?
3. What is the difference between the server's grid and what a browser draws?
4. Someone copies the database file. What can they do with it, and what can't they?

## If you get stuck

The comments in `server.py` explain almost every function. The README section on deployment
says how the real server runs behind Apache. Write down the line you couldn't follow.
