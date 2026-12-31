# Einheit 33: Vier Drähte - ein FujiNet für die serielle Schnittstelle bauen

Zwei fertige Platinen, vier Drähte und ein USB-Kabel: Das ist ein ganzer Netzwerkadapter für einen Computer aus den 1990ern. In dieser Einheit
bauen Sie einen. Sie überlegen auf Papier, warum die Drähte dorthin gehören, wo sie hingehören, sehen nach, was das Flash-Werkzeug schreibt, *bevor* Sie es
schreiben lassen, lesen das Protokoll der Platine wie ein Arzt eine Krankenakte und bringen sie ins Netz. Antworten kommen in `notes/33.md`.

**Wann:** nach B7 (Spannungen), B9 (Regeln am Tisch) und Einheit 26 (serielle Leitungen). Sie brauchen den Ordner `../poorman-fujinet-rs232`.
Je Gruppe: eine Freenove-ESP32-S3-WROOM-Platine **N16R8**, ein MAX**3**232-Modul mit DB9-Buchse, vier Steckdrähte, ein USB-Kabel, ein Multimeter. Ohne
Hardware gehen immer noch die Übungen 1, 2, 4 und 7. Übung 6 braucht einen alten PC mit serieller Schnittstelle, einer für alle reicht. Bleiben Sie für alle Befehle im
Kursordner.

## Die Teile

```sh
ls ../poorman-fujinet-rs232 ../poorman-fujinet-rs232/firmware/bin
```

```
 alter PC          MAX3232-Modul               ESP32-S3-Platine             Ihr Netz
 COM1  ==========  RS232 | 3,3 V  -----------  seriell | WLAN  ))))))))))  Router
       -12 / +12 V       |        vier Drähte          |
```

Auf dem ESP32-S3 läuft die FujiNet-Firmware. Er spricht auf der einen Seite WLAN und auf der anderen eine serielle Schnittstelle. Das Modul in der Mitte ändert
nur Spannungen, kein einziges Bit am Inhalt.

## Übung 1 - zuerst auf Papier

Sehen Sie sich die Zeichnung `../poorman-fujinet-rs232/docs/images/wiring.png` erst an, **nachdem** Sie geantwortet haben:

1. Die serielle Schnittstelle eines PCs sendet eine 1 als negative und eine 0 als positive Spannung, bis zu 12 V. Was passiert mit einem Pin des ESP32-S3, der das direkt bekommt? (B7)
2. Das Modul arbeitet von 3 V bis 5,5 V. Sein Ausgang ist so hoch wie seine Versorgung. Warum **muss** VCC hier an 3V3, obwohl es auch mit 5 V liefe?
3. Ein `MAX232` ohne die 3 sieht genauso aus. Warum ist er hier falsch?
4. Die Platine sendet auf GPIO 42 und empfängt auf GPIO 47. Die Pins des Moduls heißen TXD und RXD. „TXD" aus wessen Sicht? Finden Sie zwei Antworten und
   sagen Sie, wie Sie herausfinden, welche für Ihr Modul stimmt.
5. Ein Nullmodemkabel ist nicht nötig. Was sagt das über die Rolle, die das FujiNet spielt: noch ein PC, oder ein Modem?

## Übung 2 - was wird überschrieben? (nur lesen)

Bevor Sie ein Programm auf einen Chip schreiben lassen, finden Sie heraus, was es schreibt. Lesen Sie `../poorman-fujinet-rs232/tools/flash.sh`: vier Dateien, vier
Adressen. Dann lassen Sie den Computer die Karte zeichnen:

```sh
mkdir -p sandbox/u33
cat > sandbox/u33/table.py <<'END'
"""What lies where in the board's flash, and what does flash.sh write there?"""
import os, struct
BIN = "../poorman-fujinet-rs232/firmware/bin/"
print("the board's partition table")
for i, entry in enumerate(struct.iter_unpack("<2sBBII16sI", open(BIN + "partitions.bin", "rb").read())):
    magic, kind, sub, start, size, name, flags = entry
    if magic != b"\xaa\x50":
        break
    print("   %-8s %06X to %06X  %5d KB" % (name.rstrip(b"\0").decode(), start, start + size - 1, size // 1024))
print("what flash.sh writes")
for start, name in (0, "bootloader"), (0x8000, "partitions"), (0x10000, "firmware"), (0xA70000, "littlefs"):
    size = os.path.getsize(BIN + name + ".bin")
    print("   %-10s %06X to %06X  %5d KB" % (name, start, start + size - 1, size // 1024))
END
python3 sandbox/u33/table.py
```

1. Welchen Teil des Flash-Speichers beschreibt `flash.sh` **nicht**? (Es sind zwei.)
2. Bis zum 31.12.2026 stand im Kommentar des Skripts „Everything that was on the board is overwritten". Stimmte das? Wie würden Sie es schreiben?
3. Wie groß darf die Firmware werden, bis sie nicht mehr passt?
4. Bevor Sie eine Platine flashen, die nicht leer ist: Was tun Sie zuerst, und warum?

Vergleichen Sie mit Ihren Nachbarn, bevor Sie weitermachen.

## Übung 3 - flashen

Das Modul ist noch nicht angeschlossen. Stecken Sie das USB-Kabel in die Buchse mit der Aufschrift **UART** oder **COM**. Suchen Sie den Port, dann flashen Sie:

```sh
ls /dev/ttyACM* /dev/ttyUSB*
../poorman-fujinet-rs232/tools/flash.sh /dev/ttyACM0
```

(Ein anderer Port oder ein Mac: den Namen hinter den Befehl schreiben.) Es dauert etwa eine Minute. Welche Zeile beweist, dass im Chip wirklich steht, was geschickt wurde? Vier
solche Zeilen müssen da sein.

## Übung 4 - das Protokoll lesen

Die Platine erzählt ihre Geschichte über dasselbe USB-Kabel. Dieses Programm startet sie neu und hört zu:

```sh
cat > sandbox/u33/log.py <<'END'
"""Restarts the board and shows its log for some seconds. Lines with a password are left out."""
import re, sys, time
import serial
port, seconds = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 15
s = serial.Serial()
s.port, s.baudrate, s.timeout, s.dtr, s.rts = port, 460800, 0.5, False, False
s.open()
s.rts = True; time.sleep(0.2); s.rts = False        # RTS is wired to the reset
end, log = time.time() + seconds, b""
while time.time() < end:
    log += s.read(4096)
for line in re.sub(r"\x1b\[[0-9;]*m", "", log.decode("latin1")).splitlines():
    if line.isprintable() and line.strip() and not re.search("pass|psk", line, re.I):
        print(line[:110])
print("--- %d bytes, started %d times" % (len(log), log.count(b"Started @")))
END
P=$(cd ../poorman-fujinet-rs232 && pwd)
"$P/build/venv-flash/bin/python" sandbox/u33/log.py /dev/ttyACM0
```

Keine Platine? Dann nehmen Sie dieses hier. Es stammt von einer echten Platine, gekürzt und mit geänderten Namen:

```
FujiNet v1.6.2-dev 2026-06-18 09:35:40 (RS232) Started @ 11
Starting heap: 8552228
LittleFS mounted.
E (280) vfs_fat_sdmmc: sdmmc_card_init failed (0x108).
SD mount failed with code #264, "ESP_ERR_INVALID_RESPONSE"
fnConfig::load read 176 bytes from config file
RS232 SETUP: Baud rate: 19200
Setup complete @ 479 (468ms)
WiFiManager::start() complete
```

1. Welche Zahl sagt, dass die 8 MB Zusatzspeicher (PSRAM) da sind?
2. Zwei Zeilen sehen wie Fehler aus. Sind es welche? Was fehlt?
3. Wie lange dauert der Start? Wie oft ist sie gestartet? Was stünde in der letzten Zeile des Programms, wenn die Platine immer wieder neu startete?
4. Das Protokoll endet mit dem WLAN, ohne ein Wort von einer Verbindung. Warum ist das an dieser Stelle richtig?

## Übung 5 - ins Netz

```sh
../poorman-fujinet-rs232/tools/wifi.sh /dev/ttyACM0
```

Das Passwort wird nicht angezeigt und kommt nur auf die Platine. Nehmen Sie das Netz, das Ihnen die Trainerin oder der Trainer dafür gibt. Dann starten Sie das Protokollprogramm aus Übung 4 noch einmal.

1. Finden Sie: die Verbindung, die IP-Adresse der Platine, die Uhrzeit aus dem Internet.
2. Öffnen Sie die Adresse im Browser. Welche Baudrate ist eingestellt? Welche Firmware-Version? Passt sie zum Protokoll?
3. `rssi: -57` ist die Signalstärke. -65 ist schwächer, -80 ist schlecht. Legen Sie die Hand um das Antennenende der Platine und starten Sie sie neu. Was ändert sich?
4. Sie wollen Ihr Protokoll in ein Forum stellen und um Hilfe bitten. Was nehmen Sie vorher heraus? (Unser Programm lässt schon einige Zeilen weg. Warum sollten Sie sich darauf nicht verlassen?)

## Übung 6 - vier Drähte, ein PC

**USB-Kabel heraus. PC aus.** Verdrahten Sie wie in der Zeichnung, dann gehen Sie vor wie in B9:

1. **Ohne Strom:** jeden Draht von Ende zu Ende durchpiepsen. Dann: Gibt es einen Kurzschluss zwischen 3V3 und GND?
2. Eine zweite Person vergleicht jeden Draht mit der Tabelle. Nie die, die verdrahtet hat.
3. **USB hinein, PC noch nicht verbunden:** Messen Sie am Modul VCC gegen GND. Was muss dort stehen? Was tun Sie, wenn es 5 V sind?
4. Jetzt die DB9-Buchse an den PC, und den PC mit der Startdiskette `../poorman-fujinet-rs232/disk/fujinet-dos.img` einschalten (wie man sie schreibt: im README dort). Wählen Sie die
   Geschwindigkeit, die auf der Webseite eingestellt ist.
5. Es kommt nichts an? Welche **zwei** Drähte dürfen Sie tauschen, ohne etwas kaputt zu machen? Welche zwei nie?

Dann machen Sie absichtlich einen Fehler: Wählen Sie im Startmenü 115200, während das FujiNet auf 19200 steht. **Erst voraussagen:** ein Fehler, Unsinn oder Stille? Danach
zurückstellen.

## Übung 7 - die Platine, die ewig startete

Als die erste dieser Platinen geflasht war, startete sie, hielt an, startete wieder, ohne Ende. Das Flash-Werkzeug hatte Erfolg gemeldet. Die
Fakten:

| | |
|---|---|
| 1 | Alle Teile wurden geschrieben, alle Prüfsummen stimmten. |
| 2 | Dieselbe Platine lief vorher mit anderer Firmware. |
| 3 | Außer dem USB-Kabel war nichts angeschlossen. |
| 4 | Der Name sagt `N16R8`: 16 MB Flash, 8 MB PSRAM. Das PSRAM eines R8 ist mit **acht** Datenleitungen angeschlossen. |
| 5 | Für diese Platine gab es im Quelltext keine eigene Einstellungsdatei; der Build nahm also den Standard: PSRAM mit **vier** Leitungen. |

1. Welche Tatsache entlastet Kabel und Flash-Werkzeug? Welche die Platine?
2. „Das Flash-Werkzeug sagt OK": Was genau hat es geprüft, und was nicht?
3. Finden Sie in `../poorman-fujinet-rs232/firmware/build.sh` die Zeile, die das heute verhindert, und den Kommentar darüber. Was täte die nächste Person
   ohne den Kommentar?

## Kontrollfragen

1. Was ändert der MAX3232, und was ändert er nicht?
2. Warum gehört VCC an 3V3, obwohl das Modul 5 V verträgt?
3. Nennen Sie drei Dinge, die `flash.sh` über Ihre Platine nicht wissen kann.
4. Im Protokoll steht eine IP-Adresse, aber der PC sieht kein Laufwerk. Was funktioniert nachweislich, was nicht?
5. In welcher Reihenfolge testen Sie: PC, Drähte, Versorgung, WLAN, Firmware? Warum?

## Wenn Sie nicht weiterkommen

B7 für Pegel, B9 für die Reihenfolge am Tisch. In `../poorman-fujinet-rs232/README.md` stehen die Teile, die Verdrahtung und die Grenzen (auf Englisch). Sagt der PC
`Serial port is 8250` und bleibt stehen, ist seine COM-Schnittstelle im Setup abgeschaltet. Geht etwa die Hälfte der Antworten schief, sind Sie dem Fehler aus
[Einheit 32](32-junk-on-the-line.md) begegnet.
