# B7: Spannung, Strom und Logikpegel - wann ist eine 1 eine 1?

B2 sagte "1 = hohe Spannung, 0 = niedrige Spannung". Diese Lektion sagt, wie hoch, wie niedrig, und was
passiert, wenn ein 5-V-Computer von 1984 auf einen 3,3-V-Chip von 2024 trifft. Das ist der Grund, warum
das FujiNet für den CPC an jedem einzelnen Signal einen Pegelwandler hat.

Antworten in `notes/B7.md`, Lösungen in `answers.md`, Abschnitt B7.

## 1. Spannung, Strom, Widerstand

| Größe | Zeichen | Einheit | Bild mit Wasser |
|---|---|---|---|
| Spannung | U (oder V) | Volt, V | der Druck |
| Strom | I | Ampere, A (mA = 1/1000 A) | wie viel fließt |
| Widerstand | R | Ohm, Ω (kΩ = 1000 Ω) | wie eng das Rohr ist |

**Ohmsches Gesetz:** `U = R × I` - oder `I = U / R`, `R = U / I`.

```
5 V an 10 kΩ:   I = 5 V / 10.000 Ω = 0,0005 A = 0,5 mA
```

**Leistung** (wird zu Wärme): `P = U × I`, in Watt. Ein Chip, der warm wird, verbraucht Leistung - ein
Chip, der schnell heiß wird, ist meistens falsch angeschlossen.

**Masse** (GND, 0 V) ist der Bezugspunkt: Jede Spannung in einer Schaltung wird gegen sie gemessen.
Zwei Geräte, die miteinander reden, brauchen dieselbe Masse - verbinden Sie immer zuerst GND.

## 2. Logikpegel: Eine 1 ist ein Bereich, kein Wert

Ein echtes Signal ist nie genau 0 V oder 5 V. Deshalb legt jede Chipfamilie **Bereiche** fest:

```
5 V TTL (die Zeit von CPC, C64, Atari, Apple II):

 5,0 V  ┬
        │  wird als 1 gelesen
 2,0 V  ┤  VIH min: alles darüber ist eine 1
        │  verbotene Zone: undefiniert, kann als 0 oder 1 gelesen werden
 0,8 V  ┤  VIL max: alles darunter ist eine 0
        │  wird als 0 gelesen
 0,0 V  ┴
```

Vier Zahlen beschreiben einen Chip:

| | Bedeutung | 5 V TTL | 3,3 V (RP2350) |
|---|---|---|---|
| VOH min | die niedrigste Spannung, die der Chip für eine 1 sendet | 2,4 V | 2,62 V |
| VOL max | die höchste Spannung, die er für eine 0 sendet | 0,4 V | 0,5 V |
| VIH min | die niedrigste Spannung, die er als 1 annimmt | 2,0 V | 2,0 V |
| VIL max | die höchste Spannung, die er als 0 annimmt | 0,8 V | 0,8 V |

**Regel:** Eine Verbindung funktioniert, wenn VOH min des Senders ≥ VIH min des Empfängers ist und VOL
max des Senders ≤ VIL max des Empfängers. Die Differenz ist der **Störabstand** - Platz für Störungen.

Manche 5-V-Chips sind CMOS, nicht TTL: Sie brauchen **0,7 × 5 V = 3,5 V** für eine 1. Ein 3,3-V-Ausgang
kommt da nicht hin.

## 3. Zu viel Spannung: warum 5 V einen 3,3-V-Chip zerstören können

Jeder Eingang hat eine Höchstspannung. Bei den meisten 3,3-V-Chips sind das etwa **VCC + 0,3 V** - rund
3,6 V. Im Eingang sitzen Schutzdioden nach VCC: Legen Sie 5 V an den Pin, fließt Strom durch die Diode
in die 3,3-V-Versorgung. Ein wenig davon über lange Zeit oder viel davon kurz, und der Chip ist
beschädigt.

Der RP2350 wird als "5 V tolerant" geführt - aber nur an manchen Pins und **nur, solange er versorgt
ist**. Wird der CPC vor der Platine eingeschaltet, erreichen 5 V einen unversorgten Chip. Das
FujiNet-CPC-Projekt hat deshalb entschieden: **Jedes CPC-Signal geht durch einen Pegelwandler**.

## 4. Pegelwandler

Das Projekt benutzt den **74LVC245A**: 8 Puffer in einem Chip, mit 3,3 V versorgt, dessen **Eingänge
5,5 V vertragen**, selbst wenn der Chip unversorgt ist.

```
CPC (5 V) ──> 74LVC245A an 3,3 V ──> RP2350 (3,3 V)       5 V rein, 3,3 V raus: sicher
RP2350    ──> 74LVC245A an 3,3 V ──> CPC                   3,3 V raus: 3,3 ≥ 2,0 (TTL VIH): als 1 gelesen
```

Die andere Richtung funktioniert, weil die Chips des CPC Eingänge mit TTL-Pegel haben: VIH 2,0 V, und
ein 3,3-V-Ausgang liegt bequem darüber.

## 5. Pull-up- und Pull-down-Widerstände

Ein Eingang, der mit nichts verbunden ist ("offen", engl. floating), liest Zufallswerte - er fängt
Störungen auf wie eine Antenne. Ein **Pull-up**-Widerstand (nach VCC) lässt ihn 1 lesen, wenn niemand
ihn treibt; ein **Pull-down** (nach GND) lässt ihn 0 lesen. Wer die Leitung aktiv treibt, gewinnt,
weil der Widerstand schwach ist (typisch 1-100 kΩ).

Auf der FujiNet-CPC-Platine: Ein Pull-up hält `/DRIVE` auf high (= "den Datenbus nicht treiben"), und
ein Pull-down hält `ROMSEL` auf low, solange der RP2350 startet oder aus ist. So ist die Platine
harmlos, bevor ihre Firmware läuft.

## 6. Open Collector / Open Drain

Manche Ausgänge können nur nach **unten** ziehen (oder loslassen). Mehrere davon können sich eine
Leitung mit einem Pull-up teilen: Wer sie nach unten zieht, gewinnt, niemand kämpft gegeneinander. Die
Leitungen `ROMDIS` und `WAIT` des CPC arbeiten so - so können mehrere Erweiterungen sie gemeinsam
nutzen.

## Übungen

**1. Ohmsches Gesetz**

a) 3,3 V an einem 10-kΩ-Pull-up, der durch einen geschlossenen Schalter nach GND kurzgeschlossen ist:
   Welcher Strom fließt?
b) Eine LED braucht 10 mA, an ihr fallen 2 V ab. In Reihe mit einem Widerstand an 5 V: welcher
   Widerstand? (Der Rest der Spannung, 3 V, liegt am Widerstand.)
c) Dieselbe LED an 3,3 V?
d) Eine Platine zieht 150 mA aus 5-V-USB. Wie viel Leistung ist das?

**2. Pegel**

a) Welche dieser Spannungen liest ein 5-V-TTL-Eingang als 0, als 1 oder undefiniert: 0,3 V, 1,4 V,
   2,6 V, 4,9 V?
b) Ein Z80-Ausgang (VOH min 2,4 V) treibt einen 3,3-V-Eingang mit VIH min 2,0 V. Funktioniert das? Wie
   groß ist der Störabstand?
c) Derselbe Z80-Ausgang treibt einen 5-V-CMOS-Eingang (VIH = 0,7 × VCC). Funktioniert das?
d) Ein RP2350-Ausgang (VOH min 2,62 V) treibt einen TTL-Eingang des CPC. Funktioniert das?

**3. Warum der Wandler?**

a) Nennen Sie zwei Situationen, in denen die "5 V toleranten" Pins des RP2350 trotzdem vom CPC
   beschädigt werden könnten.
b) Warum hilft der 74LVC245A auch dann, wenn der CPC zuerst eingeschaltet wird? (Abschnitt 4.)

**4. Pull-Widerstände**

a) Ein 10-kΩ-Pull-up nach 3,3 V. Der RP2350 zieht die Leitung auf low. Welcher Strom fließt durch den
   Widerstand? Ist das ein Problem?
b) Was liest ein Eingang ohne Pull-up und ohne Treiber? Warum ist das für `/DRIVE` gefährlich?

**5. Eine Entwurfsentscheidung**

Die FujiNet-Platine für den CPC versorgt ihre Pegelwandler mit 3,3 V statt mit 5 V, auf der Seite zum
5-V-Z80 des CPC. Finden Sie den Grund mit der Tabelle aus Abschnitt 2.
