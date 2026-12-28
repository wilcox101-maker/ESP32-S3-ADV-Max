/*
 * SPDX-FileCopyrightText: 2025 M5Stack Technology CO LTD
 *
 * SPDX-License-Identifier: MIT
 */
#include "M5Cardputer.h"
#include <advmax_pins.h>
#include <lgfx/v1/panel/Panel_ST7789.hpp>

using namespace m5;

M5_CARDPUTER M5Cardputer;

namespace {

// ADV Max: M5GFX cannot detect this screen, so it is described here and the
// board is declared a Cardputer ADV before M5.begin() runs. M5Unified then
// skips detection and uses the ADV's I2C, sound, battery and button pins.
class AdvMaxPanel : public lgfx::Panel_ST7789 {
public:
    AdvMaxPanel()
    {
        auto bus         = _bus_spi.config();
        bus.spi_host     = SPI3_HOST;  // leaves SPI2 (Arduino's SPI) for the SD card
        bus.spi_mode     = 0;
        bus.freq_write   = advmax::LCD_HZ;
        bus.spi_3wire    = true;
        bus.dma_channel  = SPI_DMA_CH_AUTO;
        bus.pin_sclk     = advmax::LCD_SCLK;
        bus.pin_mosi     = advmax::LCD_MOSI;
        bus.pin_miso     = -1;
        bus.pin_dc       = advmax::LCD_DC;
        _bus_spi.config(bus);
        setBus(&_bus_spi);

        auto light        = _backlight.config();
        light.pin_bl      = advmax::LCD_BL;
        light.freq        = 5000;
        light.pwm_channel = 7;
        _backlight.config(light);
        setLight(&_backlight);

        auto cfg          = config();
        cfg.pin_cs        = advmax::LCD_CS;
        cfg.pin_rst       = advmax::LCD_RST;
        cfg.memory_width  = 240;
        cfg.memory_height = 320;
        cfg.panel_width   = 240;
        cfg.panel_height  = 320;
        cfg.readable      = false;
        cfg.invert        = false;
        cfg.rgb_order     = true;
        cfg.bus_shared    = false;
        config(cfg);
    }

    // Show only the ADV's 240x135, in the middle of the 320x240 screen.
    void useAdvWindow()
    {
        auto cfg         = config();
        cfg.panel_width  = 135;
        cfg.panel_height = 240;
        cfg.offset_x     = 52;
        cfg.offset_y     = 40;
        config(cfg);
    }

private:
    lgfx::Bus_SPI _bus_spi;
    lgfx::Light_PWM _backlight;
};

struct BoardAccess : M5GFX {
    static void set(M5GFX &gfx, m5gfx::board_t board)
    {
        gfx.*(&BoardAccess::_board) = board;
    }
};

void beginAdvMaxDisplay()
{
    static AdvMaxPanel panel;
    if (M5.Display.getBoard() != m5gfx::board_t::board_unknown) return;
    M5.Display.init(&panel);  // also clears the whole screen to black
#ifndef ADVMAX_NATIVE
    panel.useAdvWindow();
#endif
    M5.Display.setRotation(1);
    BoardAccess::set(M5.Display, m5gfx::board_t::board_M5CardputerADV);
}

// The Atomic Audio-3.5 Base (and Voice Base) has the ADV's codec, but its amplifier is switched by
// an I/O chip that the ADV doesn't have. Same writes as M5Unified's
// _speaker_enabled_cb_atomic_echo.
void enableVoiceBaseAmp()
{
    if (!m5::In_I2C.scanID(advmax::ADDR_ES8311) || !m5::In_I2C.scanID(advmax::ADDR_VOICE_IO)) return;
    constexpr uint8_t writes[][2] = {{0x03, 0xFF}, {0x05, 0xFF}, {0x07, 0x00}, {0x0B, 0x00}};
    for (const auto &w : writes) m5::In_I2C.writeRegister8(advmax::ADDR_VOICE_IO, w[0], w[1], 100000);
}

}  // namespace

void M5_CARDPUTER::begin(bool enableKeyboard)
{
    beginAdvMaxDisplay();
    M5.begin();
    enableVoiceBaseAmp();
    _enableKeyboard = enableKeyboard;
    if (enableKeyboard) {
        Keyboard.begin();
    }
}

void M5_CARDPUTER::begin(m5::M5Unified::config_t cfg, bool enableKeyboard)
{
    beginAdvMaxDisplay();
    M5.begin(cfg);
    enableVoiceBaseAmp();
    _enableKeyboard = enableKeyboard;
    if (enableKeyboard) {
        Keyboard.begin();
    }
}

void M5_CARDPUTER::update(void)
{
    M5.update();
    if (_enableKeyboard) {
        Keyboard.updateKeyList();
        Keyboard.updateKeysState();
    }
}
