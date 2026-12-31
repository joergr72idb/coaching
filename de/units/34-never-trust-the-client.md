# Einheit 34: Traue nie dem Client - eine Bestenliste und ihre Schummler

*Solder Bugs* führt eine Bestenliste für neun Rechner. Jeder Rechner schickt seine Punkte mit einer einzigen Zeile Text. Das können Sie auch, ohne zu spielen. In
dieser Einheit schummeln Sie zuerst, dann werden Sie Türsteher. Sie finden heraus, welche Regeln helfen, welche ehrliche Spieler treffen und warum keine Regel an der Tür
ein wahres Ergebnis von einem falschen unterscheiden kann. Antworten kommen in `notes/34.md`.

**Wann:** nach B6 (HTTP von Hand) und Einheit 7 (das Quest-Protokoll). Sie brauchen die Ordner `../solder-bugs` und für Übung 5 das fertig gebaute Atari-Kit.
Alles läuft auf Ihrem eigenen PC, in einer Kopie. Bleiben Sie für alle Befehle im Kursordner.

**Die Regel für diese Einheit:** Sie greifen **Ihre eigene Kopie** an, auf `127.0.0.1`, und sonst nichts. Dieselben Befehle gegen den Server anderer Leute können strafbar sein, zum
Beispiel wenn sie dort Daten löschen oder den Betrieb stören. „Nur zum Ausprobieren" ist keine Entschuldigung, und eine offene Tür ist keine Erlaubnis. Finden Sie irgendwo eine offene Tür, sagen Sie es dem Besitzer.

## Übung 1 - Punkte ohne Spiel

Starten Sie eine Kopie des Servers, die nur Ihr eigener PC erreicht, und lassen Sie drei ehrliche Spieler ihre Punkte schicken:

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

`127.0.0.1` beim Start des Servers: Wer kann ihn erreichen? Wer könnte es, wenn `--bind` fehlte? Jetzt Sie, in einer Zeile:

```sh
curl -s "$S/add?n=EVE&s=999999&m=c64"
```

1. Wie lange haben die ehrlichen Spieler für ihre Punkte gearbeitet, und wie lange Sie?
2. In der Liste steht, dass EVE auf einem C64 gespielt hat. Woher weiß der Server das?
3. Im README von Solder Bugs steht über den Server: „there is no password, and anybody who reaches the port can send any score." Ist es also ein Fehler? Für wen wäre es einer?

## Übung 2 - was der Server prüft

Nachlässig ist er nicht. **Sagen Sie** für jede Zeile **voraus**: hinein oder nicht?

```sh
for q in "n=EVELYN&s=100&m=c64" "n=EVE&s=-5&m=c64" "n=EVE&s=1000000&m=c64" "n=EVE&s=123&m=toaster" "n=EVE&s=100&m=%3Cu%3Eoops%3C/u%3E"
do printf '%-40s ' "$q"; curl -s "$S/add?$q" | head -1; done
```

Finden Sie in `sandbox/u34/scores.py` die Zeilen, die das entscheiden. Dann beenden Sie den Satz: „Der Server prüft, ob ein Ergebnis ... ist, aber nicht, ob es ... ist."

## Übung 3 - Sie sind der Türsteher

Das hier stellt Ihre eigene Funktion vor den Server. Zuerst lässt sie alle hinein:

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

Und das sind die Besucher, zuerst zwei ehrliche:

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

Schreiben Sie nun Regeln in `refuse()`. Nach jeder: den Server anhalten (`kill %1`) und mit den letzten vier Zeilen von oben beides neu starten.

1. Jeder Käfer zählt 10 Punkte. (`number(0, 6, score)` und der Kommentar `in tens` in `../solder-bugs/core/main.c`.) Wer kommt nicht mehr hinein?
2. Es gibt neun Rechner: `atari-xl c64 apple2 cpc zx-spectrum atari-st ql pc amiga`.
3. Eine höchste Punktzahl, die Sie glauben. Welche Zahl nehmen Sie, und wie begründen Sie sie vor jemandem, der wirklich gut ist?
4. Wer kommt immer noch hinein? Warum kann keine Regel dieser Art das verhindern?

## Übung 4 - der Roboter

Der Roboter hat 200 Ergebnisse geschickt, und alle kamen hinein. Sehen Sie sich `KEEP` in `sandbox/u34/scores.py` an: Wie viele Ergebnisse werden aufgehoben? **Sagen Sie voraus**, was ein Roboter mit 1000 guten Ergebnissen mit Ann, Ben und Cem macht.
Dann probieren Sie es (ein Server ohne Ihren Türsteher, mit eigener Liste):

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

1. Wo sind die ehrlichen Spieler jetzt? Bekommen Sie sie zurück?
2. Schreiben Sie eine Regel dagegen in `refuse()`: ein Ergebnis pro Anrufer in 20 Sekunden. `caller` ist die Adresse, `time.time()` die Uhr; ein Dictionary merkt sich, wer wann kam. Lassen Sie die Besucher noch einmal kommen.
3. Sehen Sie auf Ben. Was ist ihm passiert? Denken Sie an eine Klasse hinter **einem** Router oder an diesen Kursraum.
4. Beides zugleich geht nicht. Was würden Sie für eine Schule wählen, was für das ganze Internet?

`jobs` zeigt, welche Server noch laufen; `kill $(jobs -p)` beendet alle.

## Übung 5 - ein Geheimnis im Spiel?

Eine Idee, auf die alle kommen: Das Spiel schickt ein geheimes Passwort mit, und der Server nimmt nur Punkte mit Passwort. Sehen Sie erst nach, was Außenstehende in einem fertigen Spiel finden:

```sh
mkdir -p sandbox/u34/game
cp -r ../solder-bugs/core ../solder-bugs/platforms ../solder-bugs/scores.mk sandbox/u34/game/
make -s -C sandbox/u34/game/platforms/atari-xl DEV="$(cd ../development-kit-atari-xl-and-fujinet && pwd)" SCORES=127.0.0.1:18034
strings sandbox/u34/game/platforms/atari-xl/bugs.xex | grep -i -E "tcp|add"
```

1. Was können Sie lesen? Den Quelltext haben Sie dafür nicht gebraucht.
2. Wo stünde das Passwort? Wer kann es lesen, wenn eine Million Leute das Programm haben?
3. Besser: Das Spiel schickt nicht das Geheimnis, sondern einen Prüfwert, berechnet aus Geheimnis und Punkten. Was tut jemand, der das Programm und einen Debugger hat? (Einheit 29!)
4. Und was tut jemand, der einfach eine ehrliche Nachricht aufzeichnet und noch einmal schickt?

## Übung 6 - zwei Mauern

Die Liste gibt es auch als Webseite. Was, wenn der „Rechner" von jemandem ein Stück HTML ist? Zwei Stellen im Server verhindern das. Reißen Sie sie in Kopien ein, eine nach der anderen:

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

1. Welche Mauer hält in der ersten Kopie? Öffnen Sie <http://127.0.0.1:18041> und <http://127.0.0.1:18042> im Browser. Was ist anders? (Danach `kill $(jobs -p)`.)
2. `<u>` unterstreicht nur. Was könnte stattdessen dort stehen, und in *wessen* Browser liefe es?
3. Die erste Mauer allein würde reichen, die zweite auch. Warum baut man beide?

## Übung 7 - wer ist der Schiedsrichter?

Bei Quest of the Four kann ein Client so nicht schummeln. Er schickt nicht „ich habe gewonnen", er schickt „ich habe diese Taste gedrückt". Der Server kennt Karte und Regeln und rechnet den Rest aus. Lesen Sie
Entscheidung 13 in `../quest-of-the-four/docs/protocol.md` (die Zeile mit „in the player's viewport").

1. Sortieren Sie: *wer wohin gehen darf*, *wie die Figur aussieht*, *wie viele Punkte*, *welcher Ton*. Was gehört dem Server, was darf der Client entscheiden?
2. Was hätte ein veränderter Quest-Client vor Entscheidung 13 sehen können? Musste er dafür etwas Falsches schicken?
3. Wie könnte Solder Bugs ehrlich werden? Was müsste es statt der Punkte schicken, und was müsste der Server können? Was würde das kosten?
4. Und was bleibt selbst dann übrig? (Ein Roboter, der sehr gut spielt.)
5. Ihre Entscheidung, in drei Sätzen für das README: Für wen ist die Liste, so wie sie ist, gut genug, und ab wann nicht mehr?

## Kontrollfragen

1. „Gültig" und „wahr": Erklären Sie den Unterschied an einer Punktzahl.
2. Warum schützt eine Prüfung im Spiel (im Client) den Server nicht?
3. Nennen Sie eine Regel, die auch ehrliche Spieler trifft. Wie wägen Sie das ab?
4. Warum ist ein Geheimnis in einem Programm, das Sie weitergeben, keins?
5. Ein Webshop bekommt den Preis vom Browser. Was tun Sie mit Ihrer nächsten Stunde?

## Wenn Sie nicht weiterkommen

B6 für HTTP, Einheit 7 dafür, wer was entscheidet. `Address already in use`: Ein alter Server läuft noch, `kill $(jobs -p)`. Eine geänderte Regel wirkt nicht? Der Server muss neu
gestartet werden.
