# Einheit 30: Der zweite Maler - wer schreibt in die Chips des Amiga?

Ihr Programm macht den Bildschirm rot. Der Bildschirm ist schwarz. Nur ab und zu flackert etwas Rotes. In der Zeile steckt kein Fehler, der Compiler beschwert sich nicht, und der Wert kommt
wirklich im Chip an. Auf den meisten Computern wäre das ein Rätsel. Auf dem Amiga ist es normal: Der Prozessor ist nicht der Einzige, der dort
schreibt. Das **Chips**-Feld der Retro Workbench (seit 0.1.14 auch auf dem Amiga) zeigt, was in den Chips steht und *wer es zuletzt geschrieben hat*. In dieser
Einheit finden Sie damit zwei Fehler, und dann programmieren Sie den zweiten Maler selbst. Antworten kommen in `notes/30.md`.

**Wann:** nach B4 (Hexadezimal), S9 (der Amiga) und Einheit 25 (der Inspector). Sie brauchen das Amiga-Kit (ab v1.11, FS-UAE nach der
Aktualisierung neu gebaut), `../retro-workbench` und VS Code mit der Workbench ab 0.1.14 (`tools/prepare.sh --workbench` holt beides).
Bleiben Sie im Kursordner und in **einem** Terminal: Spätere Übungen benutzen `U`, `KIT` und `am`. Nehmen Sie Kopfhörer, oder stellen Sie den Ton leiser.

## Übung 1 - der Patient

```sh
U=$PWD/sandbox/u30
KIT=$(cd ../development-kit-amiga-and-fujinet && pwd)
make -s -C $KIT new DIR=$U NAME=lamp
cat > $U/core/main.c <<'END'
/* The lamp: the whole screen is meant to turn red, with an A (440 Hz) from the loudspeaker. */
#include "retro_platform.h"
#include <exec/memory.h>
#include <proto/exec.h>

#define CHIP(a) (*(volatile unsigned short *)(a))
#define CHIP_LONG(a) (*(volatile unsigned long *)(a))

static const signed char wave[8] = { 0, 90, 127, 90, 0, -90, -127, -90 };
unsigned int turns;

/* noinline: stays a function of its own, so that the inspector can name it */
__attribute__((noinline)) void lamp(unsigned int colour)
{
    CHIP(0xDFF180) = colour;                    /* COLOR00, the background */
    ++turns;
}

__attribute__((noinline)) void tone(signed char *sample)
{
    CHIP_LONG(0xDFF0A0) = (unsigned long)sample;    /* AUD0LC, where the wave is */
    CHIP(0xDFF0A4) = sizeof wave;               /* AUD0LEN, how long it is */
    CHIP(0xDFF0A6) = 1007;                      /* AUD0PER: 3546895 / 8 / 440 */
    CHIP(0xDFF0A8) = 40;                        /* AUD0VOL */
    CHIP(0xDFF096) = 0x8201;                    /* DMACON: sound 0 on */
}

int main(void)
{
    signed char *sample;
    unsigned int start, i;

    rp_init();
    rp_text(2, 2, "THE LAMP IS RED", 15);
    sample = AllocMem(64, MEMF_CHIP | MEMF_CLEAR);
    for (i = 0; i < sizeof wave; ++i)
        sample[i] = wave[i];
    tone(sample);
    for (;;) {
        lamp(0xF00);
        start = rp_clock();
        while (rp_clock() - start < RP_HZ / 10)
            ;
    }
}
END
cat > $U/retroworkbench.json <<END
{ "retroworkbench": "0.1", "name": "The lamp", "machines": { "amiga": {
  "dir": "platforms/amiga", "build": "make DEV=$KIT", "program": "platforms/amiga/build/lamp" } } }
END
mkdir -p $U/.vscode
echo '{ "retroWorkbench.kitFolders": ["../../.."] }' > $U/.vscode/settings.json
make -s -C $U/platforms/amiga DEV=$KIT && ls -l $U/platforms/amiga/build/lamp
```

Lesen Sie `main.c`, bevor Sie etwas starten. Wie oft in der Sekunde schreibt das Programm das Rot? Was werden Sie sehen und hören? Schreiben Sie es auf.
Warum muss die Welle in Speicher aus `MEMF_CHIP`? (Die Antwort steht in S9.)

## Übung 2 - hinsehen, dann fragen

Öffnen Sie `sandbox/u30` in VS Code mit der Workbench, vertrauen Sie dem Ordner, öffnen Sie den **Inspector** des Amiga und drücken Sie **Start emulator**. Es
dauert etwa 15 Sekunden, bis der Text da ist.

1. Was sehen Sie? Beobachten Sie das Rot eine Weile: Wo beginnt ein Blitz, wo endet er, und ist er immer gleich hoch?
2. Drücken Sie unter **Chips** auf **Refresh**. Suchen Sie `COLOR00` in der Gruppe *Denise*. Welcher Wert steht darin, und wer hat ihn zuletzt geschrieben, in welcher Zeile des Bildes? Halten Sie
   die Maus über die Zeile: Wie oft wurde geschrieben? Nach etwa fünf Sekunden noch einmal **Refresh**. Wie viele Schreibzugriffe sind das in der Sekunde, und wie viele davon können Ihre sein?
3. Ein Chipregister wie `COLOR00` kann man auf dem Amiga nur beschreiben. Was könnte ein Programm tun, das seine eigene Hintergrundfarbe wissen will? Und warum
   kann das Feld sie trotzdem wissen?

## Übung 3 - auf frischer Tat

1. **Who writes?** neben `COLOR00`. Die Maschine hält an. Lesen Sie die Zeile über den Registern: Wer war es, an welcher Adresse, mit welchem Wert?
2. Drücken Sie etwa zwölfmal **Continue** und führen Sie eine Strichliste: Copper oder `lamp`? Wie ist das Verhältnis, und passt es zu Ihren Zahlen aus Übung 2?
3. Notieren Sie aus dem Feld für beide die Bildzeile. Ein PAL-Bild hat 312 Zeilen, von oben gezählt. Erklären Sie jetzt die Blitze: Von welcher Zeile bis zu
   welcher Zeile ist der Hintergrund rot, warum beginnt jeder in einer anderen Höhe, und warum gibt es auch ganz oben einen roten Streifen? Dann **Clear** beim Haltepunkt und **Continue**.
4. Beenden Sie den Satz: „Mein Programm schreibt das Rot richtig, aber ..."

## Übung 4 - das Programm des zweiten Malers

Der **Copper** ist ein kleiner eigener Prozessor in Agnus. Er kennt drei Befehle; zwei davon reichen hier, und jeder ist zwei Wörter lang
(*Amiga Hardware Reference Manual*, PDF-S. 27-30):

| Befehl | Erstes Wort | Zweites Wort |
|---|---|---|
| MOVE: einen Wert in ein Chipregister schreiben | das Register, als Abstand von `$DFF000` | der Wert |
| WAIT: auf den Elektronenstrahl warten | Bildzeile (oberes Byte), Spalte (unteres Byte, immer ungerade) | die Maske, meist `$FFFE` |

Öffnen Sie im Feld die Gruppe **Copper list** (ein Klick auf ihren Namen).

1. Suchen Sie den Befehl, der den Hintergrund schwarz macht. An welcher Adresse steht er, und aus welchen vier Bytes besteht er? Welches Byte müssten Sie
   für Rot ändern? Notieren Sie die Adresse: Sie brauchen sie noch.
2. Welches WAIT steht davor? Rechnen Sie sein erstes Byte ins Dezimale um und vergleichen Sie es mit der Zeile aus Übung 3.
3. Worauf wartet der letzte Befehl, `$FFFF $FFFE`? Warum ist das eine gute Art, „Ende" zu sagen?
4. Ihr Programm hat diese Liste nicht geschrieben. Wer dann? (Das Feld zeigt, wer `COP2LC` gesetzt hat; ab `$F80000` liegt das ROM.)

## Übung 5 - Sie programmieren den Copper

Schließen Sie den Emulator. Starten Sie ihn neu aus einem **zweiten Terminal** im Kursordner, damit das erste mit ihm reden kann:

```sh
make -s -C ../development-kit-amiga-and-fujinet mcp PROGRAM=$PWD/sandbox/u30/platforms/amiga/build/lamp
```

Im ersten Terminal, sobald der Text auf dem Bildschirm steht (ist Ihre Adresse aus Übung 4 nicht `$FAAC`, nehmen Sie hier Ihre plus 2):

```sh
am() { python3 tools/mcp_talk.py $KIT/tools/amiga_mcp.py "$@" | sed -n '/^   /p'; }
am read_memory '{"addr": "$FAA8", "length": 16}'
am write_memory '{"addr": "$FAAE", "data": "0F00"}'
```

1. Zwei Bytes, ein einziges Mal. Was macht der Bildschirm jetzt, und wie lange bleibt das so? Warum schafft hier ein Schreibzugriff, was zehn in der Sekunde nicht konnten?
2. Zurück zu Schwarz: Schreiben Sie `0000` dorthin. Jetzt etwas Größeres. Die elf Befehle ab `$FACC` sind Farben, die hier niemand braucht (`COLOR08` bis `COLOR18`; die
   letzten beiden gehören zum Mauszeiger).
   An ihre Stelle kommt das hier. Übersetzen Sie es zuerst auf Papier, einen Befehl pro Zeile, und zeichnen Sie, was es zeigen wird:

   ```
   2805FFFE 0100B201 01800000 6B05FFFE 01800D00 AE05FFFE 01800FC0 F005FFFE 01008201 01800000 FFFFFFFE
   ```

   (`$100` ist `BPLCON0`: Der Text des Programms wird in Zeile 40 ein- und in Zeile 240 ausgeschaltet, wie in der alten Liste. Beginnt Ihre Liste woanders, verschieben Sie die
   Adresse um genauso viel.)
3. Dann:

   ```sh
   am write_memory '{"addr": "$FACC", "data": "2805FFFE 0100B201 01800000 6B05FFFE 01800D00 AE05FFFE 01800FC0 F005FFFE 01008201 01800000 FFFFFFFE"}'
   ```

   Hat Ihre Zeichnung gestimmt? Wie viel Arbeit macht dieses Bild dem 68000 in der Sekunde?
4. Ändern Sie die Liste so, dass sie *Ihre* Flagge zeigt oder einen Sonnenuntergang mit mehr Stufen. Was ist der kleinste Abstand zwischen zwei WAITs, den Sie sich trauen?
   Warum müssen die Zeilen ansteigen?

Schließen Sie den Emulator mit `am quit`.

## Übung 6 - richtig reparieren

Die Copperliste im Speicher zu ändern hat Spaß gemacht, aber das Betriebssystem hat sie gebaut und kann sie jederzeit neu bauen. Der richtige Weg ist, es
dem Eigentümer der Liste zu sagen. Auf dem Amiga ist das die Grafikbibliothek:

```c
#include <proto/graphics.h>
#include <proto/intuition.h>
#include <intuition/intuitionbase.h>

SetRGB4(&IntuitionBase->FirstScreen->ViewPort, 0, 15, 0, 0);    /* colour 0: red, green, blue, 0 to 15 each */
```

1. Setzen Sie das in `lamp()` anstelle des Schreibzugriffs auf `$DFF180` ein, mit dem `colour` der Funktion, zerlegt in seine drei Ziffern. Bauen Sie in VS Code und starten Sie den Emulator des Inspectors.
2. Die Lampe ist rot. Wer schreibt laut Feld *jetzt* `COLOR00`? Überrascht? Was hat sich in der Copperliste geändert?
3. Wie oft müssten Sie `lamp()` jetzt noch aufrufen?
4. Sie kennen dieses Muster von anderen Maschinen. Auf dem Atari XL schreibt ein Programm die Farbe nach `$02C6`, nicht in den Chip bei `$D018`. Wer kopiert
   sie, und wann? Wie heißt die gemeinsame Regel?

## Übung 7 - der zweite Fehler

Das A soll 440 Hz haben (eine Stimmgabel, eine Stimm-App oder ein „Kammerton A" aus dem Netz). Vergleichen Sie: Mit Ihrem stimmt etwas nicht, und die Farbe ist nicht schuld.

1. Sehen Sie sich `AUD0LEN` und `AUD0PER` in der Gruppe *Paula* an. Was sagt das Feld über die Frequenz, was über die Länge?
2. Die Welle hat 8 Bytes. Was spielt Paula danach? (Sehen Sie sich die Zeile mit `AllocMem` an.) Warum klingt es nur eine Oktave tiefer und nicht völlig falsch?
3. In welcher Einheit zählt Paula die Länge? Sehen Sie sich die Bedeutung des Registers noch einmal an oder das *Hardware Reference Manual*, PDF-S. 157. Reparieren Sie die Zeile in `tone()`, bauen Sie, und prüfen Sie es mit
   dem Feld *und* mit den Ohren.
4. Berechnen Sie `AUD0PER` für das nächsthöhere A (880 Hz) mit diesen 8 Bytes. Bei kleinen Werten warnt das Feld: „too fast for the DMA" (die Grenze liegt bei etwa 124). Was würden Sie ändern, um trotzdem ein A mit
   7040 Hz zu spielen?

## Übung 8 - ein echtes Programm

Öffnen Sie `../solder-bugs` in VS Code (`tools/prepare.sh` hat es für Einheit 29 geholt), bauen Sie es und starten Sie seinen Amiga-Inspector.

1. Welche Funktion schreibt die Tonregister? Spielen Sie ein wenig und erwischen Sie sie mit **Who writes?** neben `AUD0PER`. Mit welcher Frequenz?
2. Sehen Sie sich die Farben an. Welche schreibt das Programm, welche der Copper? Ist der Programmierer in die Falle aus Übung 1 getappt?
3. Die Tonregister schreibt das Programm direkt, und das funktioniert. Warum überschreibt *sie* niemand? Was würde passieren, wenn auf diesem Multitasking-Rechner ein zweites
   Programm dasselbe täte, und wie würde ein gut erzogenes Programm das vermeiden?

## Kontrollfragen

1. Ein Wert kommt im Chip an und wirkt trotzdem nicht. Was fragen Sie zuerst, was als Zweites?
2. Wofür sind die Copper-Befehle MOVE und WAIT da? Was kann der Copper besser als der Prozessor?
3. Was ist der Unterschied zwischen „der letzte Wert im Register" und „der Wert während des ganzen Bildes"?
4. Warum war `SetRGB4` die richtige Reparatur und die geänderte Liste im Speicher nur ein Experiment?
5. Eine Länge kann man in Bytes, Wörtern oder Samples zählen. Woran merken Sie eine Verwechslung, und wie vermeiden Sie sie?
6. Finden Sie ein Beispiel außerhalb von Retro-Computern, bei dem ein von Hand gesetzter Wert einen Moment später von jemand anderem überschrieben wird. (Denken Sie an
   Konfigurationsdateien auf einem Server.) Wo muss man ihn dort ändern?

## Wenn Sie nicht weiterkommen

`../retro-workbench/extension/README.md` (nach `Chips` suchen), das README des Amiga-Kits (`chips`, `write_memory`) und S9 für die Maschine selbst. Sagt das Feld, dass FS-UAE neu
gebaut werden muss: `tools/setup-linux.sh fs-uae` im Ordner des Kits (macOS: `tools/setup-macos.sh fs-uae`), etwa 5 Minuten.
