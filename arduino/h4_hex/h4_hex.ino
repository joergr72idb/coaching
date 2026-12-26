// H4: count 00 ... FF in hex on two 7-segment displays, through two 74HC595 in a chain.
// The serial monitor shows the same number in decimal, hex and binary.

#define COMMON_ANODE 0          // as found with h4_segtest

const byte DATA = 11;
const byte CLOCK = 13;
const byte LATCH = 10;

// the segments of 0-9 and A-F: bit 0 = a, 1 = b, 2 = c, 3 = d, 4 = e, 5 = f, 6 = g (1 = lit)
//
//      aaa
//     f   b
//      ggg
//     e   c
//      ddd
const byte DIGIT[16] = {
  0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07,   // 0 1 2 3 4 5 6 7
  0x7F, 0x6F, 0x77, 0x7C, 0x39, 0x5E, 0x79, 0x71    // 8 9 A b C d E F
};

byte n = 0;

void show(byte left, byte right) {
  if (COMMON_ANODE) {
    left = ~left;
    right = ~right;
  }
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, left);
  shiftOut(DATA, CLOCK, MSBFIRST, right);
  digitalWrite(LATCH, HIGH);
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CLOCK, OUTPUT);
  pinMode(LATCH, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  show(DIGIT[n >> 4], DIGIT[n & 0x0F]);             // high nibble left, low nibble right
  Serial.print(n);
  Serial.print('\t');
  Serial.print(n, HEX);
  Serial.print('\t');
  Serial.println(n, BIN);
  n++;
  delay(500);
}
