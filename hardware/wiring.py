"""The ADV Max wiring, once. The schematic and the diagrams are drawn from it,
and check_wiring.py compares it with the firmware's pin map."""

# ESP32-S3-DevKitC-1 v1.0 header order, pin 1 at the antenna end.
J1 = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10", "11", "12", "13", "14", "5V", "GND"]
J3 = ["GND", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48", "47", "21", "20", "19", "GND", "GND"]
GPIO_ALIAS = {"TX": "43", "RX": "44"}

# signal: ESP32-S3 board terminal
MCU = {
    "LCD_CS": "7", "LCD_RST": "16", "LCD_MOSI": "17", "LCD_SCLK": "18", "LCD_DC": "47", "LCD_BL": "38",
    "SD_CS": "12", "SD_CLK": "40", "SD_MOSI": "14", "SD_MISO": "39",
    "I2S_BCLK": "41", "I2S_WS": "TX", "I2S_DOUT": "42", "I2S_DIN": "46",
    "I2C_SDA": "8", "I2C_SCL": "9", "KB_INT": "11", "IR_TX": "21", "VBAT_SENSE": "10",
    "GROVE_G1": "1", "GROVE_G2": "2",
    "BTN_RST": "RST", "BTN_GO": "0",  # LAFVIN's MENU and OPTION buttons, as the ADV's RESET and GO
    "EXT_RST": "3", "EXT_INT": "4", "EXT_CS": "5", "EXT_BUSY": "6", "EXT_TX": "13", "EXT_RX": "15",
}

# signal: LAFVIN rear socket position, named after the GPIO that used to sit there
HUB = {
    "LCD_CS": "7", "LCD_RST": "16", "LCD_MOSI": "17", "LCD_SCLK": "18", "LCD_DC": "15", "LCD_BL": "6",
    "SD_CS": "1", "SD_CLK": "2", "SD_MOSI": "42", "SD_MISO": "41",
    "I2S_BCLK": "9", "I2S_WS": "10", "I2S_DOUT": "3",
    "BTN_RST": "5", "BTN_GO": "4",  # MENU and OPTION
}
