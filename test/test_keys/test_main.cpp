#include <unity.h>
#include "tab5_keys.h"
#include <string>
#include "cardkb_keys.h"
using namespace advmax;
void setUp() {}
void tearDown() {}
static bool is(Pos a, Pos b) { return a.x == b.x && a.y == b.y; }

// Every printable character must come back as itself through the ADV layers.
void test_printable_round_trip() {
    for (int c = 32; c < 127; ++c) {
        const Chord k = chordForByte(static_cast<uint8_t>(c));
        TEST_ASSERT_TRUE_MESSAGE(k.count > 0, "no key");
        const Pos p = k.keys[k.count - 1];
        const char got = k.count == 2 ? LAYER_SHIFT[p.y][p.x] : LAYER_PLAIN[p.y][p.x];
        if (k.count == 2) TEST_ASSERT_TRUE(is(k.keys[0], KEY_POS_SHIFT));
        TEST_ASSERT_EQUAL_CHAR(c, got);
    }
}
// Every byte in the CardKB table (KeyMap), and CardKB2's Enter (10), must do something.
void test_every_cardkb_byte_is_mapped() {
    for (int b = 1; b < 256; ++b) {
        const bool sent = (b >= 8 && b <= 10) || b == 13 || b == 27 || (b >= 32 && b <= 150) || (b >= 152 && b <= 175) ||
                          (b >= 180 && b <= 183);
        TEST_ASSERT_EQUAL_MESSAGE(sent, chordForByte(static_cast<uint8_t>(b)).count > 0, "wrong mapping");
    }
}
void test_arrows_and_function_keys() {
    TEST_ASSERT_TRUE(is(chordForByte(180).keys[1], KEY_POS_LEFT));
    TEST_ASSERT_TRUE(is(chordForByte(181).keys[1], KEY_POS_UP));
    TEST_ASSERT_TRUE(is(chordForByte(182).keys[1], KEY_POS_DOWN));
    TEST_ASSERT_TRUE(is(chordForByte(183).keys[1], KEY_POS_RIGHT));
    TEST_ASSERT_TRUE(is(chordForByte(181).keys[0], KEY_POS_FN));
    TEST_ASSERT_TRUE(is(chordForByte(129).keys[1], Pos{1, 0}));   // F1
    TEST_ASSERT_TRUE(is(chordForByte(138).keys[1], Pos{10, 0}));  // F10
    TEST_ASSERT_TRUE(is(chordForByte(168).keys[0], KEY_POS_CTRL));
    TEST_ASSERT_TRUE(is(chordForByte(168).keys[1], Pos{5, 3}));  // Ctrl+C
}
void test_repeated_letter_gives_two_presses() {
    KeyReplay r;
    r.push('a');
    r.push('a');
    int presses = 0;
    bool was = false;
    for (uint32_t t = 0; t < 1000; t += 10) {
        const bool now = r.down(t).count > 0;
        if (now && !was) ++presses;
        was = now;
    }
    TEST_ASSERT_EQUAL(2, presses);
    TEST_ASSERT_FALSE(was);
}
void test_clock_wrap_and_overflow() {
    KeyReplay r;
    for (int i = 0; i < 100; ++i) r.push(i % 2 ? 'x' : 'y');
    int presses = 0;
    bool was = false;
    for (uint32_t i = 0; i < 10000; i += 10) {
        const bool now = r.down(0xFFFFFF00u + i).count > 0;
        if (now && !was) ++presses;
        was = now;
    }
    TEST_ASSERT_EQUAL(31, presses);
    TEST_ASSERT_FALSE(was);
}
// The keys an app would see, as x,y pairs.
std::string pressed(const Tab5Keys& k) {
    std::string out;
    k.forEach([&](const Chord& c) {
        for (int i = 0; i < c.count; ++i) out += std::to_string(c.keys[i].x) + "," + std::to_string(c.keys[i].y) + " ";
    });
    return out;
}
uint8_t press(int row, int col) { return 0x80 | row << 4 | col; }
void test_tab5_every_key_gives_something_and_releases() {
    Tab5Keys k;
    for (int row = 0; row < 5; ++row)
        for (int col = 0; col < 14; ++col) {
            k.event(press(row, col));
            TEST_ASSERT_FALSE_MESSAGE(pressed(k).empty(), (std::to_string(row) + "," + std::to_string(col)).c_str());
            k.event(row << 4 | col);
            TEST_ASSERT_TRUE(pressed(k).empty());
        }
    k.event(0xFF);
    k.event(press(5, 0));
    k.event(press(0, 14));
    TEST_ASSERT_TRUE(pressed(k).empty());
}
void test_tab5_layers() {
    Tab5Keys k;
    k.event(press(3, 2));  // a
    TEST_ASSERT_EQUAL_STRING("2,2 ", pressed(k).c_str());
    k.event(press(3, 1));  // Aa: Shift
    TEST_ASSERT_EQUAL_STRING("2,2 1,2 ", pressed(k).c_str());
    k.clear();
    k.event(press(1, 8));  // * is Shift+8
    TEST_ASSERT_EQUAL_STRING("1,2 8,0 ", pressed(k).c_str());
    k.clear();
    k.event(press(3, 0));
    k.event(press(1, 8));  // Sym picks /, with no Fn or Shift left over
    TEST_ASSERT_EQUAL_STRING("12,3 ", pressed(k).c_str());
    k.clear();
    k.event(press(3, 0));
    k.event(press(0, 1));  // Sym+1 = Fn+1 = F1
    TEST_ASSERT_EQUAL_STRING("1,0 0,2 ", pressed(k).c_str());
    k.clear();
    k.event(press(3, 11));  // up arrow
    TEST_ASSERT_EQUAL_STRING("0,2 11,2 ", pressed(k).c_str());
    k.clear();
    k.event(press(3, 0));
    k.event(press(2, 0));  // Sym+Tab = Opt
    TEST_ASSERT_EQUAL_STRING("1,3 ", pressed(k).c_str());
    k.clear();
    k.event(press(4, 0));
    k.event(press(4, 4));  // Ctrl+C
    TEST_ASSERT_EQUAL_STRING("0,3 5,3 ", pressed(k).c_str());
}
void test_held_cardkb2_key_stops_soon_after_release() {
    KeyReplay r;
    uint32_t t = 0;
    for (; t < 3000; t += 10) {  // held for 3 s, one byte every 50 ms
        if (t % 50 == 0) r.push('x');
        r.down(t);
    }
    int presses = 0;
    bool was = false;
    for (; t < 6000; t += 10) {
        const bool now = r.down(t).count > 0;
        if (now && !was) ++presses;
        was = now;
    }
    TEST_ASSERT_LESS_OR_EQUAL(3, presses);
    TEST_ASSERT_TRUE(is(chordForByte(10).keys[0], KEY_POS_ENTER));
}
// Every key against the table in M5Stack's keyboard firmware (key_value_map).
void test_tab5_matches_firmware_table() {
    const char* first[5] = {" 1234567890-+ ", "`!@#$%^&*()[]\\", " qwertyuiop;' ", "  asdfghjkl _ ", "  zxcvbnm.    "};
    const char* second[5] = {" 1234567890-+ ", "~?@#$%^&/<>{}|", " QWERTYUIOP:\" ", "  ASDFGHJKL = ", "  ZXCVBNM,    "};
    for (int aa = 0; aa < 2; ++aa)
        for (int row = 0; row < 5; ++row)
            for (int col = 0; col < 14; ++col) {
                const char want = (aa ? second : first)[row][col];
                if (want == ' ' || (aa && row == 0)) continue;
                Tab5Keys k;
                if (aa) k.event(press(3, 1));
                k.event(press(row, col));
                bool shift = false;
                char plain = 0, shifted = 0;
                k.forEach([&](const Chord& c) {
                    for (int i = 0; i < c.count; ++i) {
                        if (is(c.keys[i], KEY_POS_SHIFT)) {
                            shift = true;
                        } else {
                            plain = LAYER_PLAIN[c.keys[i].y][c.keys[i].x];
                            shifted = LAYER_SHIFT[c.keys[i].y][c.keys[i].x];
                        }
                    }
                });
                TEST_ASSERT_EQUAL_CHAR(want, shift ? shifted : plain);
            }
}
void test_symbol_survives_letting_go_of_sym_first() {
    Tab5Keys k;
    k.event(press(3, 0));
    k.event(press(1, 8));
    k.event(0x30);  // Sym up, "/" still down
    TEST_ASSERT_EQUAL_STRING("12,3 ", pressed(k).c_str());
}
void test_same_count_change_is_noticed() {
    using List = std::string;  // any list type will do
    TEST_ASSERT_TRUE(changeIsHidden(List("a"), List("b")));  // Sym, then "/"
    TEST_ASSERT_FALSE(changeIsHidden(List("a"), List("a")));
    TEST_ASSERT_FALSE(changeIsHidden(List("a"), List("ab")));
    TEST_ASSERT_FALSE(changeIsHidden(List(), List()));
}
int main() {
    UNITY_BEGIN();
    RUN_TEST(test_printable_round_trip);
    RUN_TEST(test_every_cardkb_byte_is_mapped);
    RUN_TEST(test_arrows_and_function_keys);
    RUN_TEST(test_repeated_letter_gives_two_presses);
    RUN_TEST(test_clock_wrap_and_overflow);
    RUN_TEST(test_tab5_every_key_gives_something_and_releases);
    RUN_TEST(test_tab5_layers);
    RUN_TEST(test_held_cardkb2_key_stops_soon_after_release);
    RUN_TEST(test_tab5_matches_firmware_table);
    RUN_TEST(test_symbol_survives_letting_go_of_sym_first);
    RUN_TEST(test_same_count_change_is_noticed);
    return UNITY_END();
}
