// H4, first: find out how your 7-segment displays are built and wired.
// Two 74HC595 in a chain (wiring in the lesson). Lights one segment after the other, a, b, c, d,
// e, f, g, dp, on both digits, and says on the serial monitor which one should be lit.
// If ONE segment lights at a time: COMMON_ANODE below is right. If all but one light: change it.

#define COMMON_ANODE 0          // 0: common cathode (a segment lights with HIGH), 1: common anode (with LOW)

const byte DATA = 11;
const byte CLOCK = 13;
const byte LATCH = 10;
const char NAME[8] = {'a', 'b', 'c', 'd', 'e', 'f', 'g', '.'};

void show(byte left, byte right) {                  // bit 0 = segment a ... bit 6 = g, bit 7 = dp
  if (COMMON_ANODE) {
    left = ~left;
    right = ~right;
  }
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, left);            // the first byte travels on into the second 595
  shiftOut(DATA, CLOCK, MSBFIRST, right);           // the second stays in the first 595
  digitalWrite(LATCH, HIGH);
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CLOCK, OUTPUT);
  pinMode(LATCH, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (byte s = 0; s < 8; s++) {
    Serial.print("segment ");
    Serial.println(NAME[s]);
    show(1 << s, 1 << s);
    delay(1000);
  }
}
