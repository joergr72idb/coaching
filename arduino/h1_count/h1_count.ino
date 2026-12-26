// H1: count in binary on 8 LEDs. Bit 0 is the LED on D2, bit 7 the one on D9.
// The serial monitor (9600 baud) shows the same number in decimal, hex and binary.

const byte LED_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // LED_PIN[i] shows bit i

byte n = 0;                                         // 8 bits: 0 ... 255, then 0 again

void setup() {
  for (byte i = 0; i < 8; i++)
    pinMode(LED_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (byte i = 0; i < 8; i++)
    digitalWrite(LED_PIN[i], (n >> i) & 1);         // bit i of n: shift it down, mask the rest
  Serial.print(n);                                  // decimal
  Serial.print('\t');
  Serial.print(n, HEX);
  Serial.print('\t');
  Serial.println(n, BIN);
  n++;                                              // after 255 comes 0: the byte overflows
  delay(500);
}
