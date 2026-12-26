# Einheit 10: Retro Game Battle - ein Spiel hinzufügen, ohne den Rest anzufassen

Retro Game Battle (RGB) ist das erwachsen gewordene Retro Tron Battle: vier Rechner (Atari, C64, CPC,
Apple II), vier Spiele (Lightcycle, Snake, Pong, Artillery), und der erste Spieler wählt aus. Der
Trick, der es wachsen lässt: Der Server ist aufgeteilt in eine allgemeine **Engine** und **Spiele als
Plugins**. Ein neues Spiel ist eine Python-Datei und zwei Zeilen - keine Änderungen an den Clients. In
dieser Einheit fügen Sie eins hinzu. Antworten kommen nach `notes/10.md`.

Zuerst lesen: `../retro-game-battle/docs/howto-new-game.md`. Einheit 9 (Retro Tron Battle) hilft.

## Die Idee: Die Engine erledigt alles außer den Regeln

```
engine/ (ändert sich für ein neues Spiel nie)   games/ (eine Datei pro Spiel)
  Verbindungen, TCP- + HTTP-Eingang
  Paarbildung + das Spielmenü  "WAIT GAMES 4 TRON:LIGHTCYCLE ..."
  Countdown, Tick-Schleife (4 pro Sekunde)  ---->  game.init_round(p1, p2)   das Spielfeld aufbauen
                                            ---->  game.tick(p1, p2)         bewegen, Zusammenstöße, Punkte
  Sieg/Unentschieden aus p.alive, Statistik, CSV
display/ zeichnet p.trail und (x, y)        ---->  game.draw_extra(...)      alles Zusätzliche
```

Die Clients sind nur Steuergeräte: Stick und Feuerknopf, `MOVE U/D/L/R` und `FIRE`. Sie zeigen das
Menü, das der Server sendet. Ein neues Spiel braucht also **keinen** neuen Client - solange Stick +
Knopf reichen.

## Übung 1 - zwei Spiele nebeneinander lesen

Öffnen Sie `server/games/tron.py` und `server/games/pong.py`.

1. Beide haben `id`, `label`, `init_round`, `tick`. Wie beendet jedes eine Partie? (Tipp: Die Engine
   schaut nur auf `p.alive`.)
2. `reverse_guard` ist in Tron `True` und in Pong `False`. Was macht es, und warum muss ein
   Pong-Schläger "umkehren" dürfen?
3. Tron hält die Spur als `set`, Snake als `list`. Warum braucht eine Schlange die Reihenfolge?

## Übung 2 - das Münzrennen hinzufügen (Übungskopie)

Nie im echten Repository: Arbeiten Sie in einer Kopie in der Sandbox, damit `game_results.csv` (echte
Messeergebnisse) und der Code unberührt bleiben.

```sh
mkdir -p ~/retro/coaching/sandbox/rgb
cp -r ~/retro/retro-game-battle/server ~/retro/coaching/sandbox/rgb/
ln -sfn ~/retro/retro-game-battle/assets ~/retro/coaching/sandbox/rgb/assets
cd ~/retro/coaching/sandbox/rgb
```

1. **Tippen** Sie das Münzrennen aus `howto-new-game.md` ("Example: a coin race") in
   `server/games/coins.py`. Tippen, nicht kopieren - darum geht es.
2. Melden Sie es an: zwei Zeilen in `server/games/__init__.py` (schauen Sie, wie Artillery es macht).
3. Starten Sie den Server ohne Fenster, auf Übungsports, und zwei Bots, die Ihr Spiel wollen:

   ```sh
   python3 server/game_battle_server.py 127.0.0.1 6622 8102 --headless        # terminal 1
   ~/retro/retro-game-battle/bots/game_bot.sh 127.0.0.1 6622 ATARI A ATARI COINS 4   # terminal 2
   ~/retro/retro-game-battle/bots/game_bot.sh 127.0.0.1 6622 CPC B CPC COINS 4       # terminal 3
   ```

   **Vorhersage:** Welche Position im Menü wird `COINS` haben? Dann schauen Sie eine Minute zu: Die
   Bots steuern zufällig und erreichen fast nie eine Münze, die Partie endet also nicht von selbst.
   Stoppen Sie einen Bot mit Strg+C. Was gibt der andere aus? (Sich selbst überlassen, geben beide
   nach 120 s Stille auf, und der Server notiert ein Unentschieden.)
4. Ohne `--headless` würden Sie das Fenster mit Ihrer gelben Münze sehen. Probieren Sie es, wenn Sie
   mögen.
5. **Ändern Sie eine Regel:** Zuerst bei 3 Münzen statt 5. Wo? Ob die Partie kürzer wurde, sagen
   zufällige Bots nicht: Nehmen Sie den Test "The logic alone" aus der Anleitung (Abschnitt
   "Testing"), dessen Spieler direkt auf die Münze zusteuern. Je dreimal mit 5 und mit 3 Münzen:
   Wie viele Ticks, und warum ändert sich die Zahl von Lauf zu Lauf?

## Teil 2: die Grenze, mit der niemand rechnet

Die Menüzeile für die vier Spiele ist genau 80 Zeichen lang:

```
WAIT GAMES 4 TRON:LIGHTCYCLE SNAKE:SNAKE-DUEL PONG:PONG ARTILLERY:ARTILLERY-DUEL
```

Der Client in Atari **BASIC** hält sie in `A$`, dimensioniert auf 80 (`DIM A$(80)`).

## Übung 3 - was Ihr Spiel mit dem Atari-BASIC-Client gemacht hat

1. Mit `COINS:COIN-RACE` dazu, wie lang ist die Menüzeile jetzt? (Zählen Sie, oder lassen Sie Python es
   tun.)
2. Was zeigt der Atari-BASIC-Client, und was passiert, wenn ein Spieler dort Ihr Spiel will?
3. Was würden Sie ändern, wo, und was müssten Sie danach testen? (Die Anleitung sagt es.) Warum ist das
   genau die Art von Fehler, die durchrutscht, wenn man nur mit Bots testet?

## Teil 3: testen ohne Hände

`tools/handsfree_test.sh` spielt alle vier C-Clients in ihren Emulatoren gegen den Server, mit
geskripteten Joystick-Eingaben, und prüft den Endbildschirm jedes Clients (die `make shot`-Idee aus
Einheit 1, für eine ganze Partie). Sie müssen es nicht starten - lesen Sie seinen Kopf:

1. Was prüft es für jeden Client, und woher weiß es, dass das Ergebnis richtig war?
2. Welche Ports benutzt es, und warum nicht 6502?

## Kontrollfragen

1. Was braucht ein neues Spiel, und was braucht es **nicht**? Nennen Sie drei Dateien, die unberührt
   bleiben.
2. Warum muss `render_snapshot()` einfache Werte zurückgeben, keine lebenden Objekte? (Die Anzeige
   läuft in ihrem eigenen Thread.)
3. Wann bräuchte ein neues Spiel doch eine Änderung am Client?
4. Ihre Bots haben gut gespielt, der Atari-BASIC-Client nicht. Was lehrt das über das Testen?

Räumen Sie auf, wenn Sie fertig sind: `rm -rf ~/retro/coaching/sandbox/rgb`.

## Wenn Sie nicht weiterkommen

`docs/howto-new-game.md` (die ganze Schnittstelle), `server/games/base.py`, und die vier Spiele von
einfach bis ungewöhnlich: tron, snake, pong, artillery. Schreiben Sie die Zeile oder Fehlermeldung auf.
