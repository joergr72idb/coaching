# Einheit 1: Die `make shot`-Schleife

## Das Problem

Die KI hat keine Augen oder Ohren auf dem Desktop. Sie kann ein Atari-Programm übersetzen, aber nicht
sehen, ob das Programm das Richtige tut. Vor dieser Schleife musste jedes Mal ein Mensch hinsehen und
berichten - langsam, und der Grund, warum es die Schleife gibt.

## Die Lösung

Der Emulator läuft ohne Fenster und zeichnet alles auf; die Aufzeichnung wird danach geprüft.

```
KEYS='wait 300; type 1; joy up 12'      <- was ein Mensch drücken würde, mit Timing
        |
        v
tools/keyscript.py                       <- macht daraus die Eingabedatei für atari800:
        |                                   eine Zeile pro Bild (Tasten, Stick, Konsolentasten)
        v
atari800 -playback file                  <- SDL "dummy": kein Fenster, keine Soundkarte,
         -record-video build/shot.avi       aber jedes Bild + der Ton landen im AVI
         -netsio 9996                       FujiNet-PC wie gewohnt daneben
        |                                   (atari800 beendet sich, wenn die Eingabedatei endet)
        v
ffmpeg   -> build/shot.png               <- das letzte Bild als Grafik, die die KI "lesen" kann
```

Drei Punkte:

- **Bildgenau.** `wait 300` = 300 emulierte Bilder (6 s PAL), nicht 6 s Uhrzeit. Dieselben KEYS ergeben
  jedes Mal denselben Lauf - ein Fehler lässt sich wiederholen.
- **Das AVI enthält mehr als das letzte Bild.** `ffmpeg -ss 14 -i build/shot.avi -frames:v 1 x.png`
  nimmt ein Bild bei 14 s (damit wurde geprüft, dass sich der Scroller der Demo bewegt). Die Tonspur
  wurde pro Sekunde vermessen (Lautstärke) - das zeigte, dass die Melodie nach dem 4-taktigen Intro
  einsetzt.
- **Dieselbe Idee, vier Umsetzungen:** C64 über den binären Monitor von VICE (Echtzeit, Timing nach
  Uhrzeit), CPC über die Befehls-API des Emulators, Apple II über ein kleines C-Programm auf der
  Bibliothek von FujiNet Go. Das Makefile-Ziel heißt in jedem Kit `make shot`.

Wo Sie den Code lesen: `../development-kit-atari-xl-and-fujinet/Makefile` (Ziel `shot`) und
`tools/keyscript.py` im selben Kit.

## Übung 1

```sh
cd ../development-kit-atari-xl-and-fujinet
make shot XEX=build/demo.xex FRAMES=300 NETSIO_PORT=9996 WEB_PORT=8002
```

(9996/8002, weil die laufende BBS die Standardports 9997/8000 benutzt.) Öffnen Sie dann
`build/shot.png`.

**Bevor Sie es starten - Vorhersage:** Was wird das Bild bei Bild 300 (6 s) zeigen? Vergleichen Sie mit
dem Bild bei Bild 1200 (`../development-kit-atari-xl-and-fujinet/docs/demo.png` ist ein ähnliches).
Überlegen Sie, was das Demo-Programm in seinen ersten Sekunden tut.

Schreiben Sie die Vorhersage in `notes/01.md`, dann starten Sie.

## Übung 2 (nach 1)

Holen Sie mit ffmpeg drei Bilder aus `build/shot.avi` bei 2 s, 4 s und 6 s und vergleichen Sie sie.
Was ändert sich dazwischen, was nicht?

## Kontrollfrage

Warum ist "bildgenau" (atari800) zum Testen besser als "nach Uhrzeit" (VICE auf dem C64)? Nennen Sie
eine Situation, in der Timing nach Uhrzeit einen Test fehlschlagen lassen könnte, obwohl das Programm
in Ordnung ist.
