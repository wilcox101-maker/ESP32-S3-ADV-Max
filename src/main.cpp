// ADV Max home screen and hardware checks (320x240).
// Up/Down or the d-pad picks a check, Enter runs it, Esc or Backspace leaves it.
#include <Arduino.h>
#include <M5Cardputer.h>
#include <SD.h>
#include <SPI.h>
#include <WiFi.h>
#include <advmax_pins.h>

#include <cmath>

namespace {

constexpr int W = 320, H = 240, HEADER = 28, FOOTER = 22, LINE = 18;
constexpr uint16_t INK = 0xE71C, DIM = 0x8C71, ACCENT = 0xFD20, BG = 0x0841, GOOD = 0x5EEB, BAD = 0xF9E7;

M5Canvas canvas(&M5.Display);
String typed;

struct Input {
    bool up = false, down = false, enter = false, back = false;
};

// True once per key press. isChange() is also true when one of two held keys
// is let go, which would repeat the other.
bool newKeyPress()
{
    static size_t held = 0;
    M5Cardputer.update();
    const size_t now   = M5Cardputer.Keyboard.keyList().size();
    const bool pressed = now > held;
    held               = now;
    return pressed;
}

Input readInput()
{
    Input in;
    if (!newKeyPress()) return in;
    auto& kb         = M5Cardputer.Keyboard;
    const auto& keys = kb.keysState();
    in.up    = keys.up || kb.isKeyPressed(';');
    in.down  = keys.down || kb.isKeyPressed('.');
    in.enter = keys.enter;
    in.back  = keys.backspace || keys.esc || kb.isKeyPressed('`');
    return in;
}

bool answers(uint8_t address)
{
    return m5::In_I2C.scanID(address);
}

void frame(const char* title, const char* footer)
{
    canvas.fillScreen(BG);
    canvas.setFont(&fonts::DejaVu18);
    canvas.setTextDatum(middle_left);
    canvas.setTextColor(ACCENT);
    canvas.drawString(title, 10, HEADER / 2 + 1);
    canvas.setFont(&fonts::DejaVu12);
    canvas.setTextColor(DIM);
    canvas.drawString(footer, 10, H - FOOTER / 2);
    canvas.drawFastHLine(0, HEADER, W, DIM);
    canvas.drawFastHLine(0, H - FOOTER, W, DIM);
}

void line(int row, const String& text, uint16_t colour = INK)
{
    canvas.setTextDatum(top_left);
    canvas.setTextColor(colour);
    canvas.drawString(text, 10, HEADER + 8 + row * LINE);
}

void waitForBack()
{
    while (!readInput().back) delay(5);
}

void checkKeyboard()
{
    typed = "";
    String last = "none yet";
    bool redraw = true;
    int leaving = 0;
    while (leaving < 2) {  // Esc twice, so that Backspace can be tested
        if (newKeyPress()) {
            auto& kb      = M5Cardputer.Keyboard;
            const auto& k = kb.keysState();
            leaving       = (k.esc || kb.isKeyPressed('`')) ? leaving + 1 : 0;
            last          = "";
            if (k.fn) last += "Fn ";
            if (k.ctrl) last += "Ctrl ";
            if (k.shift) last += "Shift ";
            if (k.opt) last += "Opt ";
            if (k.alt) last += "Alt ";
            if (k.up) last += "Up ";
            if (k.down) last += "Down ";
            if (k.left) last += "Left ";
            if (k.right) last += "Right ";
            if (k.enter) last += "Enter ";
            if (k.tab) last += "Tab ";
            if (k.backspace) last += "Backspace ";
            if (k.del) last += "Delete ";
            if (k.esc) last += "Esc ";
            if (k.space) last += "Space ";
            for (char c : k.word) {
                last += c;
                if (!k.ctrl) typed += c;
            }
            if (k.backspace && typed.length()) typed.remove(typed.length() - 1);
            if (typed.length() > 30) typed.remove(0, typed.length() - 30);
            redraw = true;
        }
        if (redraw) {
            redraw = false;
            frame("Keyboard", "Press Esc twice to leave");
            const bool tab5 = answers(advmax::ADDR_TAB5), cardkb = answers(advmax::ADDR_CARDKB);
            line(0, tab5 ? "Tab5 Keyboard found" : cardkb ? "CardKB found" : "No keyboard: check 3V3, GND, 8, 9",
                 tab5 || cardkb ? GOOD : BAD);
            line(3, "Last key:  " + last);
            line(5, "Typed:  " + typed + "_");
            canvas.pushSprite(0, 0);
        }
        delay(2);
    }
}

void checkScreen()
{
    const struct {
        const char* name;
        uint16_t colour;
    } fills[] = {{"RED", TFT_RED}, {"GREEN", TFT_GREEN}, {"BLUE", TFT_BLUE}, {"WHITE", TFT_WHITE}, {"BLACK", TFT_BLACK}};
    for (const auto& fill : fills) {
        canvas.fillScreen(fill.colour);
        const uint16_t ink = fill.colour == TFT_BLACK ? TFT_WHITE : TFT_BLACK;
        canvas.drawRect(0, 0, W, H, ink);  // all four edges should be visible
        canvas.setFont(&fonts::DejaVu18);
        canvas.setTextDatum(middle_center);
        canvas.setTextColor(ink);
        canvas.drawString(fill.name, W / 2, H / 2);
        canvas.setFont(&fonts::DejaVu12);
        canvas.drawString("Enter: next    Esc: leave", W / 2, H / 2 + 30);
        canvas.pushSprite(0, 0);
        for (;;) {
            const Input in = readInput();
            if (in.back) return;
            if (in.enter) break;
            delay(5);
        }
    }
}

void checkSpeaker()
{
    int volume = 96;
    bool play  = true;
    for (;;) {
        if (play) {
            play = false;
            frame("Speaker", "Enter: play    Up/Down: volume    Esc: leave");
            line(0, "You should hear three rising notes.");
            line(2, "Volume " + String(volume) + " of 255");
            line(4, "Silent? Check 41, 43 and 42, and whether the", DIM);
            line(5, "LAFVIN's sound data is position 3 or 8.", DIM);
            canvas.pushSprite(0, 0);
            M5Cardputer.Speaker.setVolume(volume);
            for (int hz : {523, 659, 784}) {
                M5Cardputer.Speaker.tone(hz, 200);
                delay(240);
            }
        }
        const Input in = readInput();
        if (in.back) return;
        if (in.up) volume = min(volume + 32, 255);
        if (in.down) volume = max(volume - 32, 0);
        play = in.enter || in.up || in.down;
        delay(5);
    }
}

void checkMicrophone()
{
    if (!answers(advmax::ADDR_ES8311)) {
        frame("Microphone", "Esc: leave");
        line(0, "Audio base not found (address 0x18)", BAD);
        canvas.pushSprite(0, 0);
        waitForBack();
        return;
    }
    static int16_t samples[W];
    M5Cardputer.Speaker.end();  // they share the clock pins
    M5Cardputer.Mic.begin();
    while (!readInput().back) {
        if (!M5Cardputer.Mic.record(samples, W, 16000)) continue;
        while (M5Cardputer.Mic.isRecording()) delay(1);
        int peak = 0;
        for (int16_t s : samples) peak = max(peak, abs(static_cast<int>(s)));
        frame("Microphone", "Esc: leave");
        line(0, "Speak. The line should move.   Peak " + String(peak));
        const int middle = 140;
        for (int x = 1; x < W; ++x) {
            canvas.drawLine(x - 1, middle - samples[x - 1] * 60 / 32768, x, middle - samples[x] * 60 / 32768, ACCENT);
        }
        canvas.pushSprite(0, 0);
    }
    M5Cardputer.Mic.end();
    M5Cardputer.Speaker.begin();
}

void checkCard()
{
    frame("SD card", "Esc: leave");
    SPI.begin(advmax::SD_CLK, advmax::SD_MISO, advmax::SD_MOSI, advmax::SD_CS);
    if (!SD.begin(advmax::SD_CS, SPI, 20000000)) {
        line(0, "No card found", BAD);
        line(2, "Use a FAT32 card. Check 12, 40, 14 and 39.", DIM);
    } else {
        line(0, "Card found, " + String(static_cast<uint32_t>(SD.cardSize() / (1024 * 1024))) + " MB", GOOD);
        File root = SD.open("/");
        int row   = 1;
        for (File f = root.openNextFile(); f && row < 10; f = root.openNextFile(), ++row) {
            line(row, String(f.name()).substring(0, 36) + (f.isDirectory() ? "/" : ""));
        }
        if (row == 1) line(1, "The card is empty.");
        root.close();
        SD.end();
    }
    canvas.pushSprite(0, 0);
    waitForBack();
}

void checkMotion()
{
    while (!readInput().back) {
        frame("Motion", "Esc: leave");
        if (!M5.Imu.isEnabled()) {
            line(0, "BMI270 not found at power-on", BAD);
        } else {
            M5.Imu.update();
            const auto d = M5.Imu.getImuData();
            line(0, "Lying flat, one axis should read about 1 g.");
            line(2, "Tilt    x " + String(d.accel.x, 2) + "   y " + String(d.accel.y, 2) + "   z " + String(d.accel.z, 2));
            line(3, "Turn    x " + String(d.gyro.x, 0) + "   y " + String(d.gyro.y, 0) + "   z " + String(d.gyro.z, 0));
        }
        canvas.pushSprite(0, 0);
        delay(40);
    }
}

// One NEC remote-control frame on a 38 kHz carrier.
bool sendNec(uint8_t address, uint8_t command)
{
    if (!rmtInit(advmax::IR_TX, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, 1000000)) return false;
    if (!rmtSetCarrier(advmax::IR_TX, true, false, 38000, 0.33f)) return false;
    const uint32_t bits = address | (uint32_t)(uint8_t)~address << 8 | (uint32_t)command << 16 | (uint32_t)(uint8_t)~command << 24;
    rmt_data_t data[34];
    const auto pulse = [](uint32_t mark, uint32_t space) {
        rmt_data_t d;
        d.level0 = 1, d.duration0 = mark, d.level1 = 0, d.duration1 = space;
        return d;
    };
    data[0] = pulse(9000, 4500);
    for (int i = 0; i < 32; ++i) data[i + 1] = pulse(560, (bits >> i & 1) ? 1690 : 560);
    data[33] = pulse(560, 560);
    const bool sent = rmtWrite(advmax::IR_TX, data, 34, 200);
    rmtDeinit(advmax::IR_TX);
    return sent;
}

void checkInfrared()
{
    int count = 0;
    bool ok   = true;
    for (;;) {
        frame("Infrared", "Enter: send    Esc: leave");
        line(0, "Point a phone camera at the LED and press Enter.");
        line(1, "It should flicker on the phone's screen.");
        line(3, "Sent " + String(count) + " times", ok ? INK : BAD);
        canvas.pushSprite(0, 0);
        for (;;) {
            const Input in = readInput();
            if (in.back) return;
            if (in.enter) break;
            delay(5);
        }
        for (int i = 0; i < 8; ++i) {
            ok = sendNec(0x11, 0x34);
            delay(60);
        }
        ++count;
    }
}

void checkWifi()
{
    frame("Wi-Fi", "Scanning...");
    canvas.pushSprite(0, 0);
    WiFi.mode(WIFI_STA);
    const int found = WiFi.scanNetworks();
    frame("Wi-Fi", "Esc: leave");
    line(0, String(max(found, 0)) + " networks found", found > 0 ? GOOD : BAD);
    for (int i = 0; i < min(found, 9); ++i) {
        line(i + 1, String(WiFi.RSSI(i)) + " dBm   " + WiFi.SSID(i).substring(0, 28));
    }
    WiFi.scanDelete();
    WiFi.mode(WIFI_OFF);
    canvas.pushSprite(0, 0);
    waitForBack();
}

void showSystem()
{
    const struct {
        uint8_t address;
        const char* name;
    } parts[] = {{advmax::ADDR_TAB5, "Tab5 Keyboard"},
                 {advmax::ADDR_CARDKB, "CardKB keyboard"},
                 {advmax::ADDR_ES8311, "Audio base (ES8311)"},
                 {0x68, "BMI270 motion (0x68)"},
                 {0x69, "BMI270 motion (0x69)"}};
    frame("System", "Esc: leave");
    line(0, "Flash " + String(ESP.getFlashChipSize() / 1048576) + " MB    PSRAM " + String(ESP.getPsramSize() / 1048576) + " MB");
    line(1, "Free memory " + String(ESP.getFreeHeap() / 1024) + " KB");
    const int mv = M5.Power.getBatteryVoltage();
    line(2, mv > 2500 ? "Battery " + String(mv) + " mV" : String("Battery not fitted"));
    int row = 4;
    for (const auto& part : parts) {
        const bool found = answers(part.address);
        line(row++, String(found ? "Found       " : "Not found   ") + part.name, found ? GOOD : DIM);
    }
    canvas.pushSprite(0, 0);
    waitForBack();
}

const struct {
    const char* name;
    void (*run)();
} CHECKS[] = {{"Keyboard", checkKeyboard}, {"Screen", checkScreen},     {"Speaker", checkSpeaker},
              {"SD card", checkCard},      {"Microphone", checkMicrophone}, {"Motion", checkMotion},
              {"Infrared", checkInfrared}, {"Wi-Fi", checkWifi},        {"System", showSystem}};
constexpr int COUNT = sizeof(CHECKS) / sizeof(CHECKS[0]);
int selected = 0;

void drawHome()
{
    frame("ADV Max", "Up/Down: choose    Enter: run");
    for (int i = 0; i < COUNT; ++i) {
        const int y = HEADER + 4 + i * 20;
        if (i == selected) canvas.fillRoundRect(6, y, W - 12, 19, 4, ACCENT);
        canvas.setTextDatum(middle_left);
        canvas.setTextColor(i == selected ? BG : INK);
        canvas.drawString(CHECKS[i].name, 16, y + 10);
    }
    canvas.pushSprite(0, 0);
}

}  // namespace

void setup()
{
    auto cfg = M5.config();
    M5Cardputer.begin(cfg, true);
    Serial.begin(115200);
    Serial.println("ADV Max ready");
    M5Cardputer.Display.setBrightness(160);
    canvas.setColorDepth(16);
    if (!canvas.createSprite(W, H)) {
        Serial.println("No memory for the screen buffer: is PSRAM enabled?");
        M5Cardputer.Display.drawString("PSRAM not found", 10, 10);
        while (true) delay(1000);
    }
    drawHome();
}

void loop()
{
    const Input in = readInput();
    if (in.up) selected = (selected + COUNT - 1) % COUNT;
    if (in.down) selected = (selected + 1) % COUNT;
    if (in.enter) CHECKS[selected].run();
    if (in.up || in.down || in.enter) drawHome();
    delay(5);
}
