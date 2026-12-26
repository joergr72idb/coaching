# Lösungen zu den Rechnern (S1-S9)

Erst versuchen, dann vergleichen. Die Zahlen wurden in den Emulatoren der Kits geprüft (2026-12-06).

## S1 - Atari 800XL

1. 40960 = `$A000`. Dort beginnt das ROM von Atari BASIC: Das RAM darüber ist verdeckt, solange BASIC
   an ist. (Ohne BASIC rückt RAMTOP auf `$C000` hoch: 8 KB mehr.)
2. 52 = `0011 0100`: oberes Nibble 3 = der Farbton, unteres Nibble 4 = die Helligkeit (nur gerade Werte
   zählen: Bit 0 wird ignoriert). `SETCOLOR 4,3,4` macht dasselbe (Register 4 = 712 = der Rahmen).
   `POKE 712,0` ergibt einen schwarzen Rahmen.
3. Nichts Sichtbares, oder ein Flackern: Das Betriebssystem kopiert 710 bei der nächsten vertikalen
   Austastlücke, 1/50 s später, nach `$D018`, und Ihr Wert ist weg. Um eine Farbe zu behalten, schreiben
   Sie den Schatten (710) oder schalten das Kopieren ab.
4. 53248 = `$D000` (GTIA), 53760 = `$D200` (POKEY), 54272 = `$D400` (ANTIC).
5. 1.770.000 / 50 = etwa 35.400 Takte pro Bild. ANTIC nimmt sich einige davon (mehr in Text- und
   hochauflösenden Modi): Ein Programm, das Takte zählt - Musik, Rastereffekte -, muss wissen, wie viele
   übrig bleiben, oder den Bildschirm abschalten (Schnelllader und Demos machen das).

## S2 - Commodore 64

1. -26627 + 65536 = 38909: fast die 38911 vom Startbildschirm (zwei Bytes braucht ein leeres Programm).
   `FRE` liefert eine 16-Bit-Zahl, die BASIC mit Vorzeichen liest: Alles über 32767 kommt negativ heraus.
2. 240 = `1111 0000`. Das Register speichert nur die unteren 4 Bits; die oberen 4 sind nicht
   angeschlossen und werden als 1 gelesen. `and 15` (`0000 1111`) behält die unteren 4 Bits.
3. Zeile 2 (ab 0 gezählt: Zeile 1) beginnt bei 1024 + 40 = 1064; ihr drittes Zeichen (Index 2) ist
   1066 = `$042A`, seine Farbe bei 55296 + 42 = 55338 = `$D82A`.
4. 53248 = `$D000` VIC-II, 54272 = `$D400` SID, 56320 = `$DC00` CIA 1.
5. Vorteil: Das Laufwerk erledigt die Diskettenarbeit selbst (und kann sogar Programme ausführen -
   Schnelllader nutzen das); der C64 ist in der Zeit frei. Nachteil: Kosten (ein zweiter Computer), und
   das langsame serielle Kabel zwischen beiden wird zum Flaschenhals.

## S3 - CPC 6128

1. 16 KB Bildschirm bei `&C000`, die Variablen von Firmware und BASIC oben in `&8000`-`&BFFF`, und die
   zweiten 64 KB, die BASIC nicht für Programme benutzt (sie sind für RAM-Disks, Daten, eingeblendete
   Programme). Das ROM des M4-Boards braucht auch ein paar Bytes: etwa 42.100 statt etwa 42.250.
2. Eine dünne Linie oben am Bildschirm: 80 Bytes = die erste Pixelzeile über die ganze Breite. `&C800`
   ist die zweite Pixelzeile der ersten Zeichenzeile (jede Pixelzeile einer Zeichenzeile liegt `&800`
   weiter); `&C050` (80 Bytes weiter) ist die erste Pixelzeile der zweiten Zeichenzeile.
3. `PEEK` liest Speicher, `INP` liest einen I/O-Port: zwei verschiedene Bereiche, mit verschiedenen
   Signalen auf dem Bus (`/MREQ` gegen `/IORQ` beim Z80). Die Chips sitzen im I/O-Bereich, also zeigt
   die Speicheraufteilung nur RAM und ROM.
4. Je 16.000 Bytes: Modus 0 4 Bits pro Pixel (16 Farben) x 160 x 200; Modus 1 2 Bits (4 Farben) x
   320 x 200; Modus 2 1 Bit (2 Farben) x 640 x 200. 160 x 200 x 4 Bit = 128.000 Bit = 16.000 Bytes - die
   16 KB bei `&C000` (16.384, ein paar Bytes bleiben ungenutzt).
5. `EVERY 25 GOSUB 100`. `TIME/300` zählt die Sekunden seit dem Einschalten (TIME ist in 1/300 s).

## S4 - Apple IIe

1. -16384 + 65536 = 49152 = `$C000`, die Tastatur. Eine 16-Bit-Adresse, mit Vorzeichen gelesen:
   Applesoft nimmt beide Formen. Alte Programme benutzen die negative, weil Integer BASIC, das erste
   BASIC des Apple II, nur ganze Zahlen von -32768 bis 32767 kannte.
2. 13 ist RETURN (die zuletzt gedrückte Taste). `$C010` löscht Bit 7 ("Taste wartet").
3. -16336 + 65536 = 49200 = `$C030`. Jeder Zugriff bewegt den Lautsprecher; der Wert wird nirgends
   gespeichert. `FOR I=1 TO 100: POKE -16336,0: NEXT` - ein Brummen, kein sauberer Ton: BASIC ist für
   einen Ton zu langsam und zu ungleichmäßig. Maschinenprogramme machen auf diese Art Musik.
4. 1152 = `$0480` ist Zeile 1 (die zweite Zeile, ab 0 gezählt). 1064 = `$0428` ist Zeile 8 (die neunte
   Zeile): Das `C` erscheint mitten auf dem Bildschirm, nicht in Zeile 2.
5. `A9 C4` LDA #$C4 (der Code von `D`), `8D 01 04` STA $0401, `60` RTS: Ein `D` erscheint in der zweiten
   Spalte der ersten Zeile - neben dem `A`.
6. Der C64: Seine BASIC-Programme beginnen ebenfalls bei `$0801` = 2049. Beide BASICs stammen von
   Microsoft.

## S5 - Sinclair QL

1. 262144 = `$40000`, 131072 = `$20000`. Das RAM reicht von `$20000` (an seinem Anfang liegt der
   Bildschirm) bis `$3FFFF`: `$40000 - $20000 = $20000` = 131.072 Bytes = 128 KB.
2. Der 68008 hat 20 Adressleitungen: 2^20 = 1 MB = `$00000`-`$FFFFF`, 5 Hex-Ziffern (jede Ziffer sind 4
   Leitungen). Der 6510 hat 16: 64 KB, 4 Ziffern.
3. Modus 4: 512 x 256 x 2 Bit = 262.144 Bit = 32.768 Bytes. Modus 8: 256 x 256 x 4 Bit = ebenfalls
   32.768 Bytes. Beide passen genau in die 32 KB bei `$20000`-`$27FFF`.
4. `$4C000` -> `$0C000` (A18 wird ignoriert: `$40000` abziehen); `$CC000` -> ebenfalls `$0C000` (A18 und
   A19 ignoriert: `$C0000` abziehen). Beim Start sucht QDOS ROMs bei `$0C000` und im Erweiterungsbereich
   bei `$C0000`-`$DC000`: Es findet das ROM des Moduls ein zweites Mal bei `$CC000`. Das FujiNet-ROM prüft,
   ob sein Treiber schon eingebunden ist, damit er nicht zweimal eingebunden wird.
5. ```
   200 DEFine PROCedure table(n)
   210   FOR i=1 TO 10: PRINT n;" x ";i;" = ";n*i
   220 END DEFine
   ```
   Dann `table 7`.

`ver$` liefert im Emulator `JSL1`: das Minerva-ROM, ein späterer freier Ersatz für das ROM des QL. Ein
originaler QL sagt z.B. `JM` oder `JS`.

## S6 - Atari ST

(Geprüft in Hatari 2.5 mit EmuTOS 1.4 auf einem ST mit 1 MB, 2026-12-07.)

1. `00 10 00 00` = `$00100000` = 1.048.576 Bytes = 1 MB: phystop ist die erste Adresse *nach* dem RAM.
   Big-Endian, das obere Byte zuerst. Ein 6502 würde dieselbe Zahl Little-Endian speichern: `00 00 10 00`.
2. `00 0F 80 00` = `$000F8000`. `$100000 - $F8000 = $8000` = 32.768 Bytes unter dem Ende des RAMs. Der
   Bildschirm braucht 320 x 200 x 4 Bit = 256.000 Bit = 32.000 Bytes: Er passt, mit 768 Bytes Luft. TOS
   legt den Bildschirm ganz nach oben ins RAM, damit Programme darunter einen zusammenhängenden Block
   bekommen.
3. Die Differenz geteilt durch 200 ergibt die Sekunden (2.000 für 10 Sekunden). Der ST zählt viermal so oft
   wie der 800XL (50 Hz) und seltener als `TIME` beim CPC (300 Hz). Der ST-Client von Quest of the Four
   benutzt diesen Zähler als Uhr.
4. Farbe 0 wird `$0007`: reines Blau (R 0, G 0, B 7). Alles, was in Farbe 0 gezeichnet ist, wird blau, wo
   vorher Weiß war: der Rand um das Bild, die Menüleiste, die Beschriftungen unter den Symbolen. Der grüne
   Desktop wird blaugrün: Sein Muster ist ein Schachbrett aus grünen Punkten und Punkten in Farbe 0. Es
   bleibt blau (zehn Sekunden später immer noch `00 07`): Der ST hat keine Schattenregister, die das
   Betriebssystem 50-mal pro Sekunde kopiert (der 800XL hat welche, S1) - das Palettenregister *ist* die
   Farbe. `$0777` ist wieder Weiß.
5. Der 68000 hat 24 Adressleitungen: 2^24 = 16 MB = `$000000-$FFFFFF`, 6 Hex-Ziffern. Der 68008 des QL hat 20
   (1 MB, 5 Ziffern), der 6510 des C64 hat 16 (64 KB, 4 Ziffern). Jede Hex-Ziffer sind 4 Leitungen.
6. Ein Wort nach `$000001` zu schreiben ist eine ungerade Adresse: Adressfehler, **3 Bomben**. `$000400`
   liegt in den geschützten ersten 2 KB: aus dem User-Modus ist das ein Busfehler, **2 Bomben**. Ein 6502
   liest und schreibt nur einzelne Bytes, "ungerade" gibt es für ihn also nicht, und er hat überhaupt
   keinen geschützten Speicher.
7. 320 x 200 x 4 Bit = 32.000 Bytes. Eine Zeile: 320 Pixel x 4 Bit = 1.280 Bit = 160 Bytes (20 Gruppen zu 16
   Pixeln x 8 Bytes). Farbe 5 = `0101`: Bit 0 (das niedrigste) kommt ins erste Wort, Bit 1 ins zweite,
   Bit 2 ins dritte, Bit 3 ins vierte. Also ist das höchste Bit (Bit 15) des ersten und des dritten Worts
   gesetzt, im zweiten und vierten ist es gelöscht.

## S7 - IBM PC/AT

1. `B800:0000` = `B800` x 16 + 0 = `B8000`. `0040:0013` = `00400` + `13` = `00413` (das Wort des BIOS
   mit der Speichergröße in KB). `B800:00A0` = `B80A0`. Andere Schreibweisen für `B8000`: `B000:8000`,
   `B7FF:0010`, `A801:FFF0`, ... Jedes Segment von `A801` bis `B800` passt mit dem richtigen Offset:
   4096 Möglichkeiten. Deshalb können zwei verschiedene Zeiger dasselbe Byte meinen.
2. 2^20 = 1.048.576 Bytes = 1 MB: `00000`-`FFFFF`, 5 Hex-Ziffern. 640 KB = 655.360 = `A0000`: die
   erste Adresse des Videobereichs. Die 24 Leitungen (16 MB) wirken nur im Protected Mode; DOS läuft
   im Real Mode, der sich wie ein 8086 mit 20 Leitungen verhält. (Ein Trick erreicht 64 KB mehr: die
   21. Leitung, A20, ergibt die „High Memory Area" knapp über 1 MB.)
3. 80 x 25 x 2 = 4000 Bytes (`FA0`). Eine Zeile hat 80 x 2 = 160 = `A0` Bytes: Die zweite Zeile beginnt
   bei `B800:00A0`. Das erste Zeichen steht bei `B800:0000`, seine Farbe bei `B800:0001`.
4. `mem` zeigt **512K** konventionellen Speicher (ausprobiert am 2026-12-10): DOS kann `00000`-`7FFFF`
   nutzen. Das PC-Kit stellt im CMOS des AT 512 KB Grundspeicher ein, wie bei einem AT mit 512 KB auf
   der Platine; IBMs 128-KB-Karte brachte ihn auf 640 KB. Die Speicherkarte würde 640 KB erlauben; der
   Rechner hat einfach weniger.
5. Eintrag = Nummer x 4. `F5` x 4 = `3D4`: bei `0000:03D4`. `21` x 4 = `84`: bei `0000:0084`.

`FUJINET.SYS` meldet beim Start: Port 3F8h (COM1), 115200 Baud, die Firmware-Version und „INT F5
Functions installed". `hello` gibt die DOS-Version aus (7.10 bei FreeDOS) und prüft INT F5.

## S8 - ZX Spectrum

1. 256 x 192 = 49.152 Bit = 6144 Bytes (16384-22527). 32 x 24 = 768 Attributbytes (22528-23295).
   Zusammen 6912 Bytes. Die Bitmap des C64 braucht 8000 + 1000 = 9000 Bytes für 320 x 200.
2. 56 = `0011 1000`: FLASH 0, BRIGHT 0, PAPER `111` = 7 (weiß), INK `000` = 0 (schwarz): schwarz auf
   weiß, die Grundeinstellung des Spectrum.
3. 178 = `1011 0010`: FLASH 1, BRIGHT 0, PAPER `110` = 6 (gelb), INK `010` = 2 (rot). Der linke obere
   8x8-Block wird gelb, alles darin Gezeichnete rot, und beide tauschen ständig (FLASH). Ausprobiert am
   2026-12-10: Die erste Ziffer auf dem Bildschirm blinkte rot auf gelb.
4. PROG, wo das BASIC-Programm beginnt: 23755 (ausprobiert am 2026-12-10). Ein Byte zählt nur bis 255,
   also braucht die Adresse zwei: 23755 = 92 x 256 + 203. Der Z80 speichert das **niedrige Byte
   zuerst** (203 bei 23635, 92 bei 23636): Little-Endian, wie der 6502. Der 68000 (S6) speichert das
   hohe Byte zuerst.
5. 65535 - 65368 + 1 = 168 Bytes = 21 Zeichen zu 8 Bytes (sie liegen im Grafikmodus auf den Tasten A
   bis U).

Die Werte des Spectrum: RAMTOP (23730) = 65367, P_RAMT (23732) = 65535 (das letzte RAM-Byte eines
48K), UDG (23675) = 65368, CHANS (23631) = 23734.

## S9 - Amiga

(Geprüft am 2026-12-26 im Amiga-Kit: FS-UAE 3.1.66, Amiga 500, AROS-ROM SVN50730, über `tools/mcp_talk.py`.
Die Offsets der Strukturen stammen aus `exec/libraries.i` und `exec/execbase.i` im NDK. Mit einem
echten Kickstart oder einer anderen Speicherausstattung sind die Adressen anders, die Überlegung bleibt dieselbe.)

1. `00 C0 05 8C` = `$00C0058C`: exec.library liegt bei `$C0058C`, im „Slow"-RAM der Trapdoor-Karte
   (`$C00000`-`$C7FFFF`), nicht im Chip-RAM. Big-Endian: das höherwertige Byte zuerst. Eine feste
   Adresse genügt, weil exec.library weiß, wo alles andere ist: ihre Listen der Bibliotheken, Devices
   und Tasks. Jedes Programm beginnt bei Adresse 4 und fragt Exec nach dem Rest, über den Namen. Deshalb
   können sich ROM und RAM-Aufteilung ändern, ohne dass Programme kaputtgehen.
2. Bei Offset 20: `00 33` = Version 51, bei 22: `00 03` = Revision 3: exec.library 51.3, dieselbe 51,
   die `hello` ausgab (`exec.library version 51`). AROS zählt eigene Versionen. Das Exec von
   Kickstart 1.3 hat Version 34, das von 3.1 Version 40.
3. Offset 38: `FF 3F FA 73`. NOT `$00C0058C` = `$FF3FFA73`: Es passt. Nach einem Reset schaut Exec auf
   Adresse 4 und prüft, ob Basis und Komplement noch zusammenpassen. Wenn ja, hat das RAM überlebt,
   und Exec kann Dinge wie die Reset-Vektoren (`ColdCapture`) und RAM-Disks behalten. Wenn nein,
   fängt es von vorn an. Ein zufälliges Bitmuster passt selten durch Zufall zu seinem eigenen
   Gegenteil.
4. Offset 62: `00 08 00 00` = `$80000` = 512 KB Chip-RAM (`$000000`-`$07FFFF`). Den Bildschirm lesen
   Agnus und Denise per DMA, ohne die CPU, und die Chips erreichen nur das Chip-RAM. Die Struktur von
   exec.library liest immer nur die CPU, also kann sie in jedem RAM liegen.
5. `11 11 4E F9 00 F8 00 F8`: Kennung `$1111`, dann `JMP $00F800F8`. `disassemble` zeigt
   `jmp $F800F8`. Der Text bei `$F80018` ist `AROS ROM`. (Die Sprungtabelle funktioniert genauso: Bei
   der Basis von Exec minus 552, `$C00364`, zeigt `disassemble` `jmp $FE9860`, dort im ROM liegt
   `OpenLibrary`.)
6. Nach `newshell` gibt es einen `CLI`-Prozess und einen `CON`-Prozess mehr (der Handler für das neue
   Fenster): 17 *wartende* Einträge vorher, 19 nachher, dazu die Zeile `ThisTask` (der Task, der lief,
   als der Emulator zwischen zwei Bildern anhielt; hier console.device, das auch in der Liste steht).
   Fast alles wartet. Ein wartender Task kostet keine Rechenzeit. Er wird erst bereit, wenn sein
   Signal kommt (eine Taste, eine Nachricht, ein Timer). So kann Exec von sich aus zwischen den
   bereiten Tasks wechseln, und Dutzende wartende kosten nichts.
7. 320 x 256 x 5 Bit = 409.600 Bit = 51.200 Bytes, viel mehr als die 32.000 Bytes des ST (320 x 200 x
   4 Bit). PAL hat 256 Zeilen statt 200, und es gibt eine fünfte Bitplane. 4 + 4 + 4 Bit = 12 Bit = 4096 Farben zur
   Auswahl. Der Shifter des ST hat je 3 Bit, 512 Farben.
