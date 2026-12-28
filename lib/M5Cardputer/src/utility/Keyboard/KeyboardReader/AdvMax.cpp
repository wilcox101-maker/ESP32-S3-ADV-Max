#include "AdvMax.h"
#include <Arduino.h>
#include <M5Unified.h>
#include <advmax_pins.h>
#include <algorithm>

namespace {
constexpr uint32_t I2C_HZ = 100000, POLL_MS = 10, RESCAN_MS = 1000;
constexpr uint8_t TAB5_EVENT_NUM = 0x02, TAB5_MODE = 0x10, TAB5_KEY_EVENT = 0x20, TAB5_QUEUE = 32;
}  // namespace

void AdvMaxKeyboardReader::begin()
{
    auto& bus  = m5::In_I2C;
    _last_scan = millis();
    if (!_has_tab5 && bus.scanID(advmax::ADDR_TAB5, I2C_HZ)) {
        // Normal mode, then drop anything typed before we were listening.
        _has_tab5 = bus.writeRegister8(advmax::ADDR_TAB5, TAB5_MODE, 0, I2C_HZ) &&
                    bus.writeRegister8(advmax::ADDR_TAB5, TAB5_EVENT_NUM, 0, I2C_HZ);
        _tab5.clear();
    }
    if (!_has_cardkb) _has_cardkb = bus.scanID(advmax::ADDR_CARDKB, I2C_HZ);
}

void AdvMaxKeyboardReader::update()
{
    const uint32_t now = millis();
    // Anything plugged in late, or lost for a moment, is found again.
    if (!(_has_tab5 && _has_cardkb) && now - _last_scan >= RESCAN_MS) begin();

    if (now - _last_poll >= POLL_MS) {
        _last_poll = now;
        if (_has_tab5) pollTab5();
        if (_has_cardkb) pollCardKB();
    }

    _key_list.clear();
    _tab5.forEach([this](const advmax::Chord& chord) { add(chord); });
    add(_replay.down(now));
    if (advmax::changeIsHidden(_shown, _key_list)) _key_list.clear();
    _shown = _key_list;
}

void AdvMaxKeyboardReader::pollTab5()
{
    for (int i = 0; i < TAB5_QUEUE; ++i) {
        uint8_t e = 0;
        if (!m5::In_I2C.readRegister(advmax::ADDR_TAB5, TAB5_KEY_EVENT, &e, 1, I2C_HZ)) {
            _has_tab5 = false;
            _tab5.clear();  // so no key stays stuck down
            return;
        }
        if (e == advmax::Tab5Keys::NO_EVENT) return;
        _tab5.event(e);
    }
    _tab5.clear();  // the keyboard's queue was full, so a release may be lost
}

void AdvMaxKeyboardReader::pollCardKB()
{
    uint8_t b          = 0;
    const bool ok      = m5::In_I2C.start(advmax::ADDR_CARDKB, true, I2C_HZ) && m5::In_I2C.read(&b, 1, true);
    const bool stopped = m5::In_I2C.stop();
    if (ok && stopped) {
        _replay.push(b);
    } else {
        _has_cardkb = false;
    }
}

void AdvMaxKeyboardReader::add(const advmax::Chord& chord)
{
    for (uint8_t i = 0; i < chord.count; ++i) {
        const Point2D_t p{chord.keys[i].x, chord.keys[i].y};
        if (std::find(_key_list.begin(), _key_list.end(), p) == _key_list.end()) _key_list.push_back(p);
    }
}
