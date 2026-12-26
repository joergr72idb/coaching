# Trainerblatt: Wie es anfing, und wie sich die Arbeit verändert hat

**Ziel:** Die Teilnehmenden können die Projekte in die richtige Reihenfolge bringen, bei jedem
Schritt sagen, was sich an der Arbeitsweise geändert hat (wer testet, welche Sprache, was die KI
sehen kann), und benennen, was immer noch einen Menschen braucht.
**Zeit:** 90 min. **Seite:** [STORY.md](../STORY.md)

**Wann:** am besten nach Einheit 1 (sie kennen `make shot`), als Termin, der die Projekte
verbindet. Geht auch als erster Termin im Kurs, gekürzt auf Einstieg und Zeitleiste (45 min).

## Mitbringen

- **Den Atari mit FujiNet** und den Client von Retro Tron Battle (`retro-tron-battle/clients/atari/`),
  am besten gegen einen zweiten Rechner oder einen Bot. Der Rechner von der Messe ist der beste
  Einstieg, den es gibt.
- **Die Projektkarten:** [story-cards.pdf](story-cards.pdf) drucken (Seiten 1-3, 17 Karten, an den
  gestrichelten Linien schneiden; ein Satz pro Gruppe; die leeren Felder auf Seite 3 sind
  Blankokarten für alles, was einer Gruppe fehlt). Jede Karte hat einen Namen, eine Zeile, was
  es ist, und wo man es prüft, aber kein Datum. Seite 4 ist die Lösungsliste für Sie. Erzeugt mit
  `python3 tools/story_cards.py`, das auch den englischen Satz druckt. Karten aufheben: Der
  WHY-Termin benutzt sie wieder.
- **PCs** mit vorbereitetem Kurs (`tools/prepare.sh --setup`), damit die Repositorys neben dem
  Coaching-Ordner liegen.

## Auffrischen

- **Die Daten** (erster Commit jedes Repositorys, `git log --reverse`):

  | Datum | Schritt |
  |---|---|
  | Anfang Sept. 2026 | erste Versuche mit einem Browser-Chat; 4./5. Sept. erste Server-Builds auf einem Windows-Notebook (Fotos in der README von RTB) |
  | 11. Sept. | Repository Retro Tron Battle: Server + BASIC-Clients für Atari, C64, CPC |
  | 20. Sept. | Retro Game Battle (Spiele als Steckmodule) |
  | 27. Sept. | Atari XL MQTT, ACC Pokey |
  | 10.-11. Okt. | Classic Computing 2026 in Celle, etwa 100 Duelle |
  | 15. Okt. | NEON GRID |
  | 1. Nov. | Blues BBS |
  | 14. Nov. | die vier Kits mit `make shot` (Atari XL, C64, CPC, Apple II) |
  | 16. Nov. | dieser Kurs (Einheit 1) |
  | 28. Nov. | Quest of the Four, C mit gemeinsamem Kern |
  | 29. Nov. | FujiNet für den CPC (Hardware) |
  | 5.-8. Dez. | Kits für QL, ST, PC, ZX Spectrum |
  | 9. Dez. | MCP in jedem Kit; der Logikanalysator läuft; die erste Demo mit MCP |
  | 12. Dez. | das Coaching-Framework: die Web-App des Kurses für andere Themen |

- **Größe, damals und heute:** Der ganze Atari-Client von Retro Tron Battle ist ein BASIC-Programm
  mit 91 Zeilen. Der Atari-Client von Quest of the Four ist der gemeinsame Kern
  (`clients/common/quest_core.c`, 677 Zeilen, auf jedem Rechner gleich) plus
  `clients/atari/platform.c` (249 Zeilen, nur Atari).
- **Die Hardware-Fehler** aus dem September, gut für Fragen: Joystick-Geistersignale am C64 (Port 1
  teilt Leitungen mit der Tastatur, ein Phantom-Tastendruck verdarb die PIN-Eingabe; die Lösung war Port 2), die C64-BASIC-Variable `TI` (die Systemuhr) als normale Variable benutzt, der CPC,
  der nach `RUN` Pfeiltasten als Datenmüll bekam. Keiner davon zeigt sich auf einem Emulator-Bild.
- **Der Fehler, der zur Regel wurde:** Ein alter Projektordner wurde gelöscht, während die BBS noch
  Dateien daraus benutzte. Regel seitdem: erst nachsehen, wer einen Ordner benutzt, bevor man ihn
  entfernt. Einheit 4 ist die andere Hälfte: Instanzen, die nichts teilen.
- **Was die KI nicht sieht:** Spannungen, Timing auf dem Bus, eine kalte Lötstelle, wie sich ein
  Joystick anfühlt, ob Besucher auf einer Messe den Bildschirm verstehen. Darum sind die
  Hardware-Lektionen (B7-B11) mit dem Trainer.

## Der Termin

| min | |
|---|---|
| 0-10 | **Einstieg:** eine Runde Retro Tron Battle auf dem echten Atari. „Das war das erste Projekt. Wie wurde es wohl getestet?" Vermutungen sammeln. |
| 10-25 | **Zeitleiste:** Gruppen legen die Karten in eine Reihenfolge, geschätzt. Dann prüft jede Gruppe zwei oder drei mit `git -C ../<repo> log --reverse --format='%ad %s' --date=short \| head -3` und schiebt die Karten um. |
| 25-40 | **Die Seite gemeinsam lesen**, Abschnitt für Abschnitt, gegen die Karten auf dem Tisch. Bei jedem Abschnitt: „Wer testet jetzt?" |
| 40-60 | **Damals und heute im Code:** den BASIC-Client und den Quest-Atari-Client nebeneinander öffnen. Zeilen zählen (`wc -l`). Frage: Wenn das Spiel auf einen neunten Rechner soll, was muss man jeweils schreiben? |
| 60-75 | **Was braucht noch einen Menschen?** Liste an der Tafel, in zwei Spalten: was der Agent selbst prüfen kann (mit `make shot`, mit MCP) und was nicht. Die Fehler aus dem September als Beispiele. |
| 75-90 | Kontrollfragen, je ein Satz: „Was hat sich am meisten geändert?" und „Was hat sich nicht geändert?" |

## Typische Fehler

- **„Die KI hat alles gemacht."** Die Seite sagt, was geblieben ist: Jemand entscheidet, was gebaut
  wird, besitzt die Rechner und testet auf ihnen. Fragen Sie: Wer hat den Pfeiltasten-Müll am CPC
  bemerkt, und wie?
- **„Das war so geplant."** War es nicht. Jeder Schritt kam aus einer Frage, die der vorige
  aufgeworfen hat. Genau darum geht es auf der Seite, und das darf man laut sagen.
- **Die Tabelle als „BASIC schlecht, C gut" lesen.** BASIC war im September die richtige Wahl: Es
  ließ sich auf jedem Rechner tippen oder laden, ohne Toolchain. C brauchte erst die Kits.
- **Zeitleiste nach Schwierigkeit geschätzt:** Gruppen legen oft die Hardware oder das
  Browserspiel nach vorn. Gut so - die Prüfung mit `git log` ist die Lektion.
- **`make shot` und MCP verwechseln:** `make shot` startet ein Programm und liefert am Ende ein
  Bild; mit MCP bedient der Agent den laufenden Rechner (Haltepunkte, Speicher, Tasten). Einzelheiten
  in Einheit 16.

## Woran Sie merken, dass es angekommen ist

- Sie können den Wendepunkt nennen (14. November, `make shot`) und in einem Satz sagen, warum er
  wichtig war: Der Agent kann seine eigene Arbeit prüfen.
- Sie legen die meisten Karten ohne die Seite richtig.
- In der Spalte „braucht einen Menschen" steht mindestens eine Hardware-Sache und eine menschliche
  Sache (Spieler, eine Messe, eine Entscheidung).
