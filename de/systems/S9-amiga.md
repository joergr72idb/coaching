# S9: Der Amiga - eigene Chips, ein Copper und ein echtes Multitasking-System

1985 konnte der Amiga, was andere Heimcomputer nicht konnten: 4096 Farben, vier Stimmen mit gesampeltem
Klang und mehrere Programme gleichzeitig, jedes in seinem eigenen Fenster. Dafür hatte er drei eigene
Chips und ein Betriebssystem, das seiner Zeit Jahre voraus war. In dieser Lektion schauen Sie in das
laufende System hinein: seine Tasks, seine Bibliotheken und die eine feste Adresse, von der alles
ausgeht.

Antworten in `notes/S9.md`, Lösungen in `systems/answers.md`, Abschnitt S9.

## 1. Der Rechner

- Entworfen hat ihn **Amiga Corporation**, eine kleine Firma in Kalifornien. Ihr Chip-Entwickler war
  **Jay Miner**, der vorher die Chips der Atari 400/800 entworfen hatte (S1). **Commodore** (S2) kaufte
  die Firma 1984.
- Der **Amiga 1000** kam im **Juli 1985**. Der **Amiga 500** (1987) steckte ihn in ein Tastaturgehäuse
  mit 3,5"-Laufwerk, für zu Hause, und wurde das Modell, das jeder kannte. Später kamen der A2000
  (mit Steckplätzen), der A600 und der **A1200** (1992, die AGA-Chips).
- Mehrere Millionen Amigas wurden verkauft. Deutschland und Großbritannien gehörten zu seinen größten
  Märkten. Spiele, Demos und Videoarbeit (Video Toaster, die Fernsehserie *Babylon 5*) machten ihn
  berühmt.
- Commodore ging im **April 1994** in Konkurs. Der Amiga lebte mit seinen Fans weiter, und AmigaOS
  wird bis heute weiterentwickelt.

## 2. Innen

| Teil | Amiga 500 |
|---|---|
| CPU | Motorola **68000**, 7,09 MHz (PAL): dieselbe CPU wie im Atari ST (S6) |
| RAM | 512 KB **Chip-RAM**; mit der Karte im Erweiterungsschacht (*Trapdoor*) weitere 512 KB ab `$C00000` |
| ROM | **Kickstart**, 256 KB (1.2/1.3) oder 512 KB (ab 2.0): der Kern des Betriebssystems |
| **Agnus** | der DMA-Controller: holt Bild, Ton und Diskettendaten selbst aus dem Chip-RAM. In ihm stecken der **Copper** und der **Blitter** |
| **Denise** | macht aus Bitplanes Pixel, 8 Hardware-Sprites |
| **Paula** | 4 Tonkanäle (8-Bit-Samples per DMA), die Diskette, die **serielle Schnittstelle**, die Interrupts |
| 2 x 8520 CIA | Timer, Tastatur, Parallelport, die Maustasten |
| Video | 320 x 256 (PAL) mit bis zu 32 von **4096** Farben; 640 x 256 mit 16; HAM zeigt alle 4096 auf einmal |
| Speicher | 3,5"-Diskette, 880 KB |

Die drei Chips (OCS, das *Original Chip Set*) arbeiten per **DMA**: Sie lesen den Speicher ohne die
CPU. Sie erreichen nur das **Chip-RAM**. Bildschirm, Klänge und Diskettenpuffer müssen dort liegen.
Anderes RAM (*Fast-RAM*, oder *Slow-RAM* wie das der Trapdoor-Karte) ist nur für Programme und Daten.

Der **Copper** ist ein winziger Koprozessor mit drei Befehlen: WAIT auf eine Bildschirmposition, MOVE
eines Werts in ein Chip-Register, SKIP. Sein Programm, die *Copper-Liste*, kann Farben mitten im Bild
ändern, in jeder Zeile. Jay Miner hatte dieselbe Idee schon beim Atari umgesetzt: die Display List und ihre
Interrupts (S1). Der **Blitter** kopiert und verknüpft Speicher-Rechtecke und zeichnet Linien,
schneller als der 68000.

## 3. Die Speicheraufteilung (Amiga 500)

```
$000000-$07FFFF   Chip-RAM, 512 KB (Adresse 4: der Zeiger auf exec.library)
$A80000-$B7FFFF   (nur in diesem Emulator: 1 MB zusätzliches RAM, das FS-UAE für AROS einblendet)
$BFD000           CIA-B (auf den geraden Bytes)
$BFE001           CIA-A (auf den ungeraden Bytes): Bit 6 = linke Maustaste, 0 = gedrückt
$C00000-$C7FFFF   „Slow"-RAM, die 512 KB der Trapdoor-Karte
$DFF000-$DFF1FF   die Register der eigenen Chips: $DFF180 = COLOR00, die Hintergrundfarbe
$F80000-$FFFFFF   ROM: Kickstart (oder AROS)
```

Wie beim ST legt der 68000 das höherwertige Byte zuerst ab (Big-Endian). Und wie beim ST ist ein Wort
oder Langwort an einer ungeraden Adresse ein Fehler.

## 4. Was ihn besonders macht

**Präemptives Multitasking.** **Exec**, der Kern des Systems, wechselt von sich aus viele Male pro
Sekunde zwischen den Tasks (über den Timer-Interrupt). Ein Programm muss die CPU nicht selbst abgeben,
was 1985 bei Heimcomputern selten war. Jeder Task hat eine **Priorität**. Ein Task, der auf etwas wartet (eine Taste, einen
Diskettenblock, eine Nachricht), braucht gar keine Rechenzeit. Ein **Prozess** ist ein Task, der
zusätzlich AmigaDOS benutzen kann (Dateien, eine Shell).

**Nur eine feste Adresse.** Außer der Hardware hat das System genau eine feste Stelle: **Adresse 4**
enthält einen Zeiger auf `exec.library`. Alles andere wird von dort aus gefunden. Andere Bibliotheken
öffnet ein Programm über ihren Namen: `OpenLibrary("dos.library", 0)` liefert, wo sie diesmal im
Speicher liegt. Die Funktionen einer Bibliothek stehen in einer Sprungtabelle *unterhalb* ihrer
Basisadresse, je 6 Bytes. `OpenLibrary` selbst liegt bei der Basis von Exec minus 552. So kann das
Betriebssystem überall liegen, und ein neues ROM macht kein Programm kaputt, das sich an die Regeln hält.

**Kickstart und Workbench.** Im ROM steckt der Kern: Exec, Grafik, Intuition (Fenster), Teile von
AmigaDOS. Der Desktop, die **Workbench**, und die Shell-Befehle (`dir`, `list`, `avail`) kamen früher von der
Workbench-Diskette. Auch AmigaBASIC (von Microsoft) lag auf der Workbench-Diskette. Ein BASIC im ROM
gibt es nicht.

**Guru Meditation.** Wenn ein Programm das ganze System abstürzen ließ, zeigte ein rot blinkender
Kasten „Guru Meditation" und eine Fehlernummer. Ohne Speicherschutz konnte ein schlechtes Programm alle
anderen mitreißen.

**AROS.** Commodores Kickstart wird immer noch verkauft und ist urheberrechtlich geschützt. **AROS** ist eine
freie, offene Neuentwicklung von AmigaOS 3.1, geschrieben nach den dokumentierten Schnittstellen. Sein
ROM-Ersatz für den 68000 startet im Emulator ohne ein Commodore-ROM. Das Kit benutzt ihn. Das ROM von AROS hat weniger Teile als ein
Kickstart. Zum Beispiel fehlt `serial.device`, also steuert der FujiNet-Code des Kits Paulas serielle
Register selbst.

## 5. Im Netz

Der Amiga hat eine serielle Schnittstelle (Paula, ein 25-poliger Stecker). Das Amiga-Kit
(`development-kit-amiga-and-fujinet`, öffentlich) nutzt sie für FujiNet: FujiBus-Pakete gehen über die
serielle Leitung zu FujiNet-PC, gebaut als RS-232-FujiNet. Im Emulator ist das „Kabel" eine Pipe auf
dem PC (`tools/ptybridge.py`). Ein echter Amiga bekäme ein echtes serielles Kabel zu einem echten
FujiNet: dieselben Pakete, ein anderer Draht. Das Kit übersetzt C mit vbcc (unter Linux) oder GCC 6.5
aus amiga-gcc (unter macOS), mit dem NDK, Commodores Entwickler-Headern.

## 6. Ausprobieren

```sh
tools/machine.sh amiga
```

Ein Amiga 500 mit AROS startet in einem Fenster. Zuerst läuft das `hello` des Kits: Es zeigt die
Exec-Version und holt eine Zeile über FujiNet. Dann wartet eine Shell: `1>`. Die Tastatur ist eine
amerikanische: Auf einer deutschen Tastatur sind Y und Z vertauscht. Tippen Sie:

| Tippen | Was passiert |
|---|---|
| `echo hello` | ein eigener Befehl der Shell |
| `resident` | die Befehle, die die Shell eingebaut hat |
| `dir` | `object not found`: Das ROM von AROS hat keinen `C:`-Ordner mit `dir`. Der kam von der Workbench-Diskette |
| `newshell` | eine zweite Shell öffnet sich: Prozess 2, in einem eigenen Fenster, gleichzeitig |

Der Rechner hat auch einen Debugger-Anschluss: `machine.sh` startet ihn mit eingeschaltetem
MCP-Server des Kits (Einheit 16). In einem zweiten Terminal, aus diesem Ordner:

```sh
A=../development-kit-amiga-and-fujinet/tools/amiga_mcp.py
tools/mcp_talk.py $A read_memory '{"addr": "$4", "length": 4}'
tools/mcp_talk.py $A tasks
tools/mcp_talk.py $A libraries
tools/mcp_talk.py $A disassemble '{"addr": "$F80002", "count": 2}'
```

`read_memory` zeigt die Bytes, `tasks` die Task-Listen von Exec, `libraries` seine
Bibliotheksliste. Die eigenen Chips (`$DFF000`) und die CIAs lassen sich so nicht lesen: Das Lesen
mancher ihrer Register verändert sie.

## Übungen

1. **Adresse 4.** Lesen Sie die 4 Bytes bei `$4`. Wo liegt `exec.library`? In welchem RAM
   (Speicheraufteilung)? Warum braucht das ganze System nur diese eine feste Adresse?
2. **Der Bibliothekskopf.** Eine Bibliothek beginnt mit einem Knoten (14 Bytes), dann Flags, Größen,
   und bei Offset 20 die **Version** (ein Wort), bei 22 die **Revision**. Lesen Sie 64 Bytes ab der
   Basis von Exec. Welche Version und Revision? Vergleichen Sie mit der Ausgabe von `hello`.
3. **Eine Sicherheitsprüfung.** Bei Offset 38 steht `ChkBase`: die Basisadresse mit allen Bits
   umgedreht (`NOT Basis`). Finden Sie sie in Ihrem Auszug und prüfen Sie sie. Warum speichert Exec
   seine eigene Adresse ein zweites Mal, invertiert? (Denken Sie an einen Reset: Ist das RAM noch
   gut?)
4. **Chip-RAM.** Bei Offset 62 steht `MaxLocMem`, das obere Ende des Chip-RAMs. Wie viel Chip-RAM hat
   dieser Amiga? Warum muss der Bildschirm im Chip-RAM liegen, die Struktur von `exec.library` aber
   nicht?
5. **Das ROM.** Lesen Sie 32 Bytes bei `$F80000`. Das erste Wort ist eine Kennung, das nächste ist
   `$4EF9`: der `JMP` des 68000 zu einer langen Adresse. Wohin springt er? Prüfen Sie es mit
   `disassemble`. Welchen Text finden Sie in den ersten 32 Bytes?
6. **Tasks.** Rufen Sie `tasks` auf, tippen Sie dann `newshell` im Amiga und rufen Sie `tasks` noch
   einmal auf. Was ist neu? Wie viele Tasks *warten*, und warum ist das gut für ein System, das von
   sich aus zwischen Tasks wechselt?
7. **Der Bildschirm.** 320 x 256 Pixel mit 32 Farben = 5 Bitplanes. Wie viele Bytes sind das?
   Vergleichen Sie mit dem ST (S6, 32.000 Bytes für 16 Farben). Ein Farbregister hat je 4 Bit für Rot,
   Grün und Blau: Aus wie vielen Farben kann es wählen?

## Fragen

- Was machen Agnus, Denise und Paula jeweils, und warum müssen Bildschirm und Ton im Chip-RAM liegen?
- Worin gleicht der Copper der Display List des Atari? Wer hat beide entworfen?
- Warum kann AmigaOS überall im Speicher liegen? Was muss ein Programm wissen, um `OpenLibrary`
  aufzurufen?
- Was ist AROS, und warum benutzt das Kit es statt eines Kickstarts?
- Was konnte Exec 1985, was C64 und Spectrum nicht konnten, und was fehlte ihm (denken Sie an den Guru)?
