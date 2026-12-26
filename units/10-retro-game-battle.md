# Unit 10: Retro Game Battle - add a game without touching the rest

Retro Game Battle (RGB) is Retro Tron Battle grown up: four machines (Atari, C64, CPC, Apple II),
four games (Lightcycle, Snake, Pong, Artillery), and the first player picks which one. The trick
that makes it grow: the server is split into a generic **engine** and **games as plugins**. A new
game is one Python file and two lines - no client changes. In this unit you add one. Answers go
into `notes/10.md`.

Read first: `../retro-game-battle/docs/howto-new-game.md`. Unit 9 (Retro Tron Battle) helps.

## The idea: the engine does everything except the rules

```
engine/ (never changes for a new game)          games/ (one file per game)
  connections, TCP + HTTP doors
  pairing + the game menu  "WAIT GAMES 4 TRON:LIGHTCYCLE ..."
  countdown, tick loop (4 per second)  ---->  game.init_round(p1, p2)   set up the board
                                       ---->  game.tick(p1, p2)         move, collide, score
  win/draw from p.alive, statistics, CSV
display/ draws p.trail and (x, y)      ---->  game.draw_extra(...)      anything extra
```

The clients are only controllers: stick and fire button, `MOVE U/D/L/R` and `FIRE`. They show the
menu the server sends. So a new game needs **no** new client - as long as stick + button are
enough.

## Exercise 1 - read two games side by side

Open `server/games/tron.py` and `server/games/pong.py`.

1. Both have `id`, `label`, `init_round`, `tick`. How does each end a match? (Hint: the engine
   only looks at `p.alive`.)
2. `reverse_guard` is `True` in Tron and `False` in Pong. What does it do, and why must a Pong
   paddle be allowed to "reverse"?
3. Tron keeps the trail as a `set`, Snake as a `list`. Why does a snake need the order?

## Exercise 2 - add the coin race (practice copy)

Never in the real repo: work in a copy in the sandbox, so `game_results.csv` (real show results)
and the code stay untouched.

```sh
mkdir -p ~/retro/coaching/sandbox/rgb
cp -r ~/retro/retro-game-battle/server ~/retro/coaching/sandbox/rgb/
ln -sfn ~/retro/retro-game-battle/assets ~/retro/coaching/sandbox/rgb/assets
cd ~/retro/coaching/sandbox/rgb
```

1. **Type** the coin race from `howto-new-game.md` ("Example: a coin race") into
   `server/games/coins.py`. Type it, don't copy it - that's the point.
2. Register it: two lines in `server/games/__init__.py` (look how Artillery is done).
3. Start the server without a window, on practice ports, and two bots that want your game:

   ```sh
   python3 server/game_battle_server.py 127.0.0.1 6622 8102 --headless        # terminal 1
   ~/retro/retro-game-battle/bots/game_bot.sh 127.0.0.1 6622 ATARI A ATARI COINS 4   # terminal 2
   ~/retro/retro-game-battle/bots/game_bot.sh 127.0.0.1 6622 CPC B CPC COINS 4       # terminal 3
   ```

   **Predict:** which menu position will `COINS` have? Then watch for a minute: the bots steer
   at random and almost never reach a coin, so the match doesn't end by itself. Stop one bot with
   Ctrl+C. What does the other one print? (Left alone, both give up after 120 s of silence and the
   server logs a draw.)
4. Without `--headless` you'd see the window with your yellow coin. Try it if you like.
5. **Change a rule:** first to 3 coins instead of 5. Where? Random bots can't tell you whether the
   match got shorter: use the how-to's "The logic alone" test (section "Testing"), whose players
   steer straight to the coin. Run it three times with 5 coins and three times with 3: how many
   ticks, and why does the number change from run to run?

## Part 2: the limit nobody sees coming

The menu line for the four games is exactly 80 characters:

```
WAIT GAMES 4 TRON:LIGHTCYCLE SNAKE:SNAKE-DUEL PONG:PONG ARTILLERY:ARTILLERY-DUEL
```

The Atari **BASIC** client keeps it in `A$`, dimensioned to 80 (`DIM A$(80)`).

## Exercise 3 - what your game did to the Atari BASIC client

1. With `COINS:COIN-RACE` added, how long is the menu line now? (Count, or let Python do it.)
2. What does the Atari BASIC client show, and what happens if a player there wants your game?
3. What would you change, where, and what would you have to test afterwards? (The how-to says
   it.) Why is this exactly the kind of bug that slips through when you only test with bots?

## Part 3: testing without hands

`tools/handsfree_test.sh` plays all four C clients in their emulators against the server, with
scripted joystick input, and checks the end screen of each (unit 1's `make shot` idea, for a whole
match). You don't need to run it - read its header:

1. What does it check for each client, and how does it know the result was right?
2. Which ports does it use, and why not 6502?

## Check questions

1. What does a new game need, and what does it **not** need? Name three files that stay
   untouched.
2. Why must `render_snapshot()` return plain values, not live objects? (The display runs in its
   own thread.)
3. When would a new game need a client change after all?
4. Your bots played fine, the Atari BASIC client didn't. What does that teach about testing?

Clean up when done: `rm -rf ~/retro/coaching/sandbox/rgb`.

## If you get stuck

`docs/howto-new-game.md` (the whole interface), `server/games/base.py`, and the four games from
simple to unusual: tron, snake, pong, artillery. Write down the line or error message.
