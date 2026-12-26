# Warum Retro-Computer für den Unterricht

Dieser Kurs lehrt Informatik an Rechnern aus den 1980er-Jahren. Das kann wie ein Hobby
aussehen, das aus dem Ruder gelaufen ist. Ist es aber nicht: Diese Rechner sind die besten
Lehrmittel, die wir haben - aus vier Gründen.

## 1. Klein genug, um sie ganz zu verstehen

Einen modernen PC kann niemand ganz verstehen, nicht einmal die Leute, die ihn bauen. Sein
Prozessor hat Milliarden Transistoren, sein Betriebssystem Millionen Zeilen, und zwischen
Ihrem Programm und der Hardware liegt ein Dutzend Schichten, die Sie nie zu sehen bekommen.

Ein Atari 800XL hat 64 KB Speicher, einen Prozessor mit 1,77 MHz und vier eigene Chips. Seine
ganze Speicheraufteilung passt auf eine Seite, Sie können ein Programm Befehl für Befehl
durchgehen und zusehen, wie ein Byte, das Sie geschrieben haben, auf dem Bildschirm
erscheint. **Nichts ist versteckt.** Wenn etwas schiefgeht, liegt die Ursache dort, wo Sie
nachsehen können.

Die Ideen sind dieselben wie heute: Bits und Bytes, Busse, Interrupts, Speicheraufteilung,
Protokolle. Ein Handy macht genau dasselbe, nur ein paar Millionen Mal größer und viel besser
versteckt. Wer es dort lernt, wo es sichtbar ist, erkennt es überall wieder.

## 2. Dokumentiert bis zum letzten Pin

Diese Rechner wurden mit Handbüchern verkauft, die die Hardware erklärten:
Speicheraufteilung, Chip-Register, Schaltpläne, Timing-Diagramme. Die Chips haben
Datenblätter. Vierzig Jahre Begeisterte haben den Rest ergänzt. Die Bibliothek des Trainers
hat mehr als 35 dieser Bücher, von *De Re Atari* bis zum QL Technical Guide.

Darum hat jede Frage in diesem Kurs eine Antwort, die Sie prüfen können: in einem Buch, in
einem Datenblatt oder mit einem Logikanalysator am echten Rechner. „Das ist halt so" müssen
Sie nie als Antwort hinnehmen.

## 3. Echte Projekte statt Spielbeispiele

Alles, was Sie hier lernen, stammt aus echten Projekten, die auf echten Rechnern laufen und
von echten Menschen gespielt wurden: Spiele für Computer-Ausstellungen, eine Mailbox,
Netzwerk-Erweiterungen, die gerade noch gebaut werden. Die Units nehmen sie auseinander:
echter Code, echte Bytes, echte Fehler. Und auch der Trainer lernt noch: Die FujiNet-Ports
unten entstehen, während Sie den Kurs machen, und werden zu Lektionen, sobald sie passieren -
Fehler inklusive.

## 4. Ein guter Ort, um zu lernen, wie KI das Handwerk verändert

Der meiste Code in diesen Projekten wurde mit einem KI-Programmierassistenten geschrieben,
gesteuert und getestet vom Trainer. Auf einem Retro-Rechner lässt sich jeder Schritt davon
von Hand prüfen: Die KI behauptet, ein Byte geht an Adresse `$D40A` - und Sie können
nachsehen. Unit 16 zeigt, wie die Arbeitsweise gewachsen ist, vom Kopieren aus einem Chat
bis zu einem Agenten, der den Emulator selbst bedient. Die Lehre ist bei jedem Schritt
dieselbe: **Code, den Sie nicht selbst getippt haben, müssen Sie trotzdem verstehen.**

## Wie alles zusammenpasst

Die Projekte bilden vier Schichten. Jede Schicht gibt der darüber einen Grund, zu existieren.

```
  4  MENSCHEN           dieser Kurs: Grundlagen, die Rechner, Projekt-Units, Trainerblätter
                                               |
  3  DINGE IM NETZ      Spiele: Retro Tron Battle, Retro Game Battle, Quest of the Four, NEON GRID
                        Reden: Blues BBS, CPC TELNET, Atari XL MQTT
                        Zeigen: Demos (retro-demos), die TNFS-Freigabe mit allen Clients
                                               |
  2  DIE VERBINDUNG     vorhandene Erweiterungen: FujiNet (Atari, Apple II, C64), Meatloaf (C64),
                                                  M4 (CPC), Spectranet (ZX Spectrum)
                        hier gebaut:              FujiNet für den CPC, den QL, den Atari ST
                                               |
  1  DIE WERKBANK       8 Entwicklungskits: Atari XL, C64, CPC, Apple II, Sinclair QL,
                        Atari ST, PC (DOS), ZX Spectrum - jedes mit Compiler, Emulator,
                        FujiNet-Emulation, `make shot` und einem MCP-Server
                        + die Bibliothek (Handbücher, Datenblätter)
```

- **Die Werkbank** lässt Sie (oder eine KI) ein Programm bauen, starten und das Ergebnis sehen.
- **Die Verbindung** bringt Rechner ins heutige Netz, die nie eines hatten.
- **Die Dinge im Netz** beweisen, dass es funktioniert: dasselbe Spiel auf sehr
  unterschiedlichen Rechnern, die dasselbe Protokoll sprechen.
- **Der Kurs** erklärt jede Schicht, damit Menschen sie selbst ändern, debuggen und erklären
  können.

Wie das alles gewachsen ist, von einem Spiel für eine Messe bis zu diesem Kurs: [STORY.md](STORY.md).

Wo welches Projekt behandelt wird: siehe die Tabelle in der [INTRO.md](INTRO.md) und den Plan
in der [README.md](README.md).

## Das Ziel, auf das alles zeigt

**Eine Partie Quest of the Four auf echter Hardware, mit mindestens einem Rechner, der über
ein hier gebautes FujiNet online ist.**

Dieser eine Abend braucht jede Schicht: Die Kits bauen die Clients, die TNFS-Freigabe liefert
sie aus, die selbstgebaute Schnittstelle trägt die Bytes, und der Kurs erklärt, wie. Es ist
auch ein gutes Abschlussprojekt: Schreiben Sie einen kleinen eigenen Client für einen Rechner,
und spielen Sie mit.
