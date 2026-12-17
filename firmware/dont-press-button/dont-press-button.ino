// don't press button. gift 3 of 24.
//
//   idle      a new warning every 4.5s, soft tick, the flag peeks
//   press 1   I SAID DON'T PRESS. buzzer, flag slams up
//   press 2   why did you do that. descending whine, flag wags
//   press 3   self destruct countdown, plays dead, then comes back  (the held-back one)
//   after 3   the count starts over
//
// serial 115200:  p press   r reset the count   < > move the flag's rest angle   , . move its up angle
#include "board.h"
#include <Preferences.h>

// ---- tune these ----
int restUs = 1000;               // servo pulse with the flag hidden (saved, change over serial)
int upUs   = 1900;               // servo pulse with the flag straight up (saved)
const uint32_t BEAT_MS  = 4500;  // idle: something new this often
const int PRESSES_TO_ULTIMATE = 3;

OLED oled;
LGFX_Sprite scr(&oled);
Preferences prefs;

const int CH_SERVO = 0, CH_BUZZ = 2;   // different LEDC timers, so tones don't move the servo

void flagUs(int us) { ledcWrite(PIN_SERVO, (uint32_t)us * 16383 / 20000); }
void flagAt(float f) { flagUs(restUs + (int)((upUs - restUs) * f)); }   // 0 hidden, 1 up
void tone_(int hz) { ledcWriteTone(PIN_BUZZER, hz); }
void quiet() { ledcWrite(PIN_BUZZER, 0); }

// up to 4 lines split on \n, centred. size 2 fits 10 characters a line.
void show(const char *txt, int size = 2, bool invert = false, int dx = 0) {
  scr.fillScreen(invert ? TFT_WHITE : TFT_BLACK);
  scr.setTextColor(invert ? TFT_BLACK : TFT_WHITE);
  scr.setTextSize(size);
  int lines = 1;
  for (const char *p = txt; *p; p++) if (*p == '\n') lines++;
  int lh = 8 * size, y = (64 - lines * lh) / 2 + size / 2;
  char buf[24];
  const char *p = txt;
  for (int i = 0; i < lines; i++, y += lh) {
    int n = 0;
    while (*p && *p != '\n' && n < 23) buf[n++] = *p++;
    buf[n] = 0;
    if (*p == '\n') p++;
    scr.drawString(buf, (128 - n * 6 * size + size) / 2 + dx, y);
  }
  scr.pushSprite(0, 0);
}

// ---- button: latched the moment it goes down, debounced ----
bool serialPress = false;
bool pressed() {
  static bool stable = false, last = false;
  static uint32_t t = 0;
  bool raw = digitalRead(PIN_BUTTON) == LOW || digitalRead(PIN_BOOT) == LOW;
  if (raw != last) { last = raw; t = millis(); }
  if (raw != stable && millis() - t > 25) {
    stable = raw;
    if (stable) return true;
  }
  if (serialPress) { serialPress = false; return true; }
  return false;
}
bool held() { return digitalRead(PIN_BUTTON) == LOW || digitalRead(PIN_BOOT) == LOW; }

// ---- reactions ----
void reactOne() {
  Serial.println("event: react 1");
  flagAt(1);
  for (int i = 0; i < 12; i++) {
    tone_(i & 1 ? 2400 : 1500);
    show("I SAID\nDON'T\nPRESS", 2, i & 2, (i & 1) ? 3 : -3);
    delay(90);
  }
  quiet();
  show("I SAID\nDON'T\nPRESS");
  delay(2200);
  flagAt(0);
  delay(500);
}

void reactTwo() {
  Serial.println("event: react 2");
  show("why");
  flagAt(1); tone_(620); delay(500);
  show("why did\nyou do\nthat");
  int f = 620;
  for (int i = 0; i < 6; i++) {
    flagAt(i & 1 ? 1.0 : 0.6);
    for (int k = 0; k < 8; k++) { f -= 8; tone_(f); delay(42); }
  }
  quiet();
  flagAt(1); delay(700);
  show("ok fine.\npress it\nagain.");
  delay(2400);
  flagAt(0);
  delay(500);
}

void ultimate() {
  Serial.println("event: ULTIMATE");
  show("self\ndestruct", 2, true);
  tone_(440); delay(900); quiet(); delay(400);
  for (int n = 5; n >= 1; n--) {
    char d[2] = { (char)('0' + n), 0 };
    show(d, 7);
    flagAt((6 - n) * 0.12);                 // creeps up as it counts
    int beeps = 6 - n;                      // and ticks faster
    for (int b = 0; b < beeps; b++) {
      tone_(900 + (5 - n) * 260); delay(70); quiet();
      delay(1000 / beeps - 70);
    }
  }
  show("goodbye.");
  tone_(3100);
  for (int i = 0; i < 14; i++) { flagAt(i & 1 ? 0.75 : 0.6); delay(100); }
  quiet();
  scr.fillScreen(TFT_BLACK); scr.pushSprite(0, 0);  // plays dead
  flagAt(0);
  Serial.println("event: playing dead");
  delay(3200);
  show("..."); delay(1500);
  flagAt(1);
  const int ta[] = { 523, 659, 784, 1047 };
  for (int hz : ta) { tone_(hz); delay(140); }
  quiet();
  show("you\nbelieved\nthat?");
  delay(2800);
  show("it's a\nbuzzer,\nman.");
  for (int i = 0; i < 6; i++) { flagAt(i & 1 ? 1.0 : 0.7); delay(330); }
  delay(1500);
  flagAt(0);
  delay(500);
}

// ---- idle ----
const char *IDLE[] = {
  "do not\npress\nthe\nbutton",
  "seriously.",
  "it does\nnothing",
  "you have\nthings\nto do",
  "i know\nyou're\nthinking\nabout it",
  "you're\nbetter\nthan this",
  "walk\naway",
  "this is\na test.",
};
const int IDLE_N = sizeof(IDLE) / sizeof(*IDLE);
int idleI = 0, presses = 0;
uint32_t beatAt = 0, peekUntil = 0, tickUntil = 0;

void idleStart() {
  idleI = 0;
  show(IDLE[0]);
  beatAt = millis() + BEAT_MS;
  Serial.println("event: idle");
}

void idle() {
  uint32_t now = millis();
  if (tickUntil && now > tickUntil) { quiet(); tickUntil = 0; }
  if (peekUntil && now > peekUntil) { flagAt(0); peekUntil = 0; }
  if (now < beatAt) return;
  idleI = (idleI + 1) % IDLE_N;
  show(IDLE[idleI]);
  tone_(1800); tickUntil = now + 18;
  if (idleI & 1) { flagAt(0.22); peekUntil = now + 450; }
  beatAt = now + BEAT_MS;
  Serial.printf("event: beat %d\n", idleI);
}

void serialKeys() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == 'p') { serialPress = true; continue; }
    if (c == 'r') { presses = 0; Serial.println("count reset"); continue; }
    int *v = nullptr, d = 0;
    if (c == '<') { v = &restUs; d = -25; }
    if (c == '>') { v = &restUs; d = 25; }
    if (c == ',') { v = &upUs; d = -25; }
    if (c == '.') { v = &upUs; d = 25; }
    if (!v) continue;
    *v = constrain(*v + d, 600, 2400);
    prefs.putInt(v == &restUs ? "rest" : "up", *v);
    flagUs(*v);
    Serial.printf("rest %d  up %d\n", restUs, upUs);
    delay(600);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  for (int g : {PIN_BUTTON_GND, PIN_BUZZER_GND}) { pinMode(g, OUTPUT); digitalWrite(g, LOW); }
  prefs.begin("dontpress");
  restUs = prefs.getInt("rest", restUs);
  upUs = prefs.getInt("up", upUs);
  ledcAttachChannel(PIN_SERVO, 50, 14, CH_SERVO);
  ledcAttachChannel(PIN_BUZZER, 2000, 10, CH_BUZZ);
  flagAt(0);
  quiet();
  if (!oled.init()) Serial.println("oled: init failed, check SDA 21 / SCL 22 / 3V3 / GND");
  oled.setRotation(2);   // upright with the header pins at the top. 0 flips it
  scr.setColorDepth(8);
  scr.createSprite(128, 64);
  scr.setFont(&fonts::Font0);
  idleStart();
}

void loop() {
  serialKeys();
  if (pressed()) {
    presses++;
    Serial.printf("event: press %d\n", presses);
    if (presses >= PRESSES_TO_ULTIMATE) { ultimate(); presses = 0; }
    else if (presses == 2) reactTwo();
    else reactOne();
    quiet();
    while (held()) delay(10);          // a held button is one press
    delay(60); pressed();
    while (Serial.available()) Serial.read();
    serialPress = false;
    idleStart();
  }
  idle();
  delay(5);
}
