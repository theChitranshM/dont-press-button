// wiring check for don't press button. tells you which part is alive.
// screen shows the I2C result and the button state; the servo sweeps and the buzzer chirps every 3s.
#include "board.h"
#include <Wire.h>

OLED oled;

void setup() {
  Serial.begin(115200);
  delay(400);
  Wire.begin(PIN_SDA, PIN_SCL);
  int found = 0;
  for (int a = 8; a < 120; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf("i2c device at 0x%02X\n", a); found++; }
  }
  Serial.printf("i2c: %d device(s)%s\n", found, found ? "" : ". OLED not answering: check SDA 21, SCL 22, 3V3, GND");
  Wire.end();
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  ledcAttachChannel(PIN_SERVO, 50, 14, 0);
  ledcAttachChannel(PIN_BUZZER, 2000, 10, 2);
  ledcWrite(PIN_BUZZER, 0);
  oled.init();
  oled.setRotation(2);
  oled.fillScreen(0);
  oled.setTextColor(TFT_WHITE, TFT_BLACK);
  oled.setTextSize(2);
  oled.drawString("screen ok", 8, 4);
  oled.display();
}

void loop() {
  static uint32_t next = 0;
  static int last = -1, phase = 0, count = 0;
  int b = digitalRead(PIN_BUTTON) == LOW;
  if (b != last) {
    last = b;
    if (b) count++;
    Serial.printf("button %s (presses: %d)\n", b ? "DOWN" : "up", count);
    char s[16];
    snprintf(s, sizeof s, "%s %-3d", b ? "DOWN" : "up  ", count);
    oled.drawString(s, 8, 36);
    oled.display();
    delay(30);
  }
  if (millis() > next) {
    next = millis() + 3000;
    int us = (phase++ & 1) ? 1900 : 1000;
    Serial.printf("servo -> %d us, buzzer chirp\n", us);
    ledcWrite(PIN_SERVO, (uint32_t)us * 16383 / 20000);
    ledcWriteTone(PIN_BUZZER, 1800); delay(400); ledcWrite(PIN_BUZZER, 0);   // passive buzzer
    delay(250);
    ledcDetach(PIN_BUZZER);                                                    // active buzzer: steady high
    pinMode(PIN_BUZZER, OUTPUT); digitalWrite(PIN_BUZZER, HIGH); delay(400); digitalWrite(PIN_BUZZER, LOW);
    ledcAttachChannel(PIN_BUZZER, 2000, 10, 2); ledcWrite(PIN_BUZZER, 0);
  }
}
