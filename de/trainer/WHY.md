# Trainerblatt: Warum Retro-Computer für den Unterricht

**Ziel:** Die Teilnehmenden können die vier Gründe in eigenen Worten nennen, an einem Beispiel
zeigen, dass auf einem alten Rechner „nichts versteckt ist", und jedes Projekt des Kurses einer der
vier Schichten zuordnen. **Zeit:** 60 min. **Seite:** [WHY.md](../WHY.md)

**Wann:** der erste Termin, vor oder zusammen mit der [INTRO.md](../INTRO.md). Sie beantwortet die
Frage, die jede neue Gruppe stellt („warum alte Computer?"), und die Schichten-Karte ist das Bild,
auf das sie den ganzen Kurs über zurückkommen. Am Ende wieder aufgreifen: Können sie die Karte
selbst ausfüllen?

## Mitbringen

- **Einen echten Rechner**, am besten den Atari mit FujiNet: eingeschaltet, im BASIC.
- **Ein Handy** (Ihr eigenes) für den Vergleich im Einstieg.
- **Ein Buch aus der Bibliothek**, aufgeschlagen bei der Speicheraufteilung: *De Re Atari* oder
  das Atari Profibuch.
- **PCs**, auf denen `tools/machine.sh atari` läuft (der Atari in einem Fenster, im BASIC).
- **Die Projektkarten:** [story-cards.pdf](story-cards.pdf) drucken, Seiten 1-3, und schneiden (für
  den Geschichte-Termin später aufheben). Zwei Karten sind keine Projekte: *Classic Computing 2026*
  (eine Veranstaltung) und *der Logikanalysator* (ein Werkzeug). Gut zum Diskutieren: welche
  Schicht, wenn überhaupt?

## Auffrischen

- **Die vier Gründe:** klein genug, um sie ganz zu verstehen; dokumentiert bis zum letzten Pin;
  echte Projekte statt Spielbeispiele; ein guter Ort, um zu prüfen, was eine KI geschrieben hat.
- **„Nichts ist versteckt" in einer Zeile Atari BASIC:**
  `POKE PEEK(88)+256*PEEK(89),33` setzt ein „A" in die linke obere Ecke des Bildschirms.
  - 88/89 ist SAVMSC, die Adresse des Bildschirmspeichers (Low-Byte, High-Byte: Little-Endian, B3).
  - 33 ist der **Bildschirmcode** von „A", nicht sein ATASCII 65: Bildschirmcode = ATASCII - 32
    für Buchstaben (die ganze Regel steht in B10).
  - Das „A" landet in Spalte 0, links vom Rand des Editors (LMARGN = 2: dorthin geht der Cursor
    nie). Es bleibt also stehen, auch mit dem READY direkt darunter, bis der Bildschirm rollt. Im
    Emulator ausprobiert am 10.12.2026. Gute Anschlussfrage: Warum sieht man in dieser Spalte nie
    Text?
- **`$D40A`** auf der Seite ist WSYNC, ein ANTIC-Register: Wer hineinschreibt, lässt die CPU bis
  zum Ende der aktuellen Bildzeile warten. Ein gutes Beispiel, weil es in jedem Buch steht und
  leicht zu prüfen ist.
- **Die vier Schichten:**
  - **Werkbank:** die 8 Kits, die Bibliothek;
  - **Verbindung:** FujiNet, Meatloaf, M4, Spectranet und die hier gebauten Schnittstellen;
  - **Dinge im Netz:** Spiele, BBS, Telnet, MQTT, Demos, die TNFS-Freigabe;
  - **Menschen:** dieser Kurs.
  Faustregel zum Einordnen: Was braucht es darunter, und was wäre ohne es darüber sinnlos?
- **Grenzfälle**, die Teilnehmende ansprechen (beides gute Antworten, wenn sie es begründen):
  FujiNet-PC ist die *Verbindung*, läuft aber *auf der Werkbank* (emuliert); die TNFS-Freigabe ist
  ein *Ding im Netz*, liefert aber die Clients aus, die die *Werkbank* gebaut hat.
- **Das Ziel** am Ende der Seite (eine Quest-Partie auf echter Hardware mit einem selbstgebauten
  FujiNet) ist das Ziel des Trainers. Für die Teilnehmenden ist es ein Angebot: ein kleiner eigener
  Client als Abschlussprojekt.

## Der Termin

| min | |
|---|---|
| 0-10 | **Einstieg:** das Handy in einer Hand, die Speicheraufteilung des Atari im Buch in der anderen. „Welches von beiden könnten Sie ganz verstehen? Wie lange würde das dauern?" |
| 10-25 | **Grund 1 live:** am echten Atari die `POKE`-Zeile tippen. Vor Return fragen: „Was wird passieren?" Dann macht es jeder in `tools/machine.sh atari` und ändert 33 in eine andere Zahl. |
| 25-35 | **Gründe 2-4:** die Abschnitte der Seite gemeinsam lesen. Bei Grund 2 SAVMSC (88/89) im Buch suchen: die Behauptung von eben, gedruckt geprüft. |
| 35-50 | **Die Karte:** die vier Schichten an die Tafel. Die Teilnehmenden legen die Projektkarten in die Schichten und sagen bei jeder, was sie darunter braucht. |
| 50-60 | Kontrollfragen, je ein Satz: „Warum alte Computer?" und „In welcher Schicht fangen Sie an?" |

## Typische Fehler

- **„Alt heißt veraltet, also nutzlos."** Fragen Sie, was ein Handy auf der Ebene von Bits, Bytes,
  einem Bus, einem Bildschirmspeicher anders macht als der Atari. Im Prinzip nichts: Es ist nur
  größer und versteckter.
- **65 für „A" tippen.** Das ist ATASCII. Im Bildschirmspeicher stehen Bildschirmcodes. Ein guter
  Fehler: Das falsche Zeichen erscheint, und das Buch erklärt, warum.
- **Das „A" rollt weg.** Wenn der Bildschirm voll ist, schiebt jede neue Zeile alles nach oben,
  auch das „A". Bildschirm löschen (Shift+Clear) und noch einmal.
- **Nach Schwierigkeit einordnen:** Die FujiNet-Hardware liegt nicht „über" den Spielen, weil sie
  schwerer ist. Die Frage ist, was wovon abhängt.
- **Grund 4 als „der KI kann man nicht trauen".** Gemeint ist das Gegenteil: Auf diesen Rechnern
  *kann* man es prüfen, also muss man nicht blind vertrauen.

## Woran Sie merken, dass es angekommen ist

- Jeder nennt mindestens zwei der vier Gründe ohne die Seite.
- Sie können die `POKE`-Zeile erklären: wohin 88/89 zeigt, und warum 33.
- Jede Karte liegt in einer Schicht, und bei mindestens einer können sie sagen, was sie darunter
  braucht.
