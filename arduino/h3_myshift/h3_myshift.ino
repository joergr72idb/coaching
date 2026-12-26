// H3, by hand: what shiftOut() does, written out. Same wiring as h3_shift.

const byte DATA = 11;
const byte CLOCK = 13;
const byte LATCH = 10;

byte n = 0;

void send(byte value) {
  digitalWrite(LATCH, LOW);
  for (int i = 7; i >= 0; i--) {                    // bit 7 first: it ends up on Q7
    digitalWrite(DATA, (value >> i) & 1);           // put the bit on the data line ...
    digitalWrite(CLOCK, HIGH);                      // ... the rising clock edge takes it in
    digitalWrite(CLOCK, LOW);
  }
  digitalWrite(LATCH, HIGH);                        // copy the 8 shifted bits to the outputs
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CLOCK, OUTPUT);
  pinMode(LATCH, OUTPUT);
}

void loop() {
  send(n);
  n++;
  delay(500);
}
