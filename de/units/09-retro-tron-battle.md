# Einheit 9: Retro Tron Battle - zwei Eingänge, ein Spiel, ein fairer Kampf

Das Lichtrenner-Duell für die Classic Computing 2026: Ein Atari XL, ein C64 und ein CPC spielen
gegeneinander, und ein Python-Server zeichnet alles auf einen Beamer. Die Retro-Rechner senden nur
Joystick-Richtungen. Auf der Messe wurden rund 100 Duelle gespielt. In dieser Einheit geht es um die
Entwurfsentscheidungen, die das möglich gemacht haben: zwei Wege hinein für Rechner mit verschiedener
Netzwerkhardware, ein Server, der ihre Reaktionszeiten ausgleicht, und die Gewohnheiten bei der
Fehlersuche, die man unterwegs gelernt hat. Antworten kommen nach `notes/09.md`.

Code: `../retro-tron-battle/server/tron_server.py` (sein langer Docstring oben *ist* das Protokoll),
`clients/*/` (BASIC), `bots/tron_bot.sh`, und `CLAUDE.md` (die Lehren, über 1000 Zeilen).

## Die Idee: Der Server zeichnet, die Rechner lenken

```
Atari + FujiNet ---- rohes TCP 6502 --------- "MOVE U" ------->  \
                                                                   run_game()  -> pygame-Fenster
C64 + Meatloaf  ---- HTTP 8080: GET /tick/<session>/U  ------>    (ein Spiel,     (Beamer)
CPC + M4        ---- HTTP 8080: GET /tick/<session>/N  ------>  /  zwei Eingänge)
```

- **Warum zwei Eingänge?** FujiNet kann aus Atari BASIC einen TCP-Socket offen halten. Meatloaf und das
  M4 können das aus BASIC nicht zuverlässig, aber sie können eine HTTP-Anfrage nach der anderen stellen.
  Also **pollen** sie: Jede Anfrage liefert eine Richtung (oder `N` für keine Änderung) und holt ab, was
  der Server bereithält - nichts, `START` oder `END`.
- **Warum der Server zeichnet:** Ein C64 könnte über eine langsame Verbindung kein 50×30-Raster schnell
  genug zeichnen, und dasselbe Bild für alle auf einem Beamer ist für eine Messe sowieso besser.

## Übung 1 - durch beide Eingänge spielen (Übungskopie)

Der Server schreibt die Ergebnisse der Messe in `tron_results.csv`. Damit die unberührt bleiben, starten
Sie eine **Kopie** des Servers in der Sandbox, auf Ports, die sonst niemand benutzt:

```sh
mkdir -p ~/retro/coaching/sandbox/rtb/server
cp ~/retro/retro-tron-battle/server/tron_server.py ~/retro/coaching/sandbox/rtb/server/
ln -sfn ~/retro/retro-tron-battle/assets ~/retro/coaching/sandbox/rtb/assets
cd ~/retro/coaching/sandbox/rtb
python3 server/tron_server.py 127.0.0.1 6612 8092        # terminal 1: a window opens
```

(Terminal 1: ein Fenster öffnet sich. Seine Ergebnisdatei erscheint jetzt in `sandbox/rtb/`, nicht im
Projekt. Port 6502 gehört der laufenden BBS - starten Sie den Server auf diesem PC nie mit seinen
Standardwerten.)

Spieler 1 kommt durch den **TCP-Eingang**, wie es der Atari täte:

```sh
~/retro/retro-tron-battle/bots/tron_bot.sh 127.0.0.1 6612 ATARI Bot     # terminal 2
```

Spieler 2 sind **Sie, durch den HTTP-Eingang**, wie es der CPC täte - mit `curl`:

```sh
curl -s http://127.0.0.1:8092/join/CPC/ME/NONE           # terminal 3: note the SESSION id
curl -s http://127.0.0.1:8092/tick/<id>/U                # steer up; repeat with U D L R or N
```

(Terminal 3: Notieren Sie die SESSION-Kennung. Dann nach oben lenken; wiederholen mit U D L R oder N.)

1. **Erst vorhersagen:** Was antwortet `/join`, wenn der Bot schon wartet?
2. Pollen Sie ein paarmal mit `N`, dann lenken Sie. Was bekommen Sie zurück, während das Spiel läuft?
   (Der Docstring: "whatever is pending" - was gerade ansteht.) Warum so wenig?
3. Pollen Sie nach Spielende weiter. Wann bekommen Sie `ERR UNKNOWN SESSION`, und warum gibt es
   überhaupt eine Gnadenfrist?

Schließen Sie das Fenster, um den Server zu stoppen.

## Teil 2: ein fairer Kampf - der Latenzausgleich

Das `MOVE` des Atari kommt über seinen offenen Socket sofort an. Ein pollender Client bringt seine
Richtung erst mit der nächsten Anfrage durch: Meatloaf pollt etwa alle 300 ms, der CPC (Build 10+) etwa
alle 70 ms. In einem Reaktionsspiel ist das ein echter Vorteil für den Atari.

Die Lösung liegt ganz im Server (`setup_equalizer()`): Während des Countdowns, wenn sich noch niemand
bewegt, misst er den Pollabstand jedes HTTP-Spielers. Dann:

- wirksame Verzögerung eines Pollers = `EQ_POLL_FACTOR` (0,75) × sein Pollabstand;
  ein TCP-Spieler = 0
- **nur der schnellere Spieler** wird zurückgehalten, um die Differenz, höchstens `EQ_MAX_DELAY`
  (0,45 s), und unter `EQ_MIN_DELAY` (20 ms) gar nicht

## Übung 2 - die Rechnung des Ausgleichs (Papier)

Rechnen Sie aus, wer zurückgehalten wird, und um wie viel:

1. Atari (TCP) gegen C64/Meatloaf, der alle 300 ms pollt
2. Atari gegen CPC, der alle 70 ms pollt
3. CPC (70 ms) gegen C64/Meatloaf (300 ms)
4. Atari gegen C64/WiC64, der alle 1,3 s pollt
5. Warum 0,75 und nicht 1,0? (Eine Stickbewegung fällt auf einen zufälligen Punkt im Pollzyklus - im
   Mittel wohin?)

Vergleichen Sie dann mit den Beispielen in `CLAUDE.md`, Abschnitt "Dynamic pairwise latency equalizer".
Zurückgehalten wird immer der *schnellere* - warum beschleunigt man nicht stattdessen den langsameren?

## Teil 3: was die Rechner gelehrt haben

`CLAUDE.md`, "General, cross-platform patterns", sammelt die Lehren. Drei davon:

- **Trauen Sie nie der Groß-/Kleinschreibung von Netzwerktext.** Meatloaf macht unterwegs aus `START`
  ein `start` - eine echte Änderung der Bytes. Der Server vergleicht mit `.upper()`, der C64-Client
  prüft beides.
- **Reservierte kurze Variablennamen:** `PI` auf dem CPC, `TI` auf dem C64 - ein "Syntax Error an einer
  unauffälligen Stelle".
- **Erst Sichtbarkeit schaffen, dann raten.** Den Fehlercode ausgeben, die rohe Antwort, die Anzahl der
  Bytes - das hat die Ursache schneller gefunden als ein zweiter oder dritter Rateversuch.

## Übung 3 - einen Client lesen

Öffnen Sie `../retro-tron-battle/clients/cpc/tron_cpc_client.bas`.

1. Finden Sie die Pollschleife. Wie liest sie den Joystick (`JOY(0)`), und wie macht sie aus den Bits
   `U D L R` oder `N`?
2. Finden Sie die Stelle, an der sie die Antwort des Servers mit `START`/`END` vergleicht. Rechnet sie
   mit Kleinbuchstaben?
3. Jetzt der C64-Client (`clients/c64/`): Finden Sie eine doppelte Prüfung wie `="start" OR ="START"`.

## Kontrollfragen

1. Warum konnten der C64 und der CPC nicht einfach den TCP-Eingang benutzen?
2. Was ist eine "Session" am HTTP-Eingang, und inwiefern ähnelt sie einem Briefkasten?
3. Der Ausgleich misst nur während des Countdowns. Warum reicht das? (Der Abschnitt in `CLAUDE.md` hat
   die Messung von echter Hardware.)
4. Welche der drei Lehren aus Teil 3 hätte Ihnen bei Ihren eigenen früheren Projekten am meisten
   geholfen?

## Wenn Sie nicht weiterkommen

Der Docstring oben in `tron_server.py`, dann `CLAUDE.md` (suchen Sie nach dem Namen des Rechners).
Schreiben Sie die Meldung oder Zeile auf, die Sie nicht zuordnen konnten.
