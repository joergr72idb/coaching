# Einheit 8: NEON GRID - ein Spielserver, der den Takt hält und fair spielt

NEON GRID ist das Lichtrenner-Duell im Browser: zwei Spieler, ein Raster von 120×80, und jede Zelle, die
ein Renner passiert, wird zur Wand. Der Browser zeichnet nur und sendet Richtungswechsel; der **Server**
entscheidet alles. Diese Einheit betrachtet drei Dinge, die ein Spielserver richtig machen muss: beide
Spieler fair bewegen, eine gleichmäßige Geschwindigkeit halten und Passwörter sicher aufbewahren.
Antworten kommen nach `notes/08.md`.

Code: `../neon-grid/server/server.py` (eine Datei, ~780 Zeilen, viele Kommentare),
`../neon-grid/public/game.js` (die Browserseite), `../neon-grid/tests/smoke_test.py`.

## Die Idee: Dem Server gehört das Spiel

```
Browser A                        Server (Python, aiohttp)                     Browser B
  Taste "hoch" --WebSocket-->  turn(0, "up"): einreihen
                           jeden Tick:
                             step(): beide Renner bewegen, Unfälle prüfen
                             broadcast {"type":"tick", "heads":[...], "crashed":[...]}
  zeichnet die Köpfe  <---------------------------------------------------->  zeichnet die Köpfe
```

Wenn jeder Browser selbst entschiede, könnten zwei Spieler zwei verschiedene Spiele sehen - und ein
veränderter Browser könnte schummeln. Deshalb sind die Browser nur Bildschirme und Tastaturen.

## Übung 1 - den Ende-zu-Ende-Test laufen lassen

```sh
cd ~/retro/neon-grid
.venv/bin/python tests/smoke_test.py
```

Er spielt zwei ganze Partien zwischen zwei Testkonten ("alice" und "bob"), über einen echten WebSocket,
auf einer temporären Datenbank - die echten Konten in `server/neongrid.sqlite3` werden nie berührt.

1. **Erst vorhersagen:** Was wird die Bestenliste am Ende sagen?
2. Lesen Sie `smoke_test.py`. Wie lässt der Test einen Spieler absichtlich verlieren?
3. Warum benutzt der Test `tempfile` und einen Countdown von 2 Sekunden? Nennen Sie die zwei Probleme,
   die das vermeidet.

## Teil 2: faire Züge

`step()` in `server.py` bewegt beide Renner **gleichzeitig**:

```
1. beide neuen Kopfpositionen berechnen (je höchstens einen eingereihten Richtungswechsel anwenden)
2. beide prüfen: außerhalb des Rasters, oder die Zelle schon belegt -> verunglückt
3. beide Köpfe in derselben Zelle -> beide verunglückt (frontal)
4. erst jetzt die Spuren ins Raster schreiben
```

## Übung 2 - `step()` auf Papier spielen

Ein winziges 6×4-Raster (nicht 120×80). Renner 0 steht bei (1,1) und fährt nach rechts; Renner 1 bei
(5,1) und fährt nach links. Sonst ist nichts auf dem Raster.

1. Tick 1: Wo sind die Köpfe, ist jemand verunglückt?
2. Tick 2: Beide fahren weiter. Was passiert? (Lesen Sie Schritt 3 oben.)
3. Ändern Sie jetzt die Reihenfolge: Angenommen, der Server bewegte Renner 0 vollständig (bewegen +
   Spur schreiben), **bevor** er sich Renner 1 ansieht. Was wäre in Tick 2 anders? Wer würde gewinnen,
   und warum ist das unfair?
4. `turn()` lehnt eine Wende um 180° ab und reiht höchstens 3 Richtungswechsel ein. Warum vergleicht es
   mit der zuletzt *eingereihten* Richtung statt mit der aktuellen? (Der Kommentar in `turn()` gibt ein
   Beispiel.)

## Teil 3: ein gleichmäßiger Takt

Die Schleife in `Match.run` macht nicht einfach `sleep(1/hz)`:

```python
next_t = loop.time()
while not self.done:
    ... step, broadcast ...
    hz = min(TICK_HZ_MAX, TICK_HZ_START + self.tick // SPEEDUP_EVERY)
    next_t += 1 / hz
    await asyncio.sleep(max(0.0, next_t - loop.time()))
```

## Übung 3 - warum "vorausplanen"?

1. Wie viele Ticks pro Sekunde sind es am Anfang? Nach wie vielen Ticks ist die Geschwindigkeit am
   höchsten, und wie viele Sekunden in eine Partie hinein ist das ungefähr? (`TICK_HZ_START`,
   `TICK_HZ_MAX`, `SPEEDUP_EVERY`.)
2. Angenommen, das Senden des Ticks an beide Browser dauert jedes Mal 5 ms. Wie lang ist ein Tick
   wirklich mit einem einfachen `sleep(1/14)`? Wie viele Ticks pro Sekunde ergibt das?
3. Was passiert mit diesen 5 ms, wenn `next_t` vorausgeplant wird?
4. Vergleichen Sie mit dem VBI der Atari-Demo (Einheit 2): Wer hält dort den Takt?

## Teil 4: Passwörter und Tokens

```python
hashlib.scrypt(password, salt=salt, n=2**14, r=8, p=1, dklen=32)   # passwords
hashlib.sha256(token).hexdigest()                                   # session tokens
```

## Übung 4 - die zwei Kommentare lesen

Lesen Sie `hash_password()` und `hash_token()` in `server.py`.

1. Warum ist scrypt *absichtlich langsam*? Wen bremst das - Sie oder jemand anderen?
2. Wofür ist das Salt? Wie sähen zwei Benutzer mit dem Passwort `blues1987` ohne Salt in der Datenbank
   aus?
3. Warum darf das Token einen schnellen Hash benutzen, wenn das Passwort es nicht darf?
4. scrypt braucht etwa 50 ms. Warum führt der Server es in einem Arbeitsthread aus, und was würden die
   Spieler in einer laufenden Partie merken, wenn nicht?

## Kontrollfragen

1. Nennen Sie zwei Dinge, die schiefgingen, wenn jeder Browser das Spiel selbst berechnete.
2. Frontalzusammenstoß: Warum "beide verlieren" und kein Münzwurf?
3. Was ist der Unterschied zwischen dem Raster des Servers und dem, was ein Browser zeichnet?
4. Jemand kopiert die Datenbankdatei. Was kann er damit anfangen, und was nicht?

## Wenn Sie nicht weiterkommen

Die Kommentare in `server.py` erklären fast jede Funktion. Der Abschnitt der README zur Inbetriebnahme
sagt, wie der echte Server hinter Apache läuft. Schreiben Sie die Zeile auf, der Sie nicht folgen
konnten.
