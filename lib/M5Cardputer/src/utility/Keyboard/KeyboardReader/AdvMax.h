// ADV Max: reads an M5Stack Tab5 Keyboard or CardKB v1.1 as keys on the
// Cardputer matrix.
#pragma once
#include "KeyboardReader.h"
#include <cardkb_keys.h>
#include <tab5_keys.h>

class AdvMaxKeyboardReader : public KeyboardReader {
public:
    void begin() override;
    void update() override;

private:
    void add(const advmax::Chord& chord);
    void pollTab5();
    void pollCardKB();
    std::vector<Point2D_t> _shown;
    advmax::Tab5Keys _tab5;
    advmax::KeyReplay _replay;
    bool _has_tab5 = false, _has_cardkb = false;
    uint32_t _last_poll = 0, _last_scan = 0;
};
