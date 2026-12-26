# Einheit 7: Quest of the Four - ein Protokoll, vier Rechner

Ein Atari, ein C64, ein Apple IIe und ein CPC spielen dasselbe Spiel gegen einen Python-Server. Sie
teilen sich einen C-Kern (`clients/common/quest_core.c`); alles, was sich je Rechner unterscheidet,
steckt hinter einer kleinen Menge von Funktionen. Und sie sprechen alle **Quest Protocol 1**: einen
Text-Handshake, dann kompakte binäre Frames. Diese Einheit nimmt das Protokoll Byte für Byte
auseinander. Antworten kommen nach `notes/07.md`.

Zuerst lesen: `../quest-of-the-four/docs/client-guide.md` bis "Step 5: reading frames" (es enthält eine
echte Aufzeichnung). Die Entscheidungen hinter jedem Detail: `docs/protocol.md`, "Decisions".

## Die Idee: Text, wo er hilft, Bytes, wo es zählt

```
Client                                   Server (Python)
  TCP-Verbindung 6540  ---------------->
  "HELLO ATARI ATARIXL ATARI\r\n" ----->        Text: lässt sich mit telnet tippen
                    <-------------------  "MAP 64 64 4096\r\n" + 4096 Bytes Kachel-IDs
                    <-------------------  "START 450 1 A8E46FD5\r\n"
  ---- ab hier binäre Frames: [Typ][Länge][Nutzdaten] ----
                    <-------------------  10 14 ...   FIGURES  (wer wo steht)
                    <-------------------  11 0C ...   STATUS   (ein Feld der Statuszeile)
                    <-------------------  01 01 04    TICK 4: jetzt zeichnen
  "MOVE D\r\n" ----------------------->   Eingaben bleiben Text
```

Warum diese Aufteilung (Entscheidung 2): Der Handshake ist selten und leicht von Hand zu testen; der
Spielstand kommt alle 450 ms, und bei 9600 Baud zählt jedes Byte. Die **Karte** kommt einmal; danach
bewegen sich nur die Figuren (Entscheidung 3).

## Übung 1 - den Handshake beobachten (Übungsserver)

Ein Übungsserver auf eigenem Port, mit einer kleinen Karte, einem eigenen Datenordner (damit das echte
Kriegsbarometer nicht berührt wird) und ohne Browser-Bildschirme:

```sh
# terminal 1
cd ~/retro/quest-of-the-four
mkdir -p ~/retro/coaching/sandbox/quest
python3 server/quest_server.py --port 6541 --web 0 --size 20 --data ~/retro/coaching/sandbox/quest

# terminal 2
printf 'HELLO TEST ME TEST\r\n' | timeout 2 nc 127.0.0.1 6541 | xxd | head -20
```

1. **Erst vorhersagen:** Was sind die ersten 15 Bytes? (Tipp: die Kartenzeile für eine 20×20-Karte.)
2. Finden Sie das `0d 0a` (CR LF), das die Kartenzeile beendet. Wie viele Kartenbytes folgen? Wo endet
   die erste Reihe - und warum ist sie ganz `04`? (Kacheltabelle in `protocol.md`.)
3. Finden Sie `START` in der Ausgabe. Wie lang ist ein Tick, welche Spielernummer haben Sie bekommen,
   und wofür ist das Token?

## Übung 2 - einen FIGURES-Frame von Hand entschlüsseln (Papier)

Aus der Aufzeichnung der Anleitung:

```
10 14  08 04 0A 0A  01 01 0A 05  05 02 0E 0E  06 05 07 02  07 06 09 08
```

1. `10` ist der Typ, `14` die Länge. Wie viele Bytes sind `14` (hex)? Wie viele Figuren sind das, bei je
   4 Bytes `[id][kind][x][y]`?
2. Entschlüsseln Sie jede Figur: id, Art (`protocol.md`), x, y.
3. Der Spieler steht bei (10,5), und der Bildausschnitt ist 20×17 mit dem Spieler in Zelle 10, Reihe 8
   (Entscheidungen 10 und 12). Welche Kartenzellen sind sichtbar? Ist der Drache bei (9,8) auf dem
   Bildschirm?
4. Warum sendet der Server nur die Figuren in *Ihrem* Bildausschnitt (Entscheidung 13)? Was würde ein
   veränderter Client mit allen anfangen?

## Übung 3 - bewegen und die Zahlen prüfen

Der Referenz-Client in Python kann ohne Bildschirm spielen, ein Schritt pro Tick:

```sh
cd ~/retro/quest-of-the-four
python3 tools/mini_client.py --port 6541 --dump 10 --steps DDRR
```

Er gibt nach 10 Ticks den 40×24-Bildschirm aus. Die Statuszeile zeigt `X .. Y ..`.

1. **Vorhersage:** Sie beginnen irgendwo in der Zitadelle Ihres Hauses. Um wie viel haben sich X und Y
   nach `D D R R` geändert - wenn nichts im Weg ist?
2. Starten Sie es zweimal: einmal mit `--steps ""`, einmal mit `--steps DDRR`. Vergleichen Sie das Feld
   `X Y`. Hat es gestimmt? Wenn nicht, schauen Sie auf die Karte: Was hat Sie aufgehalten? (Kacheln: `#`
   Mauer, `^` Berg, `~` Sumpf = 2 Ticks pro Zelle.)
   **Warten Sie zwischen den beiden Läufen eine Minute** und prüfen Sie, dass beide dasselbe `HERO:`
   zeigen. Der Client geht ohne `BYE`, also hält der Server seinen Platz 60 s lang (Entscheidung 15),
   und ein früher gestarteter Lauf bekommt das nächste freie Haus: eine andere Zitadelle, und der
   Vergleich sagt nichts.
3. Welches Haus haben Sie bekommen, und warum dieses? (Entscheidung 21.)

Beenden Sie den Server mit Strg+C, wenn Sie fertig sind; `rm -rf ~/retro/coaching/sandbox/quest`
räumt auf.

## Teil 2: TCP hat keine Frame-Grenzen

Die wichtigste Regel der Anleitung: **Ein Lesen kann einen halben Frame liefern, oder drei Frames.** Der
C-Kern liest Byte für Byte mit einem kleinen Zustandsautomaten:

```
Zustand 0: Typ = Byte;                      Zustand = 1
Zustand 1: Länge = Byte; pos = 0;           Zustand = (Länge == 0) ? fertig : 2
Zustand 2: Nutzdaten[pos++] = Byte;         wenn pos == Länge: fertig
fertig:    den Frame behandeln;             Zustand = 0
```

## Übung 4 - in Stücken füttern (Papier)

Der Server sendet `11 0A 01 48 50 3A 20 32 30 2F 32 30 01 01 05`. Das Netzwerk liefert es in drei
Lesevorgängen: `11 0A 01 48`, dann `50 3A 20 32 30 2F 32`, dann `30 01 01 05`.

1. Gehen Sie mit dem Zustandsautomaten durch alle drei Lesevorgänge. Schreiben Sie nach jedem Lesen
   `Zustand`, `pos` auf, und was behandelt wurde.
2. Welche Frames kamen heraus, und was bedeuten sie? (STATUS-Feld 1 = ?, dann TICK.)
3. Was hätte ein Client, der "ein Lesen = ein Frame" macht, mit dem ersten Lesen angefangen?

## Teil 3: ein Kern, vier Rechner

`clients/common/quest_platform.h` ist der Vertrag: was ein Rechner bereitstellen muss, damit der
gemeinsame Kern auf ihm läuft - den Bildschirm, Zeichen, Farben, Tastatur, Joystick und eine Uhr.

## Übung 5 - den Vertrag lesen

1. Öffnen Sie `quest_platform.h`. Listen Sie die Funktionen auf, die eine neue Plattform schreiben muss
   (`plat_...`).
2. `PLAT_HZ` und `PLAT_POLL_GAP`: Wofür sind sie da, und warum braucht der Atari eine Abfragepause?
3. Die Karte enthält **Kachel-IDs**, keine Zeichen (Entscheidung 9). Nennen Sie einen Grund, und wie der
   C64, der Apple IIe und ein Terminal jeweils dieselbe Kachel `0x02` (Sumpf) darstellen.

## Kontrollfragen

1. Warum wird die Karte einmal gesendet und nicht jeden Tick?
2. Typ `0x00` wird nie gesendet. Was tut ein Client, wenn er einen liest, und warum kann er nicht
   einfach weiterspringen?
3. Das WLAN eines Spielers fällt für 20 Sekunden aus. Was passiert mit seiner Figur, und wie bekommt er
   sie zurück? (Entscheidungen 14-16.)
4. Erklären Sie jemandem im Atari-Club in drei Sätzen, warum vier verschiedene Computer dasselbe Spiel
   spielen können.

## Wenn Sie nicht weiterkommen

`docs/client-guide.md` ("Step 5", "The frames one by one"), und `tools/mini_client.py`, das alles tut,
was der C-Kern tut, in lesbarem Python. Schreiben Sie das Byte auf, das Sie nicht zuordnen konnten.
