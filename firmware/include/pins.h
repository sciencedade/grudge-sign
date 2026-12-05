#pragma once

// ============================================================================
// GrudgeSign ESP32-S3-DevKitC-1 Audited Safe GPIO Pinout
// Avoids: GPIO0 (boot strap), GPIO3 (JTAG strap), GPIO19/20 (native USB D-/D+),
//         GPIO26-37 (Flash / Octal PSRAM), GPIO45/46 (VDD_SPI / LOG strapping)
// ============================================================================

namespace grudge_pins {

// 2.9" B/W E-Ink Display (SPI2 / FSPI)
constexpr int EPD_MOSI = 11;
constexpr int EPD_SCK  = 12;
constexpr int EPD_CS   = 10;
constexpr int EPD_DC   = 9;
constexpr int EPD_RST  = 8;
constexpr int EPD_BUSY = 7;

// HLK-LD2410C 24GHz mmWave Radar (UART1 + digital OUT)
// Note: RADAR_RX connects to LD2410 TX; RADAR_TX connects to LD2410 RX
constexpr int RADAR_RX  = 18;
constexpr int RADAR_TX  = 17;
constexpr int RADAR_OUT = 16;

// Optional Door-Battery Mod: AM312 PIR on RTC-capable GPIO4 (ext0 wakeup)
constexpr int PIR_DATA  = 4;
// Battery voltage divider (2x 220kOhm to VBAT, 100nF bypass) on ADC1_CH0
constexpr int VBAT_ADC  = 1;

// 180-deg Servo PWM + Anti-Brownout N/P-MOSFET high-side power switch gate
// SERVO_PWR_EN defaults LOW at boot (floating/pulled down) until servo moves
constexpr int SERVO_PWM    = 15;
constexpr int SERVO_PWR_EN = 14;

// Tactile Body Buttons (active LOW with internal INPUT_PULLUP)
constexpr int BTN_STATE  = 5;
constexpr int BTN_ACTION = 6;

// Mini Passive Piezo Buzzer (LEDC PWM tone)
constexpr int BUZZER_PIN = 13;

}  // namespace grudge_pins
