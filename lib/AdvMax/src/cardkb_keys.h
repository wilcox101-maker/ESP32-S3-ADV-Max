// Turns CardKB v1.1 bytes into key positions on the Cardputer's 4x14 matrix.
// Hardware-free so it can be tested on a PC.
//
// The stock CardKB firmware (m5stack/M5-ProductExampleCodes, Unit/CARDKB,
// CardKeyBoard.ino) sends one byte when a key is released, then 0. It never
// reports a held key, so each byte is replayed as a short press and release.
#pragma once
#include <cstddef>
#include <cstdint>

namespace advmax {

struct Pos {
    int8_t x, y;
};

struct Chord {
    Pos keys[2];
    uint8_t count;
};

constexpr Pos KEY_POS_FN{0, 2}, KEY_POS_SHIFT{1, 2}, KEY_POS_CTRL{0, 3}, KEY_POS_OPT{1, 3}, KEY_POS_ALT{2, 3};
constexpr Pos KEY_POS_UP{11, 2}, KEY_POS_LEFT{10, 3}, KEY_POS_DOWN{11, 3}, KEY_POS_RIGHT{12, 3};
constexpr Pos KEY_POS_ESC{0, 0}, KEY_POS_ENTER{13, 2}, KEY_POS_TAB{0, 1}, KEY_POS_BKSP{13, 0}, KEY_POS_SPACE{13, 3};

// Same layout as _key_value_map in M5Cardputer's Keyboard.h; 0 = not a character.
constexpr char LAYER_PLAIN[4][15] = {"`1234567890-=\0", "\0qwertyuiop[]\\", "\0\0asdfghjkl;'\0", "\0\0\0zxcvbnm,./ "};
constexpr char LAYER_SHIFT[4][15] = {"~!@#$%^&*()_+\0", "\0QWERTYUIOP{}|", "\0\0ASDFGHJKL:\"\0", "\0\0\0ZXCVBNM<>? "};

inline Chord one(Pos p) { return {{p, {0, 0}}, 1}; }
inline Chord with(Pos mod, Pos p) { return {{mod, p}, 2}; }

inline Chord chordForChar(char c) {
    if (c == 0) return {{{0, 0}, {0, 0}}, 0};
    for (int8_t y = 0; y < 4; ++y)
        for (int8_t x = 0; x < 14; ++x)
            if (LAYER_PLAIN[y][x] == c) return one({x, y});
    for (int8_t y = 0; y < 4; ++y)
        for (int8_t x = 0; x < 14; ++x)
            if (LAYER_SHIFT[y][x] == c) return with(KEY_POS_SHIFT, {x, y});
    return {{{0, 0}, {0, 0}}, 0};
}

// CardKB has no Ctrl, Opt or Alt, so its Fn layer stands in for them:
// Fn+digit = F1..F10, Fn+letter = Ctrl+letter, Fn+Tab = Opt, Fn+Space = Alt.
inline Chord chordForByte(uint8_t b) {
    switch (b) {
        case 0: return chordForChar(0);
        case 8: return one(KEY_POS_BKSP);
        case 9: return one(KEY_POS_TAB);
        case 10:  // CardKB2
        case 13: return one(KEY_POS_ENTER);
        case 27: return with(KEY_POS_FN, KEY_POS_ESC);
        case 127:
        case 139: return with(KEY_POS_FN, KEY_POS_BKSP);
        case 128: return one(KEY_POS_ESC);  // the ` key itself
        case 140: return one(KEY_POS_OPT);
        case 175: return one(KEY_POS_ALT);
        case 163: return with(KEY_POS_CTRL, KEY_POS_ENTER);
        case 180: return with(KEY_POS_FN, KEY_POS_LEFT);
        case 181: return with(KEY_POS_FN, KEY_POS_UP);
        case 182: return with(KEY_POS_FN, KEY_POS_DOWN);
        case 183: return with(KEY_POS_FN, KEY_POS_RIGHT);
        case 152: return with(KEY_POS_CTRL, KEY_POS_LEFT);
        case 153: return with(KEY_POS_CTRL, KEY_POS_UP);
        case 164: return with(KEY_POS_CTRL, KEY_POS_DOWN);
        case 165: return with(KEY_POS_CTRL, KEY_POS_RIGHT);
        default: break;
    }
    if (b >= 129 && b <= 138) return with(KEY_POS_FN, {static_cast<int8_t>(b - 128), 0});
    char c = 0;
    if (b >= 141 && b <= 150) c = "qwertyuiop"[b - 141];
    if (b >= 154 && b <= 162) c = "asdfghjkl"[b - 154];
    if (b >= 166 && b <= 174) c = "zxcvbnm,."[b - 166];
    if (c) {
        const Chord k = chordForChar(c);
        return with(KEY_POS_CTRL, k.keys[0]);
    }
    if (b >= 32 && b < 127) return chordForChar(static_cast<char>(b));
    return chordForChar(0);
}

// Replays bytes as press, hold, release. The gap matters: M5Cardputer's
// isChange() only sees a change in how many keys are down.
class KeyReplay {
public:
    static constexpr uint32_t HOLD_MS = 80, GAP_MS = 50;

    void push(uint8_t b) {
        if (chordForByte(b).count == 0) return;
        const size_t next = (_head + 1) % SIZE;
        if (next == _tail) return;  // full: drop the newest
        // CardKB2 repeats a held key faster than it can be replayed. Without
        // this, the key would go on repeating long after it was let go.
        if (waiting() >= 2 && _queue[(_head + SIZE - 1) % SIZE] == b && _queue[(_head + SIZE - 2) % SIZE] == b) return;
        _queue[_head] = b;
        _head = next;
    }

    // The keys that are down at `now` (milliseconds, may wrap).
    Chord down(uint32_t now) {
        if (_phase == HOLD && now - _since >= HOLD_MS) {
            _phase = GAP;
            _since = now;
        } else if (_phase == GAP && now - _since >= GAP_MS) {
            _phase = IDLE;
        }
        if (_phase == IDLE && _tail != _head) {
            _current = chordForByte(_queue[_tail]);
            _tail = (_tail + 1) % SIZE;
            _phase = HOLD;
            _since = now;
        }
        return _phase == HOLD ? _current : chordForChar(0);
    }

private:
    enum Phase : uint8_t { IDLE, HOLD, GAP };
    static constexpr size_t SIZE = 32;
    size_t waiting() const { return (_head + SIZE - _tail) % SIZE; }
    uint8_t _queue[SIZE] = {};
    size_t _head = 0, _tail = 0;
    Phase _phase = IDLE;
    uint32_t _since = 0;
    Chord _current{};
};

// M5Cardputer's isChange() only compares how many keys are down. If the keys
// changed but the count did not, the app must see an empty list in between.
template <typename List>
bool changeIsHidden(const List& before, const List& after) {
    return !after.empty() && before.size() == after.size() && !(before == after);
}

}  // namespace advmax
