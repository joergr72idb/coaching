# Einheit 26: Ein Netzwerk durch ein serielles Kabel - SLIP, Terminalserver und der PortMaster

Ein Atari ST hat keine Netzwerkbuchse. Er hat eine serielle Schnittstelle, gedacht für ein Modem. Diese Einheit schickt ganze
IP-Pakete durch diese Schnittstelle: zuerst von Hand, Byte für Byte, dann mit einem echten TCP/IP-Stack im Emulator, dann auf dem
Papier mit einem **Livingston PortMaster**, einem Kasten aus den 1990ern, der diese Arbeit heute noch macht. Am Ende lösen Sie drei Fälle von
einem echten Testabend, Irrwege eingeschlossen. Antworten kommen in `notes/26.md`.

**Wann:** nach B6 (Adressen, Ports, TCP), B3 (Hex) und S6 (der ST). Sie brauchen das eingerichtete Atari-ST-Kit (ab v1.5).
Einen PortMaster braucht niemand; Übung 7 ist für alle, die einen haben. Bleiben Sie für alle Befehle im Kursordner.

## Wofür ein Terminalserver da war

In den 1980ern und 90ern hatte eine Firma einen großen Computer und viele **Terminals**: Bildschirm, Tastatur und ein serielles
Kabel. Ein **Terminalserver** hatte auf der einen Seite serielle Anschlüsse und auf der anderen Ethernet. So konnten die Kabel in
einem Kasten in der Nähe enden, und der Kasten brachte jedes Terminal zu jedem Computer im Netz. Dann kamen die Internetanbieter: Sie hängten
Modems an dieselben seriellen Anschlüsse, und die Anrufer waren keine Terminals mehr, sondern Computer mit eigener IP-Adresse. Dafür wurde der
PortMaster gebaut.

```
 Atari ST                      PortMaster                       LAN
 192.168.1.201   ==========    Port s1     ------------------   Server 192.168.1.10
                 serielles     antwortet      Ethernet
                 Kabel         für .201
```

Für den ST ist der Kasten die nächste Station auf dem Weg ins Netz. Im LAN antwortet er, wenn jemand nach der Adresse des ST
fragt (**Proxy-ARP**); kein anderer Computer muss also wissen, dass es ein serielles Kabel gibt. Im Emulator macht ein Programm auf dem PC
dieselbe Arbeit: die `slipbridge` des Kits.

## SLIP: Wo hört ein Paket auf?

Eine serielle Leitung überträgt Bytes, eins nach dem anderen. Pakete kennt sie nicht. **SLIP** (Serial Line IP, RFC 1055, 1988)
ergänzt nur, was fehlt:

| Byte | Name | Bedeutung |
|---|---|---|
| `C0` | END | hier endet ein Paket (die meisten Programme senden auch eins *vor* dem Paket) |
| `DB` | ESC | das nächste Byte ist ein Stellvertreter |
| `DB DC` | | ein `C0`, das zum Paket gehört |
| `DB DD` | | ein `DB`, das zum Paket gehört |

Das ist das ganze Protokoll.

## Übung 1 - SLIP von Hand

Machen Sie aus diesem Paket **auf Papier** einen SLIP-Rahmen, mit einem END davor und dahinter: `45 C0 00 DB 01`. Wie viele Bytes gehen über die
Leitung? Dann lassen Sie den Computer rechnen:

```sh
mkdir -p sandbox/u26
cat > sandbox/u26/slip.py <<'END'
"""SLIP, RFC 1055: a packet becomes a frame, a stream of bytes becomes packets again."""
END, ESC, ESC_END, ESC_ESC = 0xC0, 0xDB, 0xDC, 0xDD

def encode(packet):
    out = bytearray([END])
    for b in packet:
        if b == END:
            out += bytes([ESC, ESC_END])
        elif b == ESC:
            out += bytes([ESC, ESC_ESC])
        else:
            out.append(b)
    out.append(END)
    return bytes(out)

def decode(stream):
    packets, now, escaped = [], bytearray(), False
    for b in stream:
        if b == END:
            if now:
                packets.append(bytes(now))
            now, escaped = bytearray(), False
        elif b == ESC:
            escaped = True
        else:
            if escaped:
                b = {ESC_END: END, ESC_ESC: ESC}.get(b, b)
                escaped = False
            now.append(b)
    return packets

if __name__ == "__main__":
    packet = bytes.fromhex("45 C0 00 DB 01")
    frame = encode(packet)
    print("packet ", packet.hex(" "))
    print("frame  ", frame.hex(" "))
    print("back   ", decode(frame)[0].hex(" "), decode(frame) == [packet])
    for name, data in ("1000 x 41", b"A" * 1000), ("1000 x C0", b"\xC0" * 1000):
        print(name, "->", len(encode(data)), "bytes on the line")
END
python3 sandbox/u26/slip.py
```

Die letzten zwei Zeilen: 1000 Buchstaben und 1000 Bytes `C0`. Was ist der schlimmste Fall für SLIP, und warum spielt er bei normalen
Daten kaum eine Rolle? Was würde ohne die Stellvertreter mit Ihrem Paket passieren?

## Übung 2 - wer bemerkt den Schaden?

SLIP hat keine Prüfsumme, keine Länge, keine Adresse, keine Anmeldung. Wer merkt es also, wenn die Leitung einen Fehler macht? Das
Testprogramm des Kits kann ein echtes Ping-Paket bauen; beschädigen Sie es auf fünf Arten. **Sagen Sie zuerst voraus**: Merkt es bei jedem
Unfall SLIP, merkt es die Summe über den IP-Kopf, merkt es die Summe über den Ping (ICMP)?

```sh
cat > sandbox/u26/damage.py <<'END'
"""Five accidents on a serial line. Who notices?"""
import sys
sys.path.insert(0, "../development-kit-atari-st-and-sting/tools")
from slip import encode, decode
from slip_test import icmp_echo, csum

def look(name, stream):
    print(name)
    for p in decode(stream) or [b""]:
        size = int.from_bytes(p[2:4], "big")
        print("   SLIP hands over %2d bytes | IP says %2d | IP header sum %s | ICMP sum %s" % (
            len(p), size, "ok " if csum(p[:20]) == 0 else "BAD", "ok" if csum(p[20:]) == 0 else "BAD"))

ping = icmp_echo()
good = encode(ping)
flip = lambda s, i: s[:i] + bytes([s[i] ^ 1]) + s[i + 1:]
look("0. nothing broken", good)
look("1. one bit wrong in the text", flip(good, 40))
look("2. one bit wrong in the IP header", flip(good, 9))
look("3. one byte lost", good[:40] + good[41:])
look("4. two packets, one END lost between them", good[:-1] + good)
look("5. two packets, both ENDs lost between them", good[:-1] + good[1:])
END
python3 sandbox/u26/damage.py
```

1. Wie oft hat SLIP selbst etwas bemerkt?
2. Unfall 4 hat gar nicht geschadet. Welches Byte aus Übung 1 hat das zweite Paket gerettet?
3. Unfall 5 ist der gemeine: Beide Summen sagen `ok`. Welche Zahl verrät ihn? Welches der beiden Pakete ist noch zu retten?

SLIPs Nachfolger **PPP** ergänzt, was hier fehlt: eine Prüfsumme für jeden Rahmen, ein Feld, das sagt, was drin ist, und ein Gespräch am Anfang, in
dem sich beide Enden über Adressen, Optionen und ein Passwort einigen. SLIP stellt man von Hand ein, an beiden Enden gleich. Das ist Übung 5.

## Übung 3 - echte Pakete beobachten

Der Test des Kits spielt selbst den ST und schickt von Hand gebaute Pakete. `-v` zeigt, was die Brücke sieht, `ST>` vom ST, `ST<` zu ihm:

```sh
make -s -C ../development-kit-atari-st-and-sting slip
python3 ../development-kit-atari-st-and-sting/tools/slip_test.py -v
```

Finden Sie den Ping, die UDP-Frage mit ihrer Antwort und den Aufbau einer TCP-Verbindung. Jetzt richtig: Hatari startet einen ST mit
dem TCP/IP-Stack **STinG**, der einen Namen nachschlägt und mit einem kleinen Server auf Ihrem PC spricht (etwa 25 Sekunden):

```sh
make -s -C ../development-kit-atari-st-and-sting sting-test
sed '/^$/d' ../development-kit-atari-st-and-sting/build/sting-test.txt
cat ../development-kit-atari-st-and-sting/build/slipbridge.log
```

1. Welche zwei Zeilen sind die DNS-Frage und ihre Antwort? Ist das TCP oder UDP?
2. `HELLO FROM STING` und das Zeilenende sind 18 Bytes. Wie lang ist das Paket, das sie trägt? Was sind die übrigen Bytes?
3. Welchen Port benutzt der ST auf seiner eigenen Seite? Starten Sie den Test noch einmal und sehen Sie wieder nach. Schreiben Sie ihn auf, Sie brauchen ihn
   in Übung 6.

## Übung 4 - rechnen Sie nach

Die Leitung läuft mit 19200 Baud. Jedes Byte kostet 10 Bits (Startbit, 8 Datenbits, Stoppbit). Jedes TCP-Paket trägt 40 Bytes
Köpfe. Das größte IP-Paket auf dieser Leitung (**MTU**) hat 1006 Bytes. Rechnen Sie von Hand, ohne Stellvertreter:

1. Wie viele Bytes pro Sekunde?
2. Wie viele Bytes *Daten* passen in ein TCP-Paket (**MSS**)?
3. Wie lange dauert ein volles Paket mit seinen zwei ENDs?
4. Ein Spiel schickt seine Karte: 4096 Bytes. Wie viele Pakete, wie viele Bytes auf der Leitung, wie viele Sekunden mindestens?
5. Sie drücken eine Taste, während ein volles Paket gesendet wird. Wie lange wartet Ihre Taste höchstens? Und mit einer MTU von 296?

Warum ist also nicht immer die kleinste MTU die beste? Und was könnte ein moderner Server denken, der zwei Sekunden lang nichts hört?

## Übung 5 - die Einstellungen des PortMasters, und was kaputtgeht

Diese Zeilen richten Port s1 für einen ST ein (Beispieladressen):

```
set s1 network hardwired
set s1 protocol slip
set s1 destination 192.168.1.201 255.255.255.255
set s1 mtu 1006
set s1 speed 19200
set s1 xon/xoff off
set s1 compression off
save all
reset s1
```

`compression` meint die Kopfkompression nach Van Jacobson: Sie verkleinert die Köpfe von TCP-Paketen, und nur die. `xon/xoff` ist eine
Flusskontrolle aus der Terminalzeit: Das Byte `13` heißt „nicht weitersenden", `11` heißt „weiter". Für einen Menschen am Terminal war das in
Ordnung. Probieren Sie aus, was es mit einem Paket macht; ein Kabel ist nicht nötig, Linux hat denselben Mechanismus eingebaut:

```sh
cat > sandbox/u26/xonxoff.py <<'END'
"""The same bytes through a serial line, without and with Xon/Xoff (a pseudo terminal, no cable needed)."""
import os, pty, select, termios, tty
from slip import encode, decode

def through(data, xonxoff):
    master, line = pty.openpty()
    tty.setraw(line)
    mode = termios.tcgetattr(line)
    if xonxoff:
        mode[0] |= termios.IXON
    termios.tcsetattr(line, termios.TCSANOW, mode)
    os.write(master, data)
    got = b""
    while select.select([line], [], [], 0.3)[0]:
        got += os.read(line, 4096)
    os.close(master); os.close(line)
    return got

packet = bytes(range(0x0C, 0x18))
for on in False, True:
    print("Xon/Xoff", "on " if on else "off", decode(through(encode(packet), on))[0].hex(" "))
END
python3 sandbox/u26/xonxoff.py
```

Welche Bytes fehlen? Sagen Sie jetzt für jeden Fehler voraus: Was geht noch, was nicht? Wählen Sie aus *gar nichts*, *Ping geht, TCP
nicht*, *kleine Pakete gehen, große nicht*, *geht meistens*.

| Fehler | Meine Vorhersage |
|---|---|
| a) der ST läuft mit 9600, der Port mit 19200 | |
| b) Xon/Xoff an | |
| c) Kompression an, aber der ST kann sie nicht | |
| d) der ST schickt Pakete bis 1500 Bytes, der Port nimmt 1006 | |
| e) der Port bietet noch eine Anmeldung an statt SLIP | |

Welchen würden Sie als Letztes finden, und warum? Bringen Sie diese Tests in die Reihenfolge, in der Sie sie machen würden, und sagen Sie, was jeder
beweist: *das Spiel kommt auf den Server*, *Ping zum Server*, *einen Namen nachschlagen*, *Ping zum PortMaster*, *eine TCP-Verbindung öffnen*.

## Übung 6 - drei Fälle

Alle drei sind an einem Tag im Dezember 2026 passiert, als dieser Aufbau getestet wurde.

**Fall 1: Einer von vier Tests geht schief.** Der ST im Emulator wird für jeden Test neu gestartet und verbindet sich über den PortMaster mit
demselben Server. Meistens klappt das. Folgt der nächste Test schnell, klappt es manchmal nicht; ein paar Minuten später ist alles wieder gut. Sehen
Sie in Ihre Notiz aus Übung 3: Mit welchem Port beginnt der ST nach jedem Start? Dann sehen Sie nach, was ein Server nach dem Auflegen noch
weiß:

```sh
cat > sandbox/u26/server.py <<'END'
"""Answers one caller, hangs up first, ends."""
import socket
s = socket.socket()
s.bind(("127.0.0.1", 18026))
s.listen(1)
c, caller = s.accept()
print("caller", caller)
c.sendall(b"HELLO\n")
c.close()
END
python3 sandbox/u26/server.py & sleep 1
nc 127.0.0.1 18026 < /dev/null; wait
ss -tan state time-wait '( sport = :18026 )'
python3 sandbox/u26/server.py 2>&1 | tail -1
```

Das Programm ist zu Ende, und die Verbindung steht noch in der Liste. Warten Sie eine Minute und starten Sie die `ss`-Zeile noch einmal. Woran
unterscheidet der Server zwei Verbindungen (vier Zahlen)? Erklären Sie den misslungenen Test und finden Sie zwei Auswege. Warum hat der
Test aus Übung 3 dieses Problem nicht, obwohl der ST jedes Mal denselben Port benutzt? (Wer öffnet dort die Verbindung zum Server?)

**Fall 2: eine gute Erklärung.** Als der ST ins Spiel kam, schickte der Server oft Teile der Karte doppelt. Die Idee: Der ST bietet ein zu
großes Fenster an (er sagt „schick mir 8000 Bytes auf einmal"), die langsame Leitung kommt nicht nach, und der Server verliert die Geduld. Mit 1932
sahen die ersten Läufe gut aus, und aufgeschrieben wurde: „1932 behebt es". Dann hat jemand noch einmal gemessen:

| Fenster | Doppelt gesendete Bytes, je Lauf |
|---|---|
| 8000 | zwischen 243 und 4580 (4 Läufe) |
| 1932 | 0, 0, 3864, 4530 |
| 966 | zwischen 0 und 966 (5 Läufe) |

1. Jemand greift zufällig zwei der vier Läufe mit 1932 heraus. Wie wahrscheinlich ist es, dass beide 0 zeigen?
2. Wie viele Pakete zu 966 Bytes sind 3864?
3. War die *Idee* falsch oder nur die Schlussfolgerung? Was dürfen Sie nach fünf Läufen über 966 sagen, und was nicht?

**Fall 3: Bomben.** Auf einem echten ST voller selbst gebauter Erweiterungen stürzt der Netzwerktest ab. Die Beobachtungen der Reihe nach:

| | Beobachtung |
|---|---|
| 1 | Von der neuen Diskette gestartet, zeigt `PING.PRG` sofort zwei Bomben. Das Laufwerk sucht auffällig hin und her. |
| 2 | Dasselbe Programm vom selben Disketten-Abbild startet im Emulator, mit STinG und ohne. |
| 3 | Später: vier Bomben direkt nach dem Einschalten. |
| 4 | Die Diskette ist draußen: immer noch vier Bomben. |
| 5 | Grafikkarte raus, dann die SCSI-Platine raus: immer noch vier Bomben. |
| 6 | Ein Foto zeigt einen losen Draht an einem kleinen, von Hand gelöteten Chip neben den TOS-Chips. |
| 7 | Zurück am PC: Jede Datei auf der Diskette ist gleich dem Original. |

Die Verdächtigen: `PING.PRG`, die Diskette, der Netzwerk-Stack mit einem originalen TOS, die Grafikkarte, die SCSI-Platine, der Draht. Wen entlastet jede
Beobachtung, wen macht sie nur weniger wahrscheinlich? Schlagen Sie zwei und vier Bomben in [S6](../systems/S6-atari-st.md) nach. Welcher
einzelne Test würde den Draht *überführen*? Was ist selbst dann noch offen?

## Übung 7 - mit einem echten PortMaster (freiwillig)

Sie brauchen einen PortMaster, einen USB-Seriell-Adapter oder einen echten ST, ein Nullmodemkabel und das **OK Ihres Trainers**: Der
Kasten gehört jemandem, und sein Passwort kommt in keine Notiz und in keinen Chat. Die Anleitung ist
[special/portmaster im ST-Kit](https://github.com/joergr72idb/development-kit-atari-st-and-sting/tree/main/special/portmaster).

1. Bevor Sie etwas ändern: `show s1`, und schreiben Sie jeden Wert auf. Warum?
2. Wählen Sie eine freie Adresse für den ST und beweisen Sie, dass sie frei ist.
3. Machen Sie die Einstellungen aus Übung 5 mit Ihren Adressen, dann Ihre Tests in Ihrer Reihenfolge.
4. Wählen Sie **einen** Fehler aus der Tabelle in Übung 5, machen Sie ihn absichtlich und vergleichen Sie mit Ihrer Vorhersage. Dann stellen Sie es
   zurück.

## Kontrollfragen

1. Was tat ein Terminalserver, und warum kann er einem ST heute noch helfen?
2. Warum braucht SLIP ein ESC-Byte?
3. Nennen Sie drei Dinge, die SLIP nicht tut. Wer tut sie stattdessen?
4. Ein Ping geht, das Spiel nicht. Nennen Sie zwei mögliche Gründe auf einer seriellen Leitung.
5. MTU 1006: Wie groß ist die MSS, und warum?
6. Warum kann derselbe Port beim Client nach einem Neustart ein Problem sein?
7. „Ich habe es geändert, und jetzt geht es." Was fragen Sie?

## Wenn Sie nicht weiterkommen

B6 für Ports und TCP, B3 für Hex, S6 für die Bomben. Im Kit: `docs/sting.md` und die Kommentare oben in `tools/slipbridge.c`.
RFC 1055 hat sechs Seiten und liest sich leicht (auf Englisch): <https://www.rfc-editor.org/rfc/rfc1055>.
