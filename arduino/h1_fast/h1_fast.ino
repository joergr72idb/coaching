// H1, fast: the same counter, but straight into the port registers instead of 8 x digitalWrite().
// D2-D7 are bits 2-7 of port D, D8 and D9 are bits 0 and 1 of port B (the ATmega328P's datasheet).
// No delay: the LEDs flicker too fast to see - watch D2-D9 with the logic analyser.

byte n = 0;

void setup() {
  DDRD |= 0xFC;                 // D2-D7 outputs (bits 0 and 1 are the serial line: leave them)
  DDRB |= 0x03;                 // D8, D9 outputs
}

void loop() {
  PORTD = (PORTD & 0x03) | (n << 2);        // bits 0-5 of n -> D2-D7, keep D0 and D1
  PORTB = (PORTB & 0xFC) | (n >> 6);        // bits 6-7 of n -> D8, D9, keep the rest
  n++;
}
