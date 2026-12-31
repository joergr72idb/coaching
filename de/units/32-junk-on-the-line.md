# Einheit 32: Müll auf der Leitung - erst messen, dann reparieren

Ein selbstgebautes FujiNet hängt an der seriellen Schnittstelle eines alten Notebooks. Die Hälfte aller Antworten geht schief. Ein
lockerer Draht? Fehlende Masse? Zu schnell? Alles klingt richtig, und alles ist falsch. In dieser Einheit verfolgen Sie einen echten
Fehler vom ersten Verdacht bis zur Reparatur. Unterwegs begegnet Ihnen eine Reparatur, nach der alles perfekt aussah und die
still falsche Daten lieferte. Antworten kommen in `notes/32.md`.

**Wann:** nach Einheit 26 (SLIP und serielle Leitungen) und B3 (Hex). Sie brauchen den Ordner `../poorman-fujinet-rs232`
(`tools/prepare.sh` holt ihn) für zwei Fotos, und Python. Keine Hardware. Bleiben Sie für alle Befehle im Kursordner.

## Was geschah

Am 30. Dezember 2026 bekam ein IBM ThinkPad 390E sein erstes Laufwerk über das [selbstgebaute FujiNet](https://github.com/joergr72idb/poorman-fujinet-rs232)
aus [Einheit 33](33-four-wires.md). Der Treiber lud und stellte die Uhr. Dann zeigte `DIR C:` Teile eines Verzeichnisses, danach Fehler. Im Protokoll des FujiNet
stand auf jeden Befehl eine **richtige Antwort**, und der Treiber fragte immer wieder nach. Nur 4 von 20 Diskettenblöcken stimmten beim
ersten Versuch.

## Übung 1 - erst wetten

Fünf Verdächtige. Für jeden: Wie wahrscheinlich ist er (Ihre Wette, in Prozent), und **was würden Sie sehen**, wenn er schuld wäre? Ein Verdacht ohne
„dann würde ich ... sehen" lässt sich nicht prüfen.

| Verdächtiger | Meine Wette | Dann würde ich ... sehen |
|---|---|---|
| a) ein lockerer Draht oder fehlende Masse | | |
| b) die Leitung ist zu schnell für den PC, Bytes gehen verloren | | |
| c) Störungen von außen, etwa durch ein Netzteil | | |
| d) das FujiNet schickt falsche Antworten | | |
| e) der Treiber auf dem PC | | |

Einen können Sie schon jetzt streichen, mit dem, was oben steht. Welchen?

## Übung 2 - die Messung lesen

Ein kleines DOS-Programm, `FNLINE`, sprach dann **ohne den Treiber** mit dem FujiNet und zeigte die rohen Bytes. Sehen Sie sich die zwei Fotos vom Bildschirm an:

```sh
ls ../poorman-fujinet-rs232/docs/images/fnline-first.jpg ../poorman-fujinet-rs232/docs/images/fnline-second.jpg
```

Erstes Foto: 5 Sekunden Stille brachten 0 verirrte Bytes. 123 von 140 Antworten waren „falsch", aber sehen Sie hin, *wie*: `17 of 12 bytes`. Zweites Foto:
derselbe Test, der nun zwei Dinge getrennt zählt.

1. Verlorene Bytes würden eine Antwort kürzer machen. Was sehen Sie stattdessen?
2. Wo stehen die überzähligen Bytes: vor, in oder hinter der richtigen Antwort? (Eine richtige Antwort beginnt und endet mit `C0`, wie in Einheit 26.)
3. Wie viele Antworten des zweiten Laufs sind *innen* beschädigt?
4. Zurück zu Ihrer Tabelle: Was macht jede Zahl mit jedem Verdächtigen? Streichen Sie ihn, oder schreiben Sie „weniger wahrscheinlich".

Die überzähligen Bytes kommen, während der PC sendet. Darum hält man sie für ein verstümmeltes Echo seines eigenen Befehls. **Wo** im Notebook oder im Modul
dieses Echo entsteht, ist bis heute nicht bekannt. Die Reparatur musste darauf nicht warten. Warum nicht?

## Übung 3 - der Fehler in einem Programm

Ab hier brauchen Sie das Notebook nicht mehr. Dieses Programm ist die Leitung: Es schickt den Müll, und die Antwort kommt nach einer Verzögerung, die Sie wählen. Die Zeit wird nur
gezählt, nicht abgewartet; 15 Sekunden vergehen also sofort.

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

Und dieses Programm liest die Antworten. Es macht dieselben zwei Fehler wie der echte Treiber, in ein paar Zeilen Python:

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

„Asked again" sind die Wiederholungen: Das Leseprogramm bekam eine schlechte Antwort und hat es bemerkt. Finden Sie nun den ersten Fehler **auf Papier**. Auf zwei Fragen
nacheinander bringt die Leitung dies, mit dem Müll `2F 41` vor der zweiten Antwort:

```
C0 [32 Bytes, Block 0] C0        2F 41 C0 [32 Bytes, Block 1] C0
```

1. Gehen Sie `read_answer` Byte für Byte durch. Nach welchem Byte gibt es Block 0 zurück? Welches Byte wartet noch?
2. Was hält der zweite Aufruf für den Anfang seiner Antwort? Was tut er beim nächsten `C0`?
3. Manche Fragen klappen trotzdem beim ersten Versuch. Wann?

## Übung 4 - die erste Reparatur

Reparieren Sie es: **eine Zeile** in `read_answer`, direkt vor dem letzten `return`. Dann der Test noch einmal.

```sh
python3 sandbox/u32/reader.py
```

Ihr Ziel: 0, 0, 0. Geschafft? Dann schreiben Sie ehrlich auf: Würden Sie das jetzt so abgeben?

## Übung 5 - die langsame Antwort

Ein Diskettenblock kommt nicht immer nach 5 Millisekunden. Muss das FujiNet ihn aus dem Internet holen, dauert es länger. **Sagen Sie voraus**, was Ihr repariertes
Leseprogramm dann tut, und starten Sie es mit 250 ms:

```sh
python3 sandbox/u32/reader.py 250
```

1. Sehen Sie auf die letzte Spalte. Diese Blöcke haben eine richtige Prüfsumme und die richtige Länge. Was stimmt nicht mit ihnen?
2. Zeichnen Sie eine Zeitachse: Bei 0 ms fragt der PC nach Block 7, und Müll kommt an; wann verliert das Leseprogramm die Geduld (`GAP`)? Was tut es dann? Wann kommen
   die Antworten, und wie viele?
3. Wer holt die letzte ab, und wofür hält er sie?
4. Das nicht reparierte Leseprogramm zeigt bei 250 ms in der letzten Spalte 0. Ist es also besser? Probieren Sie 400.

So war es auch in Wirklichkeit: Eine erste, unvollständige Fassung der Treiberreparatur lieferte **39 falsche Blöcke von 120, ohne Fehlermeldung**, als die Antworten
250 ms später kamen. (Der echte Treiber ist C und Assembler; dieses Programm ist ein Modell davon, darum sind die Zahlen anders.) Ein Fehler, den man sieht, kostet Zeit.
Was kostet ein Fehler, den niemand sieht, auf einem Laufwerk?

## Übung 6 - die zweite Reparatur, und ein Test, der den Namen verdient

Der zweite Fehler steckt auch in `read_answer`: Ein Müllbyte gilt als Anfang der Antwort, und von da an hat das Leseprogramm nur noch 100 ms Geduld. Ändern Sie ein Wort.
Dann testen Sie mit vielen Verzögerungen:

```sh
python3 sandbox/u32/reader.py 5 50 120 250 400 1000
```

1. Jetzt überall Nullen? Wenn nicht, vergleichen Sie mit Übung 5, Frage 2.
2. Nehmen Sie die *erste* Reparatur wieder heraus und behalten Sie die zweite. Was sagt die Tabelle? Bauen Sie sie wieder ein.
3. Welche Verzögerungen hätten gereicht, um die halbe Reparatur zu entlarven? Welche hätten sie nie gefunden?
4. Beenden Sie den Satz für Ihre Notizen: „Ein Test zeigt nur, dass ..."

## Übung 7 - damit es nicht wieder passiert

Beide Reparaturen machen Verwechslungen selten. Die Antwort selbst sagt immer noch nicht, zu **welcher** Frage sie gehört.

1. Was würden Sie der Frage und der Antwort hinzufügen, damit das Leseprogramm eine verspätete erkennt?
2. In diesem Modell steht die Nummer zufällig im Text des Blocks. Nehmen Sie die zweite Reparatur heraus und lassen Sie `read_block` zusätzlich
   `answer[1:10] == b"block %3d" % n` prüfen. Starten Sie den Test aus Übung 6. Was ist weg, was nicht?
3. Welche Protokolle, die Sie kennen, nummerieren ihre Nachrichten? (B6, Einheit 7)

Danach bauen Sie die zweite Reparatur wieder ein.

## Kontrollfragen

1. „Es fehlen Bytes" und „es sind zu viele Bytes": Warum war dieser Unterschied mehr wert als jede Vermutung?
2. Warum reichte das Protokoll des FujiNet nicht, um den Fehler zu finden?
3. Was ist schlimmer, 168 Wiederholungen oder 14 falsche Blöcke? Warum?
4. Jemand sagt: „Ich habe es geändert, und jetzt sind alle Tests grün." Was fragen Sie?
5. Die Ursache des Echos ist unbekannt. Ist der Fehler behoben? Was schreiben Sie in die Dokumentation?

## Wenn Sie nicht weiterkommen

Einheit 26 für Rahmen und `C0`. Übung 3: Fahren Sie mit dem Bleistift an den Bytes entlang. Übung 5: Setzen Sie `print(line.now, ...)` in `read_answer`.
Die ganze Geschichte mit allen Zahlen (auf Englisch): `../poorman-fujinet-rs232/docs/the-problem.md` - nach Übung 6.
