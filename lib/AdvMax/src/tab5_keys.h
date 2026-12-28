// Turns M5Stack Tab5 Keyboard events into keys on the Cardputer's 4x14 matrix.
// Hardware-free so it can be tested on a PC.
//
// Layout and event format are from M5Stack's keyboard firmware (MIT,
// m5stack/M5Tab5-Keyboard-Internal-FW, user_keyboard_handle.c) and its I2C
// protocol V1.0. Normal mode sends one byte for each press and release:
// bit 7 pressed, bits 6-4 row, bits 3-0 column, 0xFF when nothing is waiting.
#pragma once
#include "cardkb_keys.h"

namespace advmax {

class Tab5Keys {
public:
    static constexpr int ROWS = 5, COLS = 14;
    static constexpr uint8_t NO_EVENT = 0xFF;

    void event(uint8_t e) {
        const uint8_t row = (e >> 4) & 7, col = e & 15;
        if (e == NO_EVENT || row >= ROWS || col >= COLS) return;
        if (e & 0x80) {
            // The symbol is settled at the press, so that letting go of Sym or
            // Aa first does not turn a held "/" into "*".
            const bool sym = isDown(3, 0), aa = isDown(3, 1);
            const bool second = (SECOND[row][col] != ' ' && (sym || aa)) || (sym && row == 2 && col == 0);
            _down[row] |= 1u << col;
            _second[row] = second ? _second[row] | 1u << col : _second[row] & ~(1u << col);
        } else {
            _down[row] &= ~(1u << col);
        }
    }

    void clear() {
        for (auto& row : _down) row = 0;
        for (auto& row : _second) row = 0;
    }

    // Calls add(Chord) for everything that is down. Aa works as Shift and Sym
    // as Fn. On keys printed with two symbols, either one picks the second.
    template <typename Add>
    void forEach(Add add) const {
        const bool sym = isDown(3, 0), aa = isDown(3, 1);
        bool used = false;  // Sym or Aa already picked a symbol or Opt
        for (int row = 0; row < ROWS; ++row) {
            for (int col = 0; col < COLS; ++col) {
                if (!isDown(row, col) || (row == 3 && col < 2)) continue;
                const bool second = _second[row] >> col & 1;
                used |= second;
                if (second && row == 2 && col == 0) {
                    add(one(KEY_POS_OPT));  // Sym+Tab: there is no Opt key
                } else if (second) {
                    add(chordForChar(SECOND[row][col]));
                } else {
                    add(chordFor(row, col));
                }
            }
        }
        if (aa && !used) add(one(KEY_POS_SHIFT));
        if (sym && !used) add(one(KEY_POS_FN));
    }

private:
    // Spaces mark keys that chordFor() handles, or that have no second symbol.
    static constexpr char FIRST[ROWS][COLS + 1] = {" 1234567890-+ ", "`!@#$%^&*()[]\\", " qwertyuiop;' ",
                                                   "  asdfghjkl _ ", "  zxcvbnm.    "};
    static constexpr char SECOND[ROWS][COLS + 1] = {"              ", "~?@#$%^&/<>{}|", "           :\" ",
                                                    "            = ", "         ,    "};

    bool isDown(int row, int col) const { return _down[row] >> col & 1; }

    static Chord chordFor(int row, int col) {
        switch (row * COLS + col) {
            case 0: return with(KEY_POS_FN, KEY_POS_ESC);
            case 13: return with(KEY_POS_FN, KEY_POS_BKSP);  // del
            case 2 * COLS: return one(KEY_POS_TAB);
            case 2 * COLS + 13: return one(KEY_POS_BKSP);
            case 3 * COLS + 11: return with(KEY_POS_FN, KEY_POS_UP);
            case 3 * COLS + 13: return one(KEY_POS_ENTER);
            case 4 * COLS: return one(KEY_POS_CTRL);
            case 4 * COLS + 1: return one(KEY_POS_ALT);
            case 4 * COLS + 10: return with(KEY_POS_FN, KEY_POS_LEFT);
            case 4 * COLS + 11: return with(KEY_POS_FN, KEY_POS_DOWN);
            case 4 * COLS + 12: return with(KEY_POS_FN, KEY_POS_RIGHT);
            case 4 * COLS + 13: return one(KEY_POS_SPACE);
            default: return chordForChar(FIRST[row][col]);
        }
    }

    uint16_t _down[ROWS] = {}, _second[ROWS] = {};
};

}  // namespace advmax
