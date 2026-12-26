# Einheit 11: Atari XL MQTT - ein Protokoll von Hand sprechen, Byte für Byte

Drücken Sie am Atari RETURN, und Home Assistant sieht einen Sensor zwischen `ON` und `OFF` umschalten.
FujiNet kann HTTP, TCP und mehr, aber **kein MQTT**. Also öffnet das Atari-BASIC-Programm eine
einfache TCP-Verbindung zum Broker und schreibt die MQTT-Pakete selbst, mit `PUT #1,<byte>`. Diese
Einheit liest diese Bytes, wie es ein Broker täte, und baut dann Ihr eigenes Paket. Antworten kommen
nach `notes/11.md`.

Code: `../atari-xl-mqtt/atari/mqtt_toggle.bas` (40 Zeilen), `docs/protocol.md` (jedes Byte erklärt),
`homeassistant/configuration.yaml`.

**Sicherheit:** Die Übungen senden an einen *Schein*-Broker auf diesem PC (`tools/fake_broker.py`, Port
18830). Er gibt nur aus. Der echte Broker (Port 1883) versorgt Home Assistant - ein Paket dorthin könnte
in einem Haus etwas Echtes schalten.

## Die Idee: Ein Protokoll sind einfach verabredete Bytes

```
RETURN gedrückt ->  OPEN #1,12,0,"N:TCP://<broker>:1883/"     FujiNet öffnet eine TCP-Verbindung
                    PUT #1,16  PUT #1,29 ... (31 Bytes)        CONNECT: "Ich bin testuser, Passwort atari"
                    PUT #1,49  PUT #1,11 ... (13 Bytes)        PUBLISH: Topic "AtariXL" = "ON", behalten
                    CLOSE #1                                   auflegen
```

Jedes MQTT-Paket beginnt gleich:

```
Byte 1: Pakettyp (obere 4 Bits) + Flags (untere 4)     16 = 0x10 = CONNECT, 49 = 0x31 = PUBLISH + RETAIN
Byte 2: Restlänge - wie viele Bytes folgen
dann:   die Felder des Pakets; Zeichenketten als [Länge oben][Länge unten][die Zeichen]
```

## Übung 1 - seien Sie der Broker (Papier)

Nehmen Sie die Zeilen 140-149 von `mqtt_toggle.bas` (das CONNECT) und entschlüsseln Sie sie, ohne in
`protocol.md` zu schauen:

1. Bytes 1 und 2: welches Paket, und wie viele Bytes folgen? Zählen Sie sie im Listing - stimmt es?
2. Bytes 3-8: eine Zeichenkette. Wie lang, und was steht darin? (77 = `M` - eine ASCII-Tabelle hilft.)
3. Byte 10 ist 194. Schreiben Sie es binär. MQTT sagt: Bit 7 = Benutzername folgt, Bit 6 = Passwort
   folgt, Bit 1 = Clean Session. Welche sind gesetzt?
4. Finden Sie Benutzernamen und Passwort, mit ihren Längenbytes.

Prüfen Sie jetzt mit `protocol.md`. Machen Sie dann dasselbe für das PUBLISH "ON" (Zeilen 220-223).

## Übung 2 - zusehen, wie die Bytes ankommen

Starten Sie den Schein-Broker:

```sh
cd ~/retro/coaching
python3 tools/fake_broker.py                  # terminal 1, Ctrl+C to stop
```

Senden Sie genau, was der Atari sendet, aus Python (Terminal 2):

```sh
python3 - <<'EOF'
import socket
connect = [16,29,0,4,77,81,84,84,4,194,0,60,0,0,0,8,116,101,115,116,117,115,101,114,0,5,97,116,97,114,105]
on      = [49,11,0,7,65,116,97,114,105,88,76,79,78]
s = socket.create_connection(("127.0.0.1", 18830))
s.sendall(bytes(connect + on))
print("broker answered:", list(s.recv(4)))
s.close()
EOF
```

1. **Erst vorhersagen:** Was wird der Schein-Broker für jedes Paket ausgeben?
2. Der Broker hat `[32, 2, 0, 0]` geantwortet (CONNACK, "angenommen"). Liest das Atari-Programm diese
   Antwort jemals? Was würde ihm entgehen, wenn das Passwort falsch wäre?
3. Ändern Sie die Liste `on` in das "OFF"-Paket aus dem Listing (Zeilen 190-193) und senden Sie es.
   Welches Byte ist außer den Nutzdaten anders - und warum?

## Übung 3 - Ihr eigenes Paket bauen

Bauen Sie ein PUBLISH für das Topic `Coaching` mit den Nutzdaten `HELLO`, mit RETAIN, QoS 0.

1. Rechnen Sie zuerst jedes Byte auf Papier aus: Typbyte, Restlänge, Topic-Länge (zwei Bytes), Topic,
   Nutzdaten.
2. Senden Sie es (vorher CONNECT, wie oben) und lassen Sie den Schein-Broker Ihre Arbeit prüfen. Gibt
   er "left over (incomplete packet)" aus, ist Ihre Restlänge falsch - um wie viel?
3. Jetzt ein anderer Benutzer: `cpcfan` mit dem Passwort `6128`. Welche **drei** Zahlen im CONNECT
   ändern sich? (`protocol.md` hat die Formel für Byte 2.)

## Teil 2: das BASIC drumherum

```
50 TASTE=PEEK(764)                  das Betriebssystem hält den letzten Tastencode bei 764
60 IF TASTE<>12 THEN GOTO 50        12 = RETURN
75 POKE 764,255                     "keine Taste" - sonst zählt derselbe Druck noch einmal
270 FOR I=1 TO 200:NEXT I           eine kurze Pause gegen Doppelauslösen
```

## Übung 4 - den Rest lesen

1. Warum öffnet und schließt das Programm die TCP-Verbindung bei **jedem** Tastendruck, statt sie offen
   zu halten? Nennen Sie einen Vorteil und einen Nachteil.
2. `RETAIN` ist bei jedem PUBLISH gesetzt. Was sieht Home Assistant, wenn es neu startet, nachdem der
   Atari `ON` gesendet hat?
3. Öffnen Sie `homeassistant/configuration.yaml`. Woher weiß Home Assistant, dass `ON` "an" bedeutet?

## Kontrollfragen

1. In einem Satz: Warum konnte der Atari MQTT, obwohl FujiNet es nicht unterstützt?
2. Wogegen schützt die "Restlänge", und was passiert, wenn sie um eins zu klein ist?
3. Nennen Sie zwei Dinge, die das Programm weglässt (`protocol.md`, "What's not implemented"), und wann
   jedes davon wichtig würde.
4. Welches andere Protokoll in diesen Einheiten wurde ebenfalls "von Hand" in Bytes gesprochen?
   (Einheiten 6, 7.)

## Wenn Sie nicht weiterkommen

`docs/protocol.md` (jedes Byte), und der MQTT-3.1.1-Standard, Abschnitte 2 und 3 (CONNECT, PUBLISH),
wenn Sie das Original wollen. Schreiben Sie das Byte auf, das Sie nicht zuordnen konnten.
