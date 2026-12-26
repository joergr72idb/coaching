// H2, first try: count one up for each press of the button on D12.
// The button connects D12 to GND; the internal pull-up keeps the pin HIGH when it is open:
// pressed = LOW (active low, B2). Try it: sometimes one press counts 2 or 3.

const byte LED_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const byte BUTTON = 12;

byte n = 0;
byte last = HIGH;                                   // the button's state the last time we looked

void show(byte value) {
  for (byte i = 0; i < 8; i++)
    digitalWrite(LED_PIN[i], (value >> i) & 1);
}

void setup() {
  for (byte i = 0; i < 8; i++)
    pinMode(LED_PIN[i], OUTPUT);
  pinMode(BUTTON, INPUT_PULLUP);
  Serial.begin(9600);
  show(n);
}

void loop() {
  byte now = digitalRead(BUTTON);
  if (last == HIGH && now == LOW) {                 // falling edge: the button was just pressed
    n++;
    show(n);
    Serial.println(n);
  }
  last = now;
}
