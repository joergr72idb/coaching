# Einheit 15: Das Apple-II-Kit - keine Farbregister, eine ProDOS-Diskette und eine Lizenz

Das Apple-II-Kit baut C-Programme mit cc65 für den Enhanced //e und testet sie in FujiNet Go, einem
Apple-II-Emulator mit eingebauter FujiNet-Firmware (SmartPort). Drei Dinge unterscheiden es von den
anderen Kits: Der Apple II hat **keine Farbregister**, also zeichnet seine Demo jedes Bild alles neu;
Programme liegen auf **ProDOS-Disketten-Images**; und ProDOS selbst darf **nie committet** werden.
Antworten kommen nach `notes/15.md`.

Kit: `../development-kit-apple2-and-fujinet/` - `CLAUDE.md`, `Makefile`, `samples/demo.c`,
`samples/demo_fx.s`.

## Die Idee: ein Emulator mit dem FujiNet darin

```
Atari-Kit:  atari800  --- NetSIO --->  FujiNet-PC           zwei Programme
C64-Kit:    VICE + Bridge --- NetIEC ---> FujiNet-PC        zwei Programme
Apple-Kit:  FujiNet Go = AppleWin-Kern + FujiNet-Firmware   eine App; SmartPort über SLIP auf 127.0.0.1:1985
```

`make shot` ist hier ein kleines C-Programm (`tools/a2shot.c`), gebaut auf der eigenen Bibliothek von
FujiNet Go: kein Fenster, es bootet sofort eine Diskette, tippt Tasten und speichert den Bildschirm als
Text und Bild.

## Übung 1 - eine Diskette bauen, ohne Fenster booten

```sh
cd ~/retro/development-kit-apple2-and-fujinet
make build/demo.po
make shot DISK=build/demo.po FRAMES=900
tail -6 build/shot.txt
```

(Port 1985 ist hier fest - der FujiNet-PC des FujiNet CPC benutzt ihn auch. Starten Sie nicht beide
gleichzeitig.)

1. **Erst vorhersagen:** Die Demo holt die Temperatur in Celle. Wo auf dem Textbildschirm wird sie
   erscheinen?
2. 900 Bilder sind 15 s bei **60** Bildern pro Sekunde - nicht 50 wie beim europäischen Atari, C64 und CPC.
   Warum? (Wo wurden diese Rechner verkauft, und welche Fernsehnorm ist das?)
3. `build/shot.fujinet.log` ist die Seite von FujiNet. Finden Sie darin die HTTPS-Anfrage an
   open-meteo.com.

## Teil 2: eine ProDOS-Diskette, von Hand

Das Makefile baut die Bootdiskette mit `cadius`:

```
cadius CREATEVOLUME build/demo.po DEMO 140KB
cadius ADDFILE build/demo.po /DEMO build/disk/PRODOS#FF0000
cadius ADDFILE build/demo.po /DEMO build/disk/DEMO.SYSTEM#FF2000
(danach werden die zwei Bootblöcke mit dd in Block 0-1 kopiert)
```

Die Namensendung trägt den ProDOS-Dateityp und die Ladeadresse: `#FF2000` = Typ `$FF` (SYS), geladen bei
`$2000`.

## Übung 2 - in die Diskette schauen

```sh
opt/cadius/cadius CATALOG build/demo.po
```

1. Welche Dateien sind darauf, mit welchen Typen? Die Bootblöcke laden die Datei namens `PRODOS`; ProDOS
   startet dann die erste Datei, deren Name auf `.SYSTEM` endet. Welche ist das hier, und was würde mit
   einer zweiten `.SYSTEM`-Datei davor passieren?
2. 140 KB: Wie viele 512-Byte-Blöcke sind das? (Eine 5,25"-Apple-Diskette.)
3. Warum schreibt `cadius` die Bootblöcke nicht selbst, und was würde ohne sie passieren? (`CLAUDE.md`,
   "cadius".)
4. **Die Lizenz:** ProDOS hat keine Lizenzangabe, also darf `build/demo.po` (das es enthält) nie in git
   landen. Prüfen Sie die `.gitignore` des Kits: Was schützt Sie davor, es versehentlich zu committen?
   Vergleichen Sie mit den Atari-ROMs im Atari-Kit.

## Teil 3: Rastereffekte ohne Farbregister

Auf dem Atari und dem C64 ist ein Rastereffekt "ein Farbregister ändern, während der Strahl läuft"
(Einheiten 2 und 13). Der Apple II hat keine Farbregister: Die Farbe eines Lo-Res-Blocks *ist* das Byte im
Speicher. Also macht `demo_fx.s` (Kommentar im Kopf) es andersherum:

```
jedes Bild:
  für jede der 40 Blockzeilen eine Vorder- und Hintergrundfarbe berechnen
  alle 20 Textzeilen in die VERSTECKTE Seite zeichnen
  auf die vertikale Austastlücke warten ($C019 Bit 7 = 0)
  die gerade gezeichnete Seite zeigen  (Seitenumschaltung)
  einen Schritt Musik auf dem Mockingboard spielen
```

## Übung 3 - die vier Demos vergleichen

Füllen Sie diese Tabelle aus den Einheiten 2, 13, 14 und dieser hier (den CPC-Teil aus der `CLAUDE.md`
des CPC-Kits, "samples/demo"):

| | Atari | C64 | CPC | Apple II |
|---|---|---|---|---|
| was sich pro Zeile ändert | | | | (nichts - warum?) |
| wer "jetzt" sagt | DLI | | erzeugter Code, mit NOPs getaktet | |
| Bilder pro Sekunde | 50 | 50 | 50 | |
| Soundchip | POKEY | | | |

1. Welcher Rechner muss für denselben Effekt pro Bild die meiste Arbeit leisten, und warum?
2. Warum in die *versteckte* Seite zeichnen und umschalten, statt in die sichtbare zu zeichnen?

## Kontrollfragen

1. FujiNet Go ist eine App; das Atari- und das C64-Kit benutzen zwei Programme. Ein Vorteil, ein Nachteil?
2. Was sagen die Endungen `#FF2000` dem Programm `cadius`?
3. Warum ist `build/` der einzige Ort, an dem in diesem Kit eine ProDOS-Diskette liegen darf?
4. In einem Satz: Warum kann der Apple II nicht "mitten im Bild ein Farbregister ändern"?

## Wenn Sie nicht weiterkommen

Die `CLAUDE.md` des Kits; "Apple IIe Technical Reference" und "Inside the //e" in
`../reference/apple2/`. Schreiben Sie die Adresse oder den Dateityp auf, den Sie nicht zuordnen konnten.
