#pragma once

#include <Arduino.h>

namespace grudge_hw {

struct BatteryStatus {
  uint16_t voltageMv = 4200;
  uint8_t percent = 100;
  bool criticalLow = false;
};

/**
 * Samples LiPo voltage through a symmetric 2x 220 kOhm resistor divider
 * connected to ADC1 (GPIO1 on ESP32-S3) and protects against brownout flips.
 */
class BatteryMonitor {
 public:
  static constexpr uint16_t kCriticalMv = 3350;

  explicit BatteryMonitor(int adcPin);

  void begin();
  BatteryStatus read() const;
  static uint8_t estimatePercent(uint16_t mv);

 private:
  int adcPin_;
};

}  // namespace grudge_hw
