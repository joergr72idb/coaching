// H3: the 8 LEDs on a 74HC595 shift register - 3 wires instead of 8.
// D11 -> DS (pin 14, data), D13 -> SH_CP (pin 11, shift clock), D10 -> ST_CP (pin 12, latch).
// These are the pins of the Uno's SPI (MOSI, SCK, SS): the logic analyser can decode it as SPI.

const byte DATA = 11;
const byte CLOCK = 13;
const byte LATCH = 10;

byte n = 0;

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CLOCK, OUTPUT);
  pinMode(LATCH, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, n);               // 8 bits, the highest first
  digitalWrite(LATCH, HIGH);                        // rising edge: the 8 bits appear on Q0-Q7
  Serial.println(n, BIN);
  n++;
  delay(500);
}
