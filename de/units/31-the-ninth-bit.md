# Einheit 31: Das neunte Bit - Sprites und der SID auf dem C64

Ein Glühwürmchen fliegt zum Mond. Es kommt nie an: Lange vor dem rechten Rand verschwindet es und taucht links wieder auf. Und sein Glockenton erklingt einmal und dann nie wieder.
Das Programm hat keinen Tippfehler, und der Compiler ist zufrieden. Beide Fehler sind Klassiker, die in den 1980er Jahren jeder C64-Programmierer kennengelernt hat: Der eine ist ein Bit,
das in einem anderen Register wohnt, der andere eine Taste, die niemand loslässt. Das **Chips**-Feld der Retro Workbench (seit 0.1.15 auch auf dem C64) zeigt
beide, sogar im Soundchip, dessen Register ein Programm nicht lesen kann. Antworten kommen in `notes/31.md`.

**Wann:** nach B4 (Hexadezimal), S2 (der C64) und Einheit 25 (der Inspector). Sie brauchen das C64-Kit (ab v1.10, eingerichtet), `../retro-workbench` und VS Code mit
der Workbench ab 0.1.15 (`tools/prepare.sh --workbench` holt beides). Bleiben Sie im Kursordner und in **einem** Terminal: Spätere Übungen benutzen `U`,
`KIT` und `c64`. Nehmen Sie Kopfhörer, oder stellen Sie den Ton leiser.

## Übung 1 - der Patient

```sh
U=$PWD/sandbox/u31
KIT=$(cd ../development-kit-c64-and-fujinet && pwd)
make -s -C $KIT new DIR=$U NAME=firefly
cat > $U/core/main.c <<'END'
/* The firefly: it flies from the left edge to the right one, over the moon, again and again.
 * A chime, an A (440 Hz), sounds whenever it sets off. */
#include <string.h>
#include "retro_platform.h"

#define POKE(a, v) (*(volatile unsigned char *)(a) = (unsigned char)(v))
#define PEEK(a)    (*(volatile unsigned char *)(a))
#define PICTURES   ((unsigned char *)0xE000)    /* 64 bytes for each sprite */
#define POINTERS   ((unsigned char *)0xCFF8)    /* the screen at $CC00 + 1016 */

static const unsigned char firefly[63] = {
    0x03,0x03,0x00, 0x01,0x86,0x00, 0x00,0x48,0x00, 0x00,0xFC,0x00,
    0x01,0xFE,0x00, 0x19,0xFE,0x60, 0x3D,0xFE,0xF0, 0x7E,0xFD,0xF8,
    0x7F,0x7B,0xF8, 0x3F,0x7B,0xF0, 0x0F,0x7B,0xC0, 0x00,0xFC,0x00,
    0x01,0xFE,0x00, 0x01,0xFE,0x00, 0x01,0xFE,0x00, 0x00,0xFC,0x00,
    0x00,0x78,0x00, 0x00,0x30,0x00, 0x00,0x00,0x00, 0x00,0x00,0x00,
    0x00,0x00,0x00
};
static const unsigned char moon[63] = {
    0x00,0x7E,0x00, 0x01,0xF8,0x00, 0x07,0xE0,0x00, 0x0F,0xE0,0x00,
    0x0F,0xC0,0x00, 0x1F,0x80,0x00, 0x3F,0x80,0x00, 0x3F,0x80,0x00,
    0x3F,0x80,0x00, 0x3F,0x80,0x00, 0x3F,0x80,0x00, 0x3F,0x80,0x00,
    0x3F,0xC0,0x00, 0x3F,0xE0,0x00, 0x3F,0xE0,0x00, 0x1F,0xF8,0x00,
    0x0F,0xFE,0x10, 0x0F,0xFF,0xF0, 0x07,0xFF,0xE0, 0x01,0xFF,0x80,
    0x00,0x7E,0x00
};
unsigned int flights;

void setup(void)
{
    memcpy(PICTURES, firefly, 63);
    memcpy(PICTURES + 64, moon, 63);
    POINTERS[0] = 128;                  /* $C000 + 128 * 64 = $E000 */
    POINTERS[1] = 129;
    POKE(0xD001, 108);                  /* the firefly's height */
    POKE(0xD027, 13);                   /* light green */
    POKE(0xD002, 300 - 256);            /* the moon at 300, 100 */
    POKE(0xD010, 2);
    POKE(0xD003, 100);
    POKE(0xD028, 7);                    /* yellow */
    POKE(0xD015, 3);                    /* both on */
}

void place(unsigned int x)
{
    POKE(0xD000, x);
}

void chime(void)
{
    POKE(0xD400, 0x45);                 /* 7493 = 440 Hz * 16777216 / 985248 */
    POKE(0xD401, 0x1D);
    POKE(0xD405, 0x09);                 /* attack 2 ms, decay 750 ms */
    POKE(0xD406, 0x00);                 /* sustain 0: the tone dies away */
    POKE(0xD418, 0x0F);                 /* full volume */
    POKE(0xD404, 0x11);                 /* triangle, key down */
}

int main(void)
{
    unsigned int x, start;

    rp_init();
    rp_text(2, 2, "THE FIREFLY VISITS THE MOON", 27);
    setup();
    for (;;) {
        ++flights;
        chime();
        for (x = 24; x < 344; x += 2) {
            place(x);
            start = rp_clock();
            while (rp_clock() == start)
                ;
        }
    }
}
END
cat > $U/retroworkbench.json <<END
{ "retroworkbench": "0.1", "name": "The firefly", "machines": { "c64": {
  "dir": "platforms/c64", "build": "make DEV=$KIT", "program": "platforms/c64/firefly.prg" } } }
END
mkdir -p $U/.vscode
echo '{ "retroWorkbench.kitFolders": ["../../.."] }' > $U/.vscode/settings.json
make -s -C $U/platforms/c64 DEV=$KIT && ls -l $U/platforms/c64/firefly.prg
```

Lesen Sie `main.c`, bevor Sie etwas starten (die beiden Bilder können Sie überspringen). Ein Sprite ist 24 x 21 Punkte groß; der linke Rand des Bildes liegt bei x = 24, der rechte bei x = 343.

1. Wie viele Schritte hat ein Flug, und wie lange dauert er? (`rp_clock` zählt 60-mal pro Sekunde.)
2. Was werden Sie sehen, und wie oft werden Sie den Glockenton hören? Schreiben Sie es auf.
3. `place()` bekommt ein `unsigned int`. Wie viele Bits hat es, und wie viele davon gibt `POKE` weiter?

## Übung 2 - wo ist das Glühwürmchen?

Öffnen Sie `sandbox/u31` in VS Code mit der Workbench, vertrauen Sie dem Ordner, öffnen Sie den **Inspector** des C64, und drücken Sie **Start emulator**.

1. Beobachten Sie zwei Flüge, und vergleichen Sie mit Ihrer Vorhersage. Wo verschwindet das Glühwürmchen, und wo kommt es wieder?
2. Drücken Sie in **Chips** ein paarmal **Refresh**, und schauen Sie in die Gruppe *Sprites*. Notieren Sie jedes Mal `SP0X`. Welcher ist der größte Wert, den Sie erwischen? Was kommt nach `$FE`?
3. Jetzt der Mond, `SP1X`: Sein Wert hat drei Stellen. Wo ist die erste gespeichert? Schauen Sie auf `MSIGX` und in `setup()`.
4. Beenden Sie den Satz: „Das Glühwürmchen kommt nicht über 255 hinaus, weil ..."

## Übung 3 - eine halbe Reparatur und eine ganze

1. Das neunte Bit ist `x >> 8`. Ergänzen Sie diese Zeile in `place()`, bauen Sie in VS Code, und starten Sie den Emulator neu:

   ```c
       POKE(0xD010, x >> 8);
   ```

   Das Glühwürmchen fliegt durch. Was stimmt *jetzt* nicht? Finden Sie den Grund im Feld, bevor Sie weiterlesen.
2. `$D010` enthält ein Bit für jedes der acht Sprites. Wessen Bits haben Sie überschrieben? Reparieren Sie es so, dass sich nur das Bit des Glühwürmchens ändert. Dieses Register kann man lesen, also
   hilft `PEEK`.
3. Es gibt einen zweiten Weg ohne `PEEK`. Welchen, und wann geht er schief? (Denken Sie an ein drittes Sprite, das eine Kollegin oder ein Kollege ergänzt.)
4. Zwischen den beiden POKEs hat das Glühwürmchen das neue niedrige Byte und das alte neunte Bit. Bei welchem Schritt spielt das eine Rolle, und was sähe man für einen Augenblick? Wie könnte ein
   Programm das vermeiden?

## Übung 4 - das Bild hinter der Nummer

Schließen Sie den Emulator. Starten Sie ihn aus einem **zweiten Terminal** im Kursordner, damit das erste mit ihm sprechen kann:

```sh
make -s -C ../development-kit-c64-and-fujinet mcp PROGRAM=$PWD/sandbox/u31/platforms/c64/firefly.prg
```

Im ersten Terminal, wenn das Glühwürmchen fliegt:

```sh
c64() { python3 tools/mcp_talk.py $KIT/tools/c64_mcp.py "$@" | sed -n '/^   /p'; }
c64 read_memory '{"addr": "$CFF8", "length": 2}'
c64 read_memory '{"addr": "$E000", "length": 63, "bank": "ram"}'
```

1. Die erste Antwort ist `80 81`: Dort sind die beiden Bilder. Rechnen Sie beide Adressen aus: VIC-Bank `$C000` + Nummer × 64. (Ein Sprite hat 63 Bytes. Warum 64?)
2. Zeichnen Sie die ersten vier Zeilen des Glühwürmchens auf Karopapier: 3 Bytes pro Zeile, jedes Bit ein Punkt. Was sehen Sie?
3. Lesen Sie `$E000` noch einmal ohne `"bank": "ram"`. Etwas anderes! Was sieht der Prozessor dort, und was sieht der VIC-II? (S2, Abschnitt 3)
4. Zwei Bytes, und der Mond ist viermal so groß. Wie viel mehr Speicher braucht das größere Bild?

   ```sh
   c64 write_memory '{"addr": "$D01D", "data": "02"}' write_memory '{"addr": "$D017", "data": "02"}'
   ```
5. Zeichnen Sie etwas Eigenes, und schreiben Sie die 63 Bytes nach `$E000` (mit `"bank": "ram"`). Es fliegt sofort. Welcher Teil des Programms bewegt es, und welcher zeichnet es?

Schließen Sie den Emulator mit `c64 quit`.

## Übung 5 - die Taste, die niemand loslässt

Eine Stimme des SID ist wie eine Klaviertaste. Bit 0 ihres Steuerregisters, das **Gate**, sagt, ob die Taste gedrückt ist. Wenn das Bit **von 0 auf 1** geht, beginnt der Ton: Er steigt an
(*Attack*), fällt (*Decay*) auf einen Pegel (*Sustain*) und bleibt dort; wenn das Bit auf 0 geht, klingt er aus (*Release*).

1. Starten Sie den Emulator des Inspectors. Sie hören einen Glockenton, beim ersten Flug. Was sagen `FREQ1`, `ATDCY1`, `SUREL1` und `VCREG1` in der Gruppe *SID*, in Ihren eigenen Worten?
2. Wird `chime()` beim zweiten Flug überhaupt aufgerufen? Beweisen Sie es: **Who writes?** neben `VCREG1`, dann ein paarmal **Continue**. Welcher Wert wird geschrieben, und welcher stand vorher da?
   Dann **Clear** für den Haltepunkt und **Continue**.
3. Beenden Sie den Satz: „Das Programm drückt die Taste jedes Mal, aber ..."
4. Reparieren Sie es mit einer Zeile in `chime()`. An welcher Stelle? Bauen Sie, und hören Sie hin: ein Glockenton für jeden Flug.

## Übung 6 - spielen Sie selbst

1. Im Inspector: **Who writes?** neben `FREQ1` (es beobachtet beide Bytes). Beim Halt ist das niedrige Byte gerade geschrieben. Einmal **Step**: Jetzt steht in A das hohe Byte, `$1D`. Setzen Sie A mit **Set** auf `$3A`, dann **Clear**, **Continue**.
   Wie klingt dieser Glockenton, und wie der nächste? Was sagt `FREQ1` jeweils?
2. Der Wert für einen Ton ist seine Frequenz × 16777216 / 985248. Prüfen Sie die 7493 des Programms, dann rechnen Sie das A eine Oktave höher aus. Warum ist Ihr Ergebnis nicht genau `$3A45`?
3. 985248 Hz ist der Takt eines europäischen C64 (PAL). Ein amerikanischer läuft mit 1022727 Hz. Welche Frequenz hat unser A dort? Liegt es einen Halbton (etwa 6 %) daneben?
4. Noch zwei Stimmen. Eine Stimme hat sieben Bytes: Frequenz (niedrig, hoch), Pulsbreite (niedrig, hoch), Steuerung, Attack/Decay, Sustain/Release. Übersetzen Sie dies zuerst auf Papier; es ist für die Stimmen 2 und 3, ab `$D407`:

   ```
   E0 24 00 08 41 00 6A   DA 2B 00 00 21 00 6A
   ```

   Dann starten Sie den Emulator wie in Übung 4 aus dem zweiten Terminal. Zuerst nur die erste Zeile; hören Sie hin; dann die zweite:

   ```sh
   c64 write_memory '{"addr": "$D407", "data": "E0 24 00 08 41 00 6A DA 2B 00 00 21 00 6A"}'
   c64 write_memory '{"addr": "$D40B", "data": "40"}' write_memory '{"addr": "$D412", "data": "20"}'
   ```

   Was tut die zweite Zeile? Wie lange dauert es, bis es still ist? Welche Ziffer entscheidet das? Beenden Sie mit `c64 quit`.

## Übung 7 - eine Frage, auf die der SID nicht antwortet

Es wird Nacht: Der Glockenton soll mit jedem Flug etwas leiser werden. Verschieben Sie die Zeile mit `0xD418` aus `chime()` ans Ende von `setup()`, und ergänzen Sie dies in `main()` nach `chime();`:

```c
        POKE(0xD418, PEEK(0xD418) - 1);     /* a little quieter every time */
```

1. Was erwarten Sie nach drei Flügen? Bauen Sie, hören Sie hin, und schauen Sie im Feld auf `SIGVOL`. Was ist passiert?
2. Die Register `$D400` bis `$D418` des SID kann man nur schreiben. Ein Programm, das eines liest, bekommt das Byte, das zuletzt in *irgendeines* von ihnen geschrieben wurde, und das nur kurze Zeit (der erste SID, der 6581, vergisst es in Millisekunden, der spätere 8580 in weniger als einer Sekunde). Welches Byte war das hier? Rechnen Sie nach: Passt es zum Wert im Feld?
3. Der Fehler hängt von der Zeit ab: Was täte dieselbe Zeile eine Sekunde später? (Lesen ergibt dann 0. Was ist 0 - 1 in einem Byte?)
4. Reparieren Sie es: Das Programm muss sich die Lautstärke selbst merken. Schreiben Sie es, mit einem Halt bei 0. Programmierer nennen eine solche Kopie ein **Schattenregister**.
5. In Übung 3 konnten Sie `$D010` lesen. Bevor Sie für einen Chip `PEEK(x) | 1` schreiben: Was schlagen Sie zuerst nach?

## Übung 8 - berühren sie sich?

1. Schauen Sie in *Sprites* auf `SPSPCL`, nachdem das Glühwürmchen am Mond vorbei ist. Welche Sprites? Geht es danach auf `none` zurück? Warum nicht? (Halten Sie die Maus über die Zeile.)
2. Bauen Sie dies ein: Das Glühwürmchen ist weiß (Farbe 1), solange es den Mond berührt, und sonst hellgrün (13). Eine Zeile in `main()` nach `place(x)` genügt. Wie oft pro Schritt dürfen Sie `$D01E` lesen?
3. Schauen Sie genau hin, wann es weiß wird: beim ersten Punkt des *Rahmens* um das Bild oder des *Bildes*? Wie fänden Sie es heraus?
4. Öffnen Sie `../solder-bugs`, bauen Sie es, und starten Sie seinen C64-Inspector. Welche Sprites sind an? Wie bewegen sich also die Bugs, und warum hat der Programmierer auf die beste Fähigkeit des C64 verzichtet? (Das Spiel läuft auf neun Maschinen.)
5. `rp_tone` in `platforms/c64/platform.c` von Solder Bugs wechselt die Note, ohne die Taste loszulassen. Warum funktioniert das dort, und in unserem Glockenton nicht? (Vergleichen Sie den Sustain.)

## Kontrollfragen

1. Welche Register brauchen Sie, um Sprite 5 auf x = 300, y = 80 zu setzen? Welche Werte?
2. „Ich habe den Wert geschrieben, und er stimmt." Welche *anderen* Werte im selben Register könnten Sie verändert haben?
3. Was ist der Unterschied zwischen „das Gate ist 1" und „das Gate geht von 0 auf 1"? Finden Sie ein Beispiel außerhalb des Computers.
4. Wozu braucht ein Programm ein Schattenregister, und was geht schief, wenn zwei Teile eines Programms jeweils ein eigenes haben?
5. Wie kann das Feld Register zeigen, die kein C64-Programm lesen kann? Was täten Sie auf einem echten C64 ohne Emulator?
6. Finden Sie etwas von heute, das man setzen, aber nicht zurücklesen kann. (Denken Sie an Passwörter oder an die Infrarot-Fernbedienung eines Fernsehers.) Wie geht man damit um?

## Wenn Sie nicht weiterkommen

`../retro-workbench/extension/README.md` (nach `Chips` suchen), die README des C64-Kits (`chips`, `set_register`) und der *Commodore 64 Programmer's Reference Guide*: Sprite-Positionen PDF S. 157-164, Ton S. 206-222, die Register des SID S. 484-490.
