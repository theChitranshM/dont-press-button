// ELEGOO ESP32 30-pin (ESP-WROOM-32) + 0.96" SSD1306 I2C OLED. Change pins here.
#pragma once
#define LGFX_USE_V1
#include <LovyanGFX.hpp>

#define PIN_SDA     21
#define PIN_SCL     22
#define PIN_BUTTON  27   // blue switch, other leg to GND
#define PIN_BUTTON_GND 26   // held LOW: a spare ground for the switch, so no breadboard is needed
#define PIN_BUZZER_GND 33   // held LOW: a spare ground for the buzzer
#define PIN_BOOT    0    // on-board BOOT button, works as a second press
#define PIN_SERVO   13
#define PIN_BUZZER  25   // passive buzzer (37-in-1 kit)
#define OLED_ADDR   0x3C

class OLED : public lgfx::LGFX_Device {
  lgfx::Panel_SSD1306 panel;
  lgfx::Bus_I2C bus;
public:
  OLED() {
    auto b = bus.config();
    b.i2c_port = 0; b.freq_write = 400000; b.freq_read = 400000;
    b.pin_sda = PIN_SDA; b.pin_scl = PIN_SCL; b.i2c_addr = OLED_ADDR;
    bus.config(b);
    panel.setBus(&bus);
    auto p = panel.config();
    p.panel_width = 128; p.panel_height = 64;
    panel.config(p);
    setPanel(&panel);
  }
};
