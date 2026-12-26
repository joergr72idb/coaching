# Einheit 14: Das CPC-Kit - das M4-Board, und wo ein Programm im Speicher wohnen darf

Das CPC-Kit baut C-Programme mit SDCC für den Z80 und testet sie in CPCSyntaxError, einem Emulator mit
einem M4-Board, dessen WLAN das eigene Netzwerk des PCs ist. Das M4 ist kein FujiNet: Es hat seine eigene
Befehlsschnittstelle, und das Kit hat eine eigene kleine Bibliothek dafür (`lib/m4`). Diese Einheit
schaut sich an, wie ein CPC-Programm mit dem M4 redet, wie das Kit es ohne Bildschirm prüft, und die
Speicherfallen eines CPC mit ROMs und Firmware. Antworten kommen nach `notes/14.md`.

Kit: `../development-kit-cpc-and-m4/` - `CLAUDE.md`, `lib/m4/m4.h`, `samples/hello.c`.

## Die Idee: Befehle in einen Port, Antworten in einem ROM

```
CPC-Programm                        M4-Board
  m4_http_get(url, buf, max)
    Befehlsbytes  --> OUT &FE00 (einzeln)
    "los"         --> OUT &FC00
                        M4 erledigt die Arbeit (WLAN, DNS, TCP, HTTP)
    Antwort       <-- aus einem Puffer im ROM des M4 lesen
```

Vergleichen Sie mit FujiNet: Dort sendet der CPC FujiBus-Pakete. Hier sendet er M4-Befehle.
Dieselbe Idee - der kleine Computer fragt, die Platine macht das Netzwerk -, eine andere Sprache.

## Übung 1 - ein Lauf ohne Fenster, und das Log des Servers

```sh
cd ~/retro/development-kit-cpc-and-m4
make shot CMD='RUN"HELLOC"' FRAMES=600
make stop
cat build/logs/www.log
```

`make shot` startet den Test-Webserver des Kits (`make www`, 127.0.0.1:8765) und den Emulator mit
verstecktem Fenster, tippt `RUN"HELLOC"` und macht nach 12 s ein Bildschirmfoto: `build/shot.png`.

1. **Erst vorhersagen:** `hello.c` holt `hello.txt` zweimal - einmal mit `m4_http_get`, einmal über einen
   rohen TCP-Socket. Wie viele Anfragen wird `www.log` zeigen? Welche ist welche?
2. Öffnen Sie `build/shot.png`. Das HTTP GET bekam 21 Bytes, der TCP-Socket 207. Warum beim zweiten Mal so
   viel mehr? (Tipp: Was behält `m4_http_get`, und was liefert ein roher Socket?)
3. Port 8765 ist auch der Standard von NEON GRID (Einheit 8). Was passiert, wenn NEON GRID läuft, während
   Sie das tun?

## Teil 2: Little-Endian, und eine IP von hinten nach vorn

`CLAUDE.md`: "sizes and ports are little-endian, IP addresses last octet first" (Größen und Ports sind
Little-Endian, IP-Adressen mit dem letzten Oktett zuerst). Die Bibliothek versteckt das: Sie schreiben
`{127, 0, 0, 1}`, sie sendet `1, 0, 0, 127`.

## Übung 2 - von Hand kodieren (Papier)

1. Port 8765 als zwei Little-Endian-Bytes?
2. Die IP 192.168.1.20 so, wie das M4 sie will?
3. Port 6502 (die BBS) - beide Bytes, Little-Endian. Und 1983 (`$07BF`)?
4. Wo in `lib/m4/m4.c` passieren die Vertauschungen? Finden Sie die Zeilen für den Port und für die IP.

## Teil 3: die Speicheraufteilung

```
&0000-&3FFF   RAM (das untere ROM kann darüber eingeblendet werden)
&4000         hier beginnt das Programm: das JP von crt0, Code ab &4010
  ... Code, Daten, dann der eigene 1-KB-Stapel des Programms ...
&A5F7         HIMEM mit dem M4-ROM: alles muss darunter enden
&A600-&BFFF   Firmware und die Arbeitsbereiche der ROMs (der Stapel der Firmware bei &BF00-&BFFF)
&C000-&FFFF   Bildschirmspeicher (und die oberen ROMs, eingeblendet)
```

Eine davon hat das Kit auf die harte Tour gelernt (`CLAUDE.md`, "SDCC"): Das Programm benutzte den kleinen
Stapel der Firmware, der nach unten ins RAM der Firmware wuchs. Ein Test schlug fehl oder lief durch, je
nachdem, wo seine Daten gerade lagen. Die Lösung: `crt0.s` richtet einen eigenen 1-KB-Stapel im Bereich
des Programms ein.

## Übung 3 - die Map-Datei lesen

```sh
grep -E 's__STACK|l__STACK|s__CODE |l__CODE ' build/hello.map
```

(Die Zahlen sind hex. Gibt es kein `build/hello.map`, führen Sie zuerst `make` aus.)

1. Wo beginnt der Code und wie lang ist er? Wo beginnt der Stapel und wie lang ist er?
2. Bleibt `s__STACK + l__STACK` unter `&A5F7`? Um wie viel?
3. Warum muss der Stapel **oberhalb** von `&4000` bleiben? (Was kann bei `&0000-&3FFF` erscheinen?)
4. Ein Fehler, der "je nachdem, wo die Daten liegen, kommt und geht" - was lehrt das über Fehlersuche im
   Allgemeinen? (Vergleichen Sie "erst Sichtbarkeit schaffen" aus Einheit 9.)

## Kontrollfragen

1. M4 gegen FujiNet am CPC: Was ist dieselbe Idee, was ist anders?
2. Warum muss ein Programm, das mit `RUN"X"` als Binärdatei gestartet wird, am Ende auf eine Taste warten?
3. `make shot` läuft in Echtzeit, `make fastshot` so schnell es kann. Warum ging beim schnellen ein
   Netzwerkspiel kaputt, dessen Takt in Bildern gezählt wird?
4. Warum ist CPCSyntaxError in den Setup-Skripten auf eine Version festgelegt?

## Wenn Sie nicht weiterkommen

Die `CLAUDE.md` des Kits; Dukes Befehlsliste des M4 (Link in `lib/m4/m4.h`); die CPC-Bücher in
`../reference/cpc/` für die Speicheraufteilung. Schreiben Sie die Adresse auf, die Sie nicht zuordnen
konnten.
