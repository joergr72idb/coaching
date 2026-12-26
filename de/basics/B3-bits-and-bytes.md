# B3: Bits und Bytes in der Praxis - Masken, Schieben, Bytereihenfolge, Text

B1 hat gezeigt, wie man Zahlen schreibt, B2, wie Logik funktioniert. Diese Lektion bringt beides
zusammen: wie ein Programm einzelne Bits aus einem Byte herausholt, wie Zahlen gespeichert werden,
die größer als ein Byte sind, und wie aus Text Bytes werden. Jedes Beispiel stammt aus einem Projekt
dieses Kurses.

Antworten in `notes/B3.md`, Lösungen in `answers.md`, Abschnitt B3.

## 1. Bitnummern

Die Bits eines Bytes werden von rechts nummeriert, beginnend bei 0:

```
Bit:     7   6   5   4   3   2   1   0
Wert:  128  64  32  16   8   4   2   1
         ^                           ^
  höchstes Bit (MSB)         niedrigstes Bit (LSB)
```

"Bit 7 ist gesetzt" heißt, das Byte ist 128 oder größer. Ein halbes Byte - 4 Bits - ist ein
**Nibble**: Das obere Nibble sind die Bits 7-4, das untere die Bits 3-0 (je eine Hex-Ziffer, B1).

## 2. Masken: mit einzelnen Bits arbeiten

Eine **Maske** ist ein Byte, das Bits auswählt. Die Operationen aus B2, Bit für Bit:

| Ziel | Operation | Beispiel |
|---|---|---|
| ein Bit **lesen** (ist Bit 7 gesetzt?) | `x & 0x80` - nicht 0 = gesetzt | bei den inversen Zeichen des Atari ist Bit 7 gesetzt |
| Bits **löschen** | `x & mask` mit 0, wo gelöscht wird | `c & 0x7F` löscht Bit 7 (Atari-Text: inverse Buchstaben zu normalen) |
| Bits **setzen** | `x \| mask` | `c \| 0x80` macht ein Zeichen invers |
| Bits **kippen** | `x ^ mask` | `x ^ 0xFF` kippt alle acht |

Faustregel: AND mit 0 erzwingt 0, OR mit 1 erzwingt 1, XOR mit 1 kippt. AND mit 1, OR mit 0 und XOR
mit 0 lassen das Bit, wie es ist.

## 3. Schieben: Bits verschieben

`x << n` schiebt die Bits um n Stellen nach links (von rechts kommen Nullen nach), `x >> n` schiebt
sie nach rechts.

```
0000 0011 << 2  =  0000 1100          << 1 verdoppelt eine Zahl, << 2 multipliziert mit 4
1001 1011 >> 4  =  0000 1001          >> 4 liefert das obere Nibble
```

Ein echtes Beispiel: Eine DOS-2-Diskette speichert eine 10-Bit-Sektornummer in zwei Bytes - die oberen
2 Bits in den untersten Bits von Byte 125, die unteren 8 Bits in Byte 126:

```python
next_sector = ((b[125] & 3) << 8) | b[126]
#               keep 2 bits, move them up 8, put the low byte beside them
```

(Der Kommentar: 2 Bits behalten, um 8 nach oben schieben, das untere Byte daneben setzen.)

## 4. Zahlen größer als ein Byte: Bytereihenfolge

Eine 16-Bit-Zahl braucht zwei Bytes. In welcher Reihenfolge werden sie gespeichert? Beides gibt es:

```
die Zahl $1966 (6502 dezimal):

Little-Endian (unteres Byte zuerst):  66 19      6502- und Z80-CPUs, der ATR-Kopf, die Ports des M4
Big-Endian (oberes Byte zuerst):      19 66      die meisten Netzwerkprotokolle (MQTT-Längen, TCP/IP-Köpfe)
```

Keins von beiden ist "richtig" - aber sie zu verwechseln ist ein klassischer Fehler. Fragen Sie
immer: "Welche Reihenfolge benutzt dieses Format?"

## 5. Text sind auch Zahlen

Ein Buchstabe wird als Zahl aus einer Tabelle gespeichert. Die übliche ist **ASCII** (1963):

| Zeichen | Hex | Dezimal | Hinweis |
|---|---|---|---|
| `0` - `9` | `30` - `39` | 48 - 57 | Ziffernwert = Code - `0x30` |
| `A` - `Z` | `41` - `5A` | 65 - 90 | |
| `a` - `z` | `61` - `7A` | 97 - 122 | Kleinbuchstabe = Großbuchstabe + `0x20` (Bit 5) |
| Leerzeichen | `20` | 32 | |
| CR (Wagenrücklauf) | `0D` | 13 | |
| LF (Zeilenvorschub) | `0A` | 10 | |

Die 8-Bit-Computer haben die Tabelle jeweils ein wenig verändert: **ATASCII** beim Atari beendet eine
Zeile mit `$9B`, **PETSCII** beim C64 vertauscht Groß- und Kleinbuchstaben. Deshalb wandelt die Blues
BBS den Text für jeden Anrufer um (Einheit 6) und das C64-Kit die Antworten von FujiNet (Einheit 13).

## Übungen

**1. Bits lesen**

a) Ist Bit 7 in `$9B` gesetzt? In `$41`? b) Ist Bit 0 gesetzt (ist die Zahl ungerade)? Prüfen Sie
`$9B`, `$40`.
c) Welche Bits sind in `$C2` gesetzt? (Die MQTT-Connect-Flags in Einheit 11: Bit 7 = Benutzername,
Bit 6 = Passwort, Bit 1 = Clean Session.)

**2. Masken**

a) `$9B & $7F` = ?   b) `$41 | $80` = ?   c) `$41 ^ $20` = ?  - welcher Buchstabe ist das?
d) Schreiben Sie eine Maske, die nur das untere Nibble behält. Und eine, die nur Bit 3 behält.

**3. Schieben**

a) `$05 << 4` = ?   b) `$F0 >> 4` = ?   c) Im DOS-2-Beispiel ist Byte 125 `$09` und Byte 126 `$2C`.
Welcher Sektor kommt als Nächstes?

**4. Bytereihenfolge**

a) Schreiben Sie 1987 (`$07C3`) als Little-Endian und als Big-Endian.
b) Der ATR-Kopf eines Atari-Disk-Images beginnt mit `96 02 80 16`. Die ersten zwei Bytes sind ein 16-Bit-Wert,
   Little-Endian. Welcher?
c) Eine MQTT-Topic-Länge wird als `00 07` gesendet (Einheit 11). Big- oder Little-Endian? Wie lang
   ist das Topic?

**5. Text**

a) Schreiben Sie `CPC` als drei Hex-Bytes. b) Was ist `48 65 6C 6C 6F` als Text?
c) Wie machen Sie in einem Programm aus dem Zeichen `7` die Zahl 7? Und aus einem Kleinbuchstaben
   einen Großbuchstaben, mit einer einzigen Bitoperation?
d) Ein PC sendet das Zeilenende `0D 0A`. Ein Atari würde `9B` erwarten. Was zeigt der Atari, wenn er
   stattdessen `0D 0A` bekommt?

**6. Eine echte Datei ansehen**

```sh
xxd -l 64 ../retro-game-battle/disk-images/atari/rgb.atr
```

`xxd` zeigt links den Offset (wo in der Datei), in der Mitte die Bytes in Hex und rechts dieselben
Bytes als ASCII - nicht druckbare als `.`.

a) Finden Sie die vier Kopfbytes aus 4b.
b) Der Kopf ist 16 Bytes lang. Bei welchem Offset beginnt der erste Sektor der Diskette? Welche Zeile
   ist das?
c) Dieser Sektor ist Maschinencode (der Bootlader), kein Text. Woran erkennen Sie das in der rechten
   Spalte? Probieren Sie dann `xxd -s 46096 -l 48` mit derselben Datei: Was ändert sich rechts, und
   warum?
