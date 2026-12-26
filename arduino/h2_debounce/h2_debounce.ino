// H2, debounced: a press only counts when the button has stayed LOW for 20 ms.
// The contacts bounce for a few milliseconds when they close (see it on the logic analyser).

const byte LED_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const byte BUTTON = 12;
const unsigned long STEADY_MS = 20;                 // how long the pin must not change

byte n = 0;
byte last = HIGH;                                   // what the pin said last time
byte stable = HIGH;                                 // the state we believe
unsigned long changed = 0;                          // when the pin last changed (millis)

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
  if (now != last) {                                // it moved: start waiting again
    changed = millis();
    last = now;
  }
  if (millis() - changed >= STEADY_MS && now != stable) {
    stable = now;                                   // it has been steady long enough
    if (stable == LOW) {                            // a real press
      n++;
      show(n);
      Serial.println(n);
    }
  }
}
