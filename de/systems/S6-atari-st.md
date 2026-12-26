# S6: Der Atari ST - ein Desktop mit Maus für alle

1985 kostete ein Computer mit Maus, Fenstern und 68000-Prozessor ein Vermögen - der Apple Macintosh. Der
Atari 520ST brachte dieselbe Idee für ein Drittel des Preises. Er wurde der Computer der Musikstudios und
in Deutschland einer der beliebtesten Rechner seiner Zeit. Er ist der neueste Rechner in diesem Kurs und
der einzige ohne BASIC im ROM.

Antworten in `notes/S6.md`, Lösungen in `systems/answers.md`, Abschnitt S6.

## 1. Der Rechner

- **Atari Corp.**, USA, **1985**. 1984 kaufte Jack Tramiel - der Commodore gegründet und im Januar
  desselben Jahres verlassen hatte - das Heimcomputergeschäft von Atari. Sein Team baute den 520ST in
  etwa einem halben Jahr; die Presse nannte ihn den "Jackintosh".
- **ST** steht für *Sixteen/Thirty-two*: ein 16-Bit-Datenbus und innen 32-Bit-Register.
- Der Desktop ist **GEM** von Digital Research: Symbole, Fenster, eine Maus. Darunter läuft **TOS**, das
  Betriebssystem (GEMDOS für Dateien, BIOS und XBIOS für die Hardware).
- **MIDI-Anschlüsse sind eingebaut.** Synthesizer werden direkt angeschlossen, was den ST zum
  Standardcomputer in Musikstudios machte: Cubase (Steinberg, Hamburg) und Notator (C-Lab) wurden für ihn
  geschrieben.
- Nachfolger: 1040ST (1986, 1 MB, eingebautes Diskettenlaufwerk und Netzteil), STE (1989, besserer Sound
  und bessere Grafik), Mega ST, TT, Falcon (1992).

## 2. Innen

| Teil | Atari ST (1040ST) |
|---|---|
| CPU | Motorola **68000**, 8 MHz: 32-Bit-Register (8 Daten-, 8 Adressregister), ein **16-Bit**-Datenbus, 24 Adressleitungen (16 MB) |
| RAM | 512 KB (520ST) oder 1 MB (1040ST) - der Emulator des Kurses ist ein ST mit 1 MB |
| ROM | 192 KB: TOS mit GEM. Im Kurs: **EmuTOS**, ein freier Ersatz |
| Video | der **Shifter** (mit den Chips GLUE und MMU): niedrige Auflösung 320 x 200 in 16 Farben, mittlere 640 x 200 in 4, hohe 640 x 400 in Schwarzweiß; eine Palette mit 512 Farben. Keine Sprites |
| Sound | **YM2149** von Yamaha: 3 Stimmen und Rauschen - dieselbe Familie wie der AY-Chip des CPC (S3) |
| I/O | **MFP 68901** (Timer, Interrupts, die serielle Schnittstelle), zwei **ACIA 6850** (Tastatur, MIDI), ein DMA-Chip für Diskette und Festplatte |
| Tastatur | ein eigener Prozessor, der **IKBD** (ein Hitachi 6301): liest Tasten, Maus und Joysticks und schickt sie dem ST als Bytes |
| Speicher | 3,5"-Disketten, 360 KB (einseitig) oder 720 KB; Festplatten am DMA-Port |
| Anschlüsse | MIDI ein/aus, seriell (RS-232), parallel (Drucker), DMA (Festplatte), Diskette, Modul, Monitor, 2 Joystick/Maus |

## 3. Die Speicheraufteilung

24 Adressleitungen: Die Adressen haben 6 Hex-Ziffern. Ein ST mit 1 MB:

```
$000000-$0003FF   Ausnahmevektoren: wohin der 68000 bei Reset, Fehlern und Interrupts springt
$000400-$0007FF   Systemvariablen, z.B. $42E phystop (Ende des RAMs), $44E die Adresse des
                  Bildschirms, $4BA ein Zähler, der mit 200 Hz läuft, $4F2 wo das Betriebssystem beginnt
$000800-...       der Arbeitsbereich von TOS, dann Programme
$0F8000-$0FFFFF   der Bildschirm: 32 KB oben im RAM
$FA0000-$FBFFFF   Modulport, 128 KB
$FC0000-$FEFFFF   TOS-ROM, 192 KB
$FF8000-$FFFFFF   die Chips: Video $FF8200 (Farben $FF8240-$FF825E), Diskette/DMA $FF8600,
                  Sound $FF8800, MFP $FFFA00, Tastatur-ACIA $FFFC00, MIDI-ACIA $FFFC04
```

Der 68000 hat zwei Betriebsarten. Im **Supervisor-Modus** (das Betriebssystem) ist alles erlaubt; im
**User-Modus** (normale Programme) sind die ersten 2 KB und die Chips geschützt. Deshalb liest `hello.c`
aus dem Kit `$4F2` über den XBIOS-Aufruf `Supexec`: Er führt eine Funktion im Supervisor-Modus aus.

## 4. Was ihn besonders macht

**Bomben.** Wenn der 68000 auf einen Fehler stößt, nach dem er nicht weitermachen kann, zeichnet TOS eine
Reihe kleiner Bomben - die Zahl der Bomben ist die Nummer der Ausnahme: 2 = Busfehler (eine geschützte
oder fehlende Adresse), 3 = Adressfehler, 4 = unerlaubter Befehl. Ein Adressfehler passiert, wenn ein
Programm ein *Wort* (2 Bytes) an einer *ungeraden* Adresse liest: Das kann der 68000 nicht. Der 6502 und der
Z80 beschweren sich nie - sie lesen jedes Byte überall.

**Big-Endian.** Der 68000 speichert das *obere* Byte zuerst: `$12345678` liegt im Speicher als
`12 34 56 78`. Der 6502 und der Z80 machen es andersherum (B3). Deshalb muss der ST-Client von Quest of the
Four, wie der des QL, die Little-Endian-Zahlen des Protokolls umdrehen.

**Bitplanes.** In der niedrigen Auflösung teilen sich 16 Pixel vier Wörter (8 Bytes). Jedes Wort enthält ein
Bit von jedem der 16 Pixel; die vier Bits eines Pixels zusammen sind seine Farbnummer, 0 bis 15. Die
Farbnummer zeigt in die Palette: 16 Register bei `$FF8240`, jedes ein Wort `$0RGB` mit 3 Bits pro Farbe
(0-7) - 8 x 8 x 8 = 512 Farben.

## 5. Im Netz

Ein FujiNet für den ST gibt es noch nicht. In diesem Kurs kommt der ST auf zwei Wegen ins Netz:

- **Quest of the Four** hat einen ST-Client (`clients/atarist`). Er schickt seine Netzwerkaufrufe als
  kleine Frames über die serielle Schnittstelle (19200 Baud) an eine Brücke auf dem PC,
  `tools/st_bridge.py`, die die TCP-Verbindung herstellt. Im Emulator ist die serielle Schnittstelle ein
  Pseudo-Terminal; an einem echten ST ein Nullmodemkabel.
- Das zweite Ziel des Kits ist **STinG**, der TCP/IP-Stack für TOS: Der ST spricht selbst IP, über SLIP
  oder PPP an der seriellen Schnittstelle zu einem PC, der weiterleitet (`docs/sting.md` im Kit).

Die FujiNet-Firmware hat auch einen Build für die RS-232-Schnittstelle, also ist ein FujiNet an der
seriellen Schnittstelle des ST möglich - nach derselben Idee wie FujiBus über eine serielle Leitung beim QL
(S5).

## 6. Ausprobieren

```sh
tools/machine.sh st
```

Hatari startet einen ST mit 1 MB und EmuTOS: den GEM-Desktop mit Menüleiste und den Laufwerken.
Doppelklicken Sie auf Laufwerk C, um es zu öffnen (das ist der Ordner `stdisk/` des Kits). Es gibt kein
BASIC zum Hineintippen - also schauen Sie mit dem **Debugger** des Emulators hinein, dem Monitor des ST:

- drücken Sie im Hatari-Fenster **AltGr+Pause**: Der ST hält an, und der Debugger antwortet im
  **Terminal**, in dem Sie `machine.sh` gestartet haben
- `m $42e` zeigt den Speicher ab `$42E` (die ersten Bytes der Zeile sind die an dieser Adresse)
- `w $ff8240 $00 $07` schreibt die Bytes `00 07` ab `$FF8240`
- `r` zeigt die Register des 68000, `d` disassembliert, `h` listet alle Befehle
- `c` lässt den ST weiterlaufen

Hatari liest Zahlen mit `$` als Hex. Ohne `$` sind sie dezimal.

## Übungen

1. **Das Ende des RAMs.** `m $42e`: Die ersten vier Bytes sind die Systemvariable phystop. Schreiben Sie
   sie als eine 32-Bit-Zahl. Wie viel RAM ist das? In welcher Bytereihenfolge sind sie gespeichert - und
   wie würde ein 6502 dieselbe Zahl speichern (B3)?
2. **Wo ist der Bildschirm?** `m $44e`: wieder vier Bytes, die Adresse des Bildschirms. Wie weit liegt sie
   unter dem Ende des RAMs, in Bytes? Der Bildschirm braucht 320 x 200 Pixel x 4 Bit. Passt er?
3. **Eine Uhr mit 200 Hz.** `m $4ba` (der Zähler `_hz_200`, 4 Bytes), dann `c`, etwa 10 Sekunden warten,
   AltGr+Pause, noch einmal `m $4ba`. Ziehen Sie ab: Wie viele Sekunden waren Sie weg? Vergleichen Sie mit
   den Uhren des Atari 800XL (50 Hz, S1) und des CPC (`TIME`, 300 Hz, S3).
4. **Eine Farbe von Hand.** Erst vorhersagen: Was passiert bei `w $ff8240 $00 $07`, dann `c`? Welche Teile
   des Bildschirms ändern sich? Probieren Sie es dann aus, und stellen Sie es mit `w $ff8240 $07 $77`
   zurück. Gibt es ein Schattenregister, das Ihre Änderung rückgängig macht, wie beim Atari 800XL (S1)?
5. **Sechs Hex-Ziffern.** Warum haben die Adressen des ST 6 Hex-Ziffern, die des QL 5 und die des C64 4?
   Wie viele Adressleitungen hat jeder Prozessor, und wie viel Speicher erreicht er?
6. **Bomben (Papier).** Ein Programm schreibt ein Wort an Adresse `$000001`. Wie viele Bomben, und warum?
   Und wenn es aus dem User-Modus ein Wort nach `$000400` schreibt? Warum zeigt ein 6502 nie so einen
   Fehler?
7. **Bitplanes (Papier).** Niedrige Auflösung: 320 x 200 Pixel, 4 Bits pro Pixel. Wie viele Bytes hat der
   Bildschirm? Wie viele Bytes hat eine Zeile? Das erste Pixel des Bildschirms hat Farbe 5 (`0101`): In
   welchen der ersten vier Wörter ist sein Bit gesetzt?

## Fragen

- Wofür steht "ST", und was ist am 68000 16 Bit und was 32 Bit?
- Warum haben Musiker den ST gekauft?
- Was ist der IKBD, und welcher andere Rechner in diesem Kurs hat einen Computer in einem Teil (S2)?
- Der ST und der QL benutzen beide die 68000-Familie. Nennen Sie zwei Unterschiede zwischen ihnen.
- Wie kommt der ST-Client von Quest of the Four ohne FujiNet ins Netz?
