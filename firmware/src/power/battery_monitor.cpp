#include "battery_monitor.h"

namespace grudge_hw {

BatteryMonitor::BatteryMonitor(int adcPin) : adcPin_(adcPin) {}

void BatteryMonitor::begin() {
  pinMode(adcPin_, INPUT);
#if defined(ESP32)
  analogReadResolution(12);
  analogSetPinAttenuation(adcPin_, ADC_11db);
#endif
}

uint8_t BatteryMonitor::estimatePercent(uint16_t mv) {
  if (mv >= 4180) return 100;
  if (mv <= 3350) return 0;
  if (mv >= 3950) {
    return static_cast<uint8_t>(75 + ((mv - 3950) * 25) / (4180 - 3950));
  }
  if (mv >= 3700) {
    return static_cast<uint8_t>(25 + ((mv - 3700) * 50) / (3950 - 3700));
  }
  return static_cast<uint8_t>(((mv - 3350) * 25) / (3700 - 3350));
}

BatteryStatus BatteryMonitor::read() const {
  uint32_t sumMv = 0;
  for (int i = 0; i < 8; ++i) {
    sumMv += analogReadMilliVolts(adcPin_);
  }
  // Multiply by 2 for the 220k / 220k resistive divider
  uint16_t vbatMv = static_cast<uint16_t>((sumMv / 8U) * 2U);
  BatteryStatus st;
  st.voltageMv = vbatMv;
  st.percent = estimatePercent(vbatMv);
  st.criticalLow = (vbatMv > 500U) && (vbatMv < kCriticalMv);
  return st;
}

}  // namespace grudge_hw
