# Trainerblatt: Einführung

**Ziel:** Die Teilnehmenden kennen die Rechner und wie jeder ins Netz kommt, hatten eine
Netzwerk-Erweiterung in der Hand, wissen, wie der Kurs funktioniert (Grundlagen -> Rechner ->
Units, Notizen, Antworten), haben ein Konto in der Web-App und können die Regeln für die Übungen
mit dem Grund für jede wiedergeben.
**Zeit:** 60 min. **Seite:** [INTRO.md](../INTRO.md)

**Wann:** am ersten Tag, direkt nach dem [WHY](WHY.md)-Termin (60 + 60 min mit Pause). WHY sagt,
*warum* alte Computer; die INTRO sagt, *welche*, *was im Kurs steckt* und *welche Regeln gelten*.

## Vor dem Termin

- **PCs:** auf jedem PC der Teilnehmenden `tools/prepare.sh --setup` (legt jedes Projekt, das der
  Kurs benutzt, neben den Coaching-Ordner und baut die Kits; `--desktop` fügt einen Menüeintrag
  hinzu). Das dauert beim ersten Mal: am Tag vorher machen. Prüfen, dass `tools/machine.sh atari`
  ein Fenster öffnet.
- **Konten, auf jedem PC:** Die Web-App läuft auf jedem PC für sich und lauscht nur auf
  127.0.0.1: Andere PCs erreichen sie nicht, und jeder PC hat seine eigenen Konten und Notizen
  (`data/coaching.sqlite3`). Auf jedem PC `python3 web/serve.py` einmal starten: Beim ersten Start
  fragt es nach Ihrem Trainer-Konto. Dann auf der Trainer-Seite die Konten der Teilnehmenden
  anlegen, die an diesem PC arbeiten (oder `python3 web/serve.py --add-user NAME`). Die Passwörter
  auf Zetteln bereithalten.
- **Fortschritt:** Die Notizen einer Person sehen Sie an dem PC, an dem sie arbeitet, nicht
  zentral. Lassen Sie jede Person am selben PC, sonst bleiben ihre Notizen am anderen zurück.
- **Alles ist öffentlich:** Jedes Repository, das `tools/prepare.sh` holt, ist öffentlich, die neun Kits
  eingeschlossen. Prüfen Sie die Zusammenfassung am Ende von `prepare.sh` auf jedem PC. Projekte, die noch
  nicht öffentlich sind (etwa die neuen FujiNet-Platinen in S5), zeigen Sie von Ihrem eigenen Rechner aus.
- **Kits bei Tags:** `prepare.sh` holt die Kits mit `get-kits.sh` (retro-getting-started), jedes bei
  seinem neuesten Tag, auf einem losgelösten HEAD. Ein Kit, das ein Klon auf einem Branch ist (Ihre
  eigene Entwicklungskopie), wird nur gepullt, nie auf einen Tag gesetzt.

## Mitbringen

- **Netzwerk-Erweiterungen zum Herumgeben:** das FujiNet für den Atari, den Meatloaf für den C64,
  das M4-Board für den CPC. Ausgesteckt, damit man sie in die Hand nehmen und ansehen kann.
- **Einen laufenden Rechner** (der Atari aus dem WHY-Termin reicht), um zu zeigen, wo das FujiNet
  steckt: am SIO-Port, wo das Diskettenlaufwerk sitzt.
- Freiwillig: den Steckbrett-Prototyp für den CPC, als „der hier entsteht gerade".

## Auffrischen

- **Die Rechner in der INTRO:** acht, jeder mit eigener Lektion (S1-S8: Atari 800XL, C64, CPC 6128,
  Apple IIe, Sinclair QL, Atari ST, IBM PC/AT, ZX Spectrum).
- **Wie sie ins Netz kommen** (die Tabelle der INTRO):
  - Atari: FujiNet am SIO.
  - C64: FujiNet oder Meatloaf am IEC, als „Diskettenlaufwerk".
  - Apple IIe: FujiNet am SmartPort.
  - CPC: das M4 am Erweiterungsport.
  - PC: FujiNet an COM1 mit `FUJINET.SYS`.
  - ZX Spectrum: die Spectranet, eine Ethernet-Karte, kein FujiNet.
  - QL und ST: Schnittstellen entstehen hier.
- **FujiNet in einem Satz:** ein ESP32, der gleichzeitig Diskettenlaufwerke, einen Drucker, ein
  Modem und eine Netzwerkkarte spielt. **FujiNet-PC** ist dieselbe Firmware als PC-Programm; die
  Emulatoren benutzen es.
- **Wie der Kurs funktioniert:** Grundlagen B1-B11 der Reihe nach; die Rechner S1-S8 jederzeit
  nach B5; die Units 1-16 setzen die Grundlagen voraus (empfohlene Reihenfolge in der README:
  4, 1, 16, 2, ...). Notizen: *vor* dem Starten vorhersagen.
- **Die Web-App:**
  - Notizen und „erledigt"-Haken werden pro Konto gespeichert (`data/coaching.sqlite3`, nicht in
    Git), Teilnehmende können sich abmelden und später weitermachen.
  - Die Antworten einer Lektion öffnen sich erst, wenn in den Notizen dazu etwas steht.
  - S1-S8 und B10 haben Start-Knöpfe, die den Emulator öffnen.
  - Die Flaggen schalten zwischen Englisch und Deutsch um.
- **Die Regeln und ihre Gründe:**
  - **Nie Port 6502** auf dem PC des Trainers: der eigene Port der BBS. Die Übungen benutzen die
    Testinstanz auf 6503. Einheit 4 ist die Lektion dahinter.
  - **Nie der echte MQTT-Broker** (1883): Er schaltet Dinge in einem echten Haus. Einheit 11 hat
    `tools/fake_broker.py` auf 18830.
  - **Archiv-Images sind nur zum Lesen**: Ein Original-Disk-Image ist vielleicht die letzte Kopie;
    Übungen arbeiten mit Kopien in `sandbox/`.
  - **Übungskopien kommen nach `sandbox/`**, und Übungen schreiben nie `*_results.csv`, die
    Ergebnisse echter Veranstaltungen.
  - **Vorhersagen, dann starten, dann vergleichen**, in `notes/`.
- **„Der meiste Code wurde mit einer KI geschrieben"** steht mit Absicht in der INTRO. Wenn es
  aufkommt: Die STORY-Seite und Einheit 16 sind die Orte, an denen es richtig besprochen wird.

## Der Termin

| min | |
|---|---|
| 0-10 | **Die Erweiterungen herumgeben.** „Was ist das wohl? Wo würde es eingesteckt?" Dann das FujiNet im SIO-Port des laufenden Atari zeigen. |
| 10-20 | **Die Netzwerk-Tabelle:** gemeinsam lesen. Frage zu jeder Zeile: Mit was glaubt der alte Rechner zu reden? (Meistens mit einem Diskettenlaufwerk. Das ist der Trick.) |
| 20-30 | **Die Vergleichstabelle:** Jede Person wählt einen Rechner und findet eine Sache, die anders ist als bei den anderen (CPU, RAM, Sound, wie er Programme speichert). Je ein Satz. |
| 30-40 | **Wie der Kurs funktioniert:** die drei Teile, die Notizen, „erst vorhersagen". Die Konto-Zettel austeilen; alle melden sich an, öffnen B1 und schreiben einen Satz in die Notizen, um zu sehen, wo er landet. |
| 40-52 | **Die Regeln:** vorlesen, und bei jeder fragen „warum gibt es diese Regel wohl?", bevor Sie den Grund nennen. |
| 52-60 | Kontrollfragen: „Wie kommt der C64 ins Netz?", „Wo schreiben Sie Ihre Vorhersage hin, und wann?", „Welchen Port benutzen Sie nie, und warum?" |

## Typische Fehler

- **„FujiNet ist eine WLAN-Karte."** Es ist mehr: Für den Atari ist es gleichzeitig
  Diskettenlaufwerke, ein Drucker, ein Modem und ein Netzwerkgerät. Die Netzwerk-Tabelle zeigt
  das: In den meisten Zeilen steht „als Diskettenlaufwerk".
- **Meatloaf und FujiNet verwechselt.** Beide sitzen am seriellen Bus des C64. Am C64 des Trainers
  steckt der Meatloaf; FujiNet für den C64 braucht eine eigene Firmware. Für den Kurs ist das nicht
  so wichtig, aber sie sollen nicht denken, es sei dasselbe Projekt.
- **Das M4 ist „das FujiNet des CPC".** Ist es nicht. Es ist eine andere Platine mit eigenen
  Befehlen; Einheit 14 zeigt sie. Ein echtes FujiNet für den CPC ist das, was hier entsteht.
- **Die Vorhersage überspringen**, weil „ich probier's einfach". Sagen Sie es am ersten Tag: Die
  Vorhersage ist die Übung. Das Starten ist nur die Prüfung.
- **Zuerst die Antworten lesen.** In der Web-App bleiben sie zu, bis in den Notizen etwas steht.
  Sagen Sie offen, warum: Wer zuerst nachsieht, verschwendet seine eigene Zeit.
- **Port 6503 als „irgendein anderer Port".** Es ist die *Test*instanz. Der Sinn der Regel ist,
  dass zwei Dinge sich nie einen Port teilen. Das ist Einheit 4.

## Woran Sie merken, dass es angekommen ist

- Jede Person kann für zwei Rechner sagen, wie sie ins Netz kommen und wo die Erweiterung steckt.
- Alle sind angemeldet und haben eine Zeile in ihren B1-Notizen.
- Sie können die Port-Regel *mit* ihrem Grund nennen.
