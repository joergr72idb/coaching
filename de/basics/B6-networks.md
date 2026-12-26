# B6: Netzwerke - Adressen, Ports, TCP und UDP, Protokolle

Jedes Projekt in diesem Kurs redet über ein Netzwerk: ein Spielserver mit Retro-Clients, eine Mailbox,
ein Smart-Home-Sensor. Diese Lektion gibt Ihnen die Begriffe und die Werkzeuge, um sich eine
Netzwerkverbindung selbst anzusehen: welche Adresse, welcher Port, welches Protokoll, welche Bytes.

Antworten in `notes/B6.md`, Lösungen in `answers.md`, Abschnitt B6.

## 1. Adressen und Ports

- Eine **IP-Adresse** benennt einen Computer in einem Netzwerk: `192.168.1.20` (vier Bytes, B1, jedes
  0-255). `127.0.0.1` ("localhost") meint immer *diesen* Computer selbst.
- Ein **Port** (eine 16-Bit-Zahl, 1-65535) benennt ein Programm auf diesem Computer. Ein Webserver
  lauscht meist auf Port 80 (HTTP) oder 443 (HTTPS), die Blues BBS auf 6502.

```
  Client                                     Server 192.168.1.20
  (irgendein freier Port, z.B. 51234) --->   Port 6502: die BBS
                                             Port 8080: ein Webserver
```

Auf einem Port kann immer nur ein Programm gleichzeitig lauschen (in Einheit 4 geht es darum, was
passiert, wenn zwei denselben wollen).

## 2. TCP und UDP

| | TCP | UDP |
|---|---|---|
| Verbindung | ja: verbinden, reden, schließen | nein: einzelne Pakete ("Datagramme") |
| kommt an? | ja, oder Sie bekommen einen Fehler | vielleicht |
| Reihenfolge | immer in Reihenfolge | vielleicht nicht |
| Grenzen | **keine**: ein Strom von Bytes | jedes Paket bleibt ein Paket |
| hier benutzt für | BBS, Spiele, MQTT, HTTP | NetSIO (Atari-Emulator zu FujiNet-PC) |

"Keine Grenzen" ist wichtig: Wenn ein Server 10 Bytes und dann 5 sendet, kann der Client 15 auf
einmal bekommen, oder 3 + 12. Ein Programm muss seine Nachrichten selbst im Strom finden (Einheit 7,
"TCP hat keine Frame-Grenzen").

## 3. Protokolle: verabredete Bytes

Ein **Protokoll** legt fest, was die Bytes in einer Verbindung bedeuten. Zwei Stile:

**Textprotokolle**: Zeilen, die man selbst tippen könnte. HTTP, der Anfang einer Anfrage:

```
GET /hello.txt HTTP/1.0\r\n          die Anfragezeile: Methode, Pfad, Version
Host: cpc\r\n                        eine Kopfzeile
\r\n                                 eine leere Zeile: Ende der Anfrage
```

**Binärprotokolle**: Bytes mit fester Bedeutung, kompakt, aber nicht lesbar. MQTT (Einheit 11):
`10 1D 00 04 4D 51 54 54 ...` = "CONNECT, 29 Bytes folgen, eine 4-Byte-Zeichenkette MQTT, ...".

Viele Protokolle mischen beides: Quest of the Four beginnt in Text und schaltet dann auf binär um
(Einheit 7).

## 4. Werkzeuge zum Hinsehen

| Werkzeug | Wofür |
|---|---|
| `ss -ltn` | welche TCP-Ports auf diesem Computer lauschen (`-u` für UDP) |
| `nc host port` | eine TCP-Verbindung öffnen und hineintippen ("netcat") |
| `curl URL` | eine HTTP-Anfrage stellen |
| `xxd` | Bytes in Hex anzeigen |
| `python3 -m http.server` | ein winziger Webserver für einen Ordner |

## Übungen

Alles auf Ihrem eigenen Computer, auf Ports, die sonst niemand benutzt (hier 18080).

**1. Ein Webserver, von Hand**

```sh
mkdir -p ~/retro/coaching/sandbox/web && cd ~/retro/coaching/sandbox/web
echo "Hello from the sandbox" > hello.txt
python3 -m http.server 18080 --bind 127.0.0.1        # terminal 1, Ctrl+C to stop
```

In Terminal 2:

```sh
curl -s http://127.0.0.1:18080/hello.txt
printf 'GET /hello.txt HTTP/1.0\r\nHost: test\r\n\r\n' | nc 127.0.0.1 18080
```

a) **Vorhersage:** Was ist zwischen den beiden Ausgaben verschieden? Warum?
b) Finden Sie die Statuszeile in der Ausgabe von `nc`. Was bedeutet `200`? Fragen Sie `/nothing.txt`
   an: Was kommt zurück?
c) Schauen Sie in Terminal 1. Was protokolliert der Server für jede Anfrage?
d) Genau das macht `hello.c` aus dem CPC-Kit zweimal - einmal über die HTTP-Funktion des M4, einmal
   über einen rohen Socket (Einheit 14). Welcher Ihrer beiden Befehle entspricht welchem?

**2. Die Bytes sehen**

```sh
printf 'GET /hello.txt HTTP/1.0\r\n\r\n' | nc 127.0.0.1 18080 | xxd | head -5
```

a) Finden Sie die Paare `0d 0a`. Was sind sie (B3)?
b) Wo endet der Kopf und wo beginnt der Inhalt?

**3. Wer lauscht?**

```sh
ss -ltn
```

a) Steht Ihr Webserver auf 18080 in der Liste? Mit welcher Adresse - `127.0.0.1` oder `0.0.0.0`? Was
   ist der Unterschied? (Tipp: Wer könnte sich von einem anderen Computer aus verbinden?)
b) Beenden Sie den Server und schauen Sie noch einmal.

**4. Denkfragen**

a) Die C64- und CPC-Clients von Retro Tron Battle "pollen" über HTTP, statt eine TCP-Verbindung zu
   halten (Einheit 9). Was kostet das, und warum wurde es trotzdem so gemacht?
b) Warum würde ein Spiel UDP statt TCP benutzen? Warum haben die Projekte hier für Spiele trotzdem TCP
   benutzt?
c) Eine IP-Adresse hat vier Bytes. Wie viele verschiedene Adressen gibt es? Warum ist das heute ein
   Problem?
