// ADV Max pin map: ESP32-S3 in a screw terminal breakout, wired to the LAFVIN
// board's sockets. Everything but the screen and infrared uses the Cardputer
// ADV's own GPIOs (docs.m5stack.com/en/core/Cardputer-Adv).
#pragma once

namespace advmax {
// Screen: the ADV's GPIO33 and 34 have no pads on the WROOM-1 module.
constexpr int LCD_SCLK = 18, LCD_MOSI = 17, LCD_CS = 7, LCD_DC = 47, LCD_RST = 16, LCD_BL = 38;
// Below the 40 MHz the panel can take, because it now hangs on jumper wires.
constexpr int LCD_HZ = 20000000;

// Same as the ADV. M5Unified sets the I2C, sound and battery pins itself.
constexpr int SD_CS = 12, SD_CLK = 40, SD_MOSI = 14, SD_MISO = 39;

// The ADV's infrared pin, GPIO44, is driven by the board's USB serial chip.
constexpr int IR_TX = 21;

constexpr int ADDR_ES8311 = 0x18, ADDR_TCA8418 = 0x34;
constexpr int ADDR_VOICE_IO = 0x43, ADDR_CARDKB = 0x5F, ADDR_TAB5 = 0x6D;
}  // namespace advmax
