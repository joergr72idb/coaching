# Wie es anfing, und wie sich die Arbeit verändert hat

Alles in diesem Kurs ist in etwa drei Monaten gewachsen, von September bis Dezember 2026. Diese
Seite erzählt, wie - denn die Arbeitsweise hat sich genauso verändert wie die Projekte. Die
Daten stammen aus der Geschichte der Repositorys selbst.

## Das erste Projekt: ein Spiel für eine Messe

Am Anfang stand ein Termin. Die *Classic Computing 2026* in Celle war am 10. und 11. Oktober, und
die Idee war ein Lichtrenner-Duell zwischen echten Retro-Computern über WLAN: ein Atari XL mit
FujiNet, ein C64 mit Meatloaf, ein Schneider CPC mit M4-Board. Ein PC zeichnet das Spiel auf
einen Beamer, die alten Rechner lenken.

Die allerersten Versuche liefen mit einem kostenlosen Chat-Assistenten im Browser. Code wurde
aus dem Chat kopiert, in den Emulator getippt oder geladen, getestet, und das Ergebnis in Worten
zurückbeschrieben. Versionen wurden von Hand verwaltet, als Kopien von Dateien.

Am **11. September** wurde das Projekt ein Git-Repository, **Retro Tron Battle**, geschrieben mit
einem KI-Agenten (Claude Code) im Terminal. Die Clients waren **BASIC-Programme**, eins pro
Rechner: Atari BASIC, Commodore BASIC V2, Locomotive BASIC. Testen hieß immer noch: der Trainer an
den echten Rechnern. Programm auf das FujiNet, die SD-Karte des Meatloaf oder das M4 bringen,
starten, hinsehen, berichten. Die Fehler waren Fehler echter Hardware: ein Joystick-Port mit
Geistersignalen, eine BASIC-Variable, die mit einer Systemvariable kollidierte, ein CPC, der
Pfeiltasten als Datenmüll bekam.

Auf der Messe spielten Besucher etwa **100 Duelle**. → Einheit 9

## In die Breite: September bis Anfang November

Das Spiel lief, also änderten sich die Fragen von „läuft es?" zu „was könnte noch laufen?":

- **20. September:** Retro Game Battle, dieselbe Idee mit Spielen als Steckmodule, später mit dem
  Apple II als viertem Rechner. → Einheit 10
- **27. September:** Der Atari XL spricht MQTT mit einem Smart Home, aus BASIC; das
  Diskettenmagazin des Clubs von 1987 wird Byte für Byte gelesen. → Einheiten 11, 12
- **15. Oktober:** NEON GRID, das Duell im Browser. → Einheit 8
- **1. November:** die Blues BBS, eine Mailbox von 1987, wiederbelebt auf einem Atari mit FujiNet.
  → Einheit 6

Getestet wurde jedes Projekt noch von einem Menschen vor einem Bildschirm.

## Der Wendepunkt: der Rechner prüft sich selbst (14. November)

Am **14. November** entstanden vier Entwicklungskits in einem Zug: Atari XL, C64, CPC, Apple II.
Jedes packt einen C-Compiler, einen Emulator und die Netzwerk-Emulation in einen Ordner. Und jedes
hat `make shot`: ein Programm **ohne Fenster** starten und ein Bild des Bildschirms speichern.

Das hat alles verändert. Der KI-Agent konnte jetzt ein Programm bauen, starten, das Bild ansehen
und seine eigenen Fehler beheben, viele Runden pro Minute, ohne einen Menschen dazwischen. Die
Aufgabe des Trainers verschob sich von „jeden Build testen" zu „entscheiden, was gebaut wird, und
das Ergebnis am echten Rechner prüfen". → Einheit 1

Zwei Tage später, am **16. November**, begann dieser Kurs. Die erste Einheit handelte genau von
dieser Schleife.

## C statt BASIC, und ein gemeinsamer Kern (Ende November)

**Quest of the Four** (28. November) war das erste Spiel in **C** mit einem gemeinsamen Kern für
alle Rechner: Die Spiellogik wird einmal geschrieben, jeder Rechner ergänzt nur Bildschirm,
Tastatur und Netzwerk. Dasselbe Spiel hat inzwischen Clients für acht Rechner. → Einheit 7

## Von der Software zur Hardware (ab 29. November)

Manche Rechner haben kein FujiNet. Also war der nächste Schritt, eins zu entwerfen: zuerst für
den CPC, dann für den QL und den Atari ST. Zuerst im Emulator, dann auf dem Steckbrett, gemessen
mit einem Logikanalysator, der am 9. Dezember ankam. Hier sieht die KI nicht mehr alles:
Spannungen, Timing und Lötstellen brauchen einen Menschen mit Multimeter. → B7-B11

## Ein neuer Rechner an einem Tag (Dezember)

Als das Muster bekannt war, kamen neue Kits schnell: der Sinclair QL (5. Dezember), der Atari ST
(7. Dezember), der IBM PC/AT und der ZX Spectrum (8. Dezember). Jedes mit `make shot`, jedes in
der Lage, Quest of the Four zu spielen.

## Der Agent an den Reglern: MCP (9. Dezember)

Als Nächstes bekam jedes Kit einen **MCP-Server**. Der Agent sieht nicht mehr nur
Bilder nach einem Lauf, er kann den laufenden Emulator bedienen: einen Haltepunkt setzen, Speicher
lesen, Tasten drücken, mittendrin ein Bild machen. Das Erste, was so entstand, war eine C64-Demo
mit einem Porträt, einem Lauftext und SID-Musik. → Einheit 16

## Der Kurs wächst über sein Thema hinaus: das Framework (12. Dezember)

Der bisher letzte Schritt zeigt in die andere Richtung: kein neuer Rechner, sondern der Kurs
selbst. Seine Web-App musste nie etwas über Retro-Computer wissen - Lektionen, Notizen, Lösungen
und Trainerblätter funktionieren für jedes Thema. Jetzt ist sie ein Framework: ein leerer Kurs als
Ausgangspunkt, eine Anleitung zum Schreiben von Lektionen von Hand und ein Workshop, in dem andere
einen eigenen Kurs bauen. Was sich übertragen lässt, ist die Methode - vorhersagen, ausprobieren,
vergleichen. → "Ein eigener Kurs" im Menü

## Was sich geändert hat, und was geblieben ist

| | September | Dezember |
|---|---|---|
| Wer testet | der Trainer, bei jedem Build | der Agent, mit `make shot` und MCP; der Trainer auf echter Hardware |
| Sprache | BASIC, ein Programm pro Rechner | C mit gemeinsamem Kern; Assembler, wo es darauf ankommt |
| Versionen | Kopien von Hand, dann Git | Git, Subtrees, ein Repository pro Projekt |
| Rechner | 3 | 8 |
| Ziel | eine Messe | eine Werkbank, Netzwerk-Hardware und ein Kurs |

Geblieben ist: Der Trainer entscheidet, was gebaut wird, besitzt die Rechner und testet auf
ihnen; die KI schreibt den meisten Code. Und Fehler wurden zu Lektionen. Ein Beispiel: Das
Löschen eines alten Projekts machte ein anderes kaputt, das es noch benutzte. Daraus wurde eine
Regel (erst nachsehen, wer einen Ordner benutzt, bevor man ihn entfernt), und Instanzen
auseinanderzuhalten ist Einheit 4.

## Warum diese Seite hier steht

Weil sie zeigt, worum es in diesem Kurs geht. Niemand hat im September acht Rechner und einen
Kurs geplant. Es ist Frage für Frage gewachsen, und jeder Schritt war etwas zum Lernen: über die
Rechner, über Netzwerke und über die Arbeit mit einer KI. Für den Trainer war es auch Lernen, und
es hat viel Spaß gemacht. Das ist der beste Grund, den es gibt.

Siehe auch: [WHY.md](WHY.md), warum dieser Kurs überhaupt Retro-Computer nutzt.
