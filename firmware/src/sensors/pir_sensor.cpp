#include "pir_sensor.h"
#if defined(ESP32)
#include <esp_sleep.h>
#endif

namespace grudge_hw {

PirSensor::PirSensor(int dataPin, uint16_t nominalDistanceCm)
    : dataPin_(dataPin), nominalDistanceCm_(nominalDistanceCm) {}

void PirSensor::begin() {
  pinMode(dataPin_, INPUT);
  lastRaw_ = (digitalRead(dataPin_) == HIGH);
  reading_.present = lastRaw_;
  reading_.distanceCm = lastRaw_ ? nominalDistanceCm_ : 350;
}

void PirSensor::update(uint32_t nowMs) {
  reading_.frameUpdated = false;
  bool raw = (digitalRead(dataPin_) == HIGH);
  if (raw != lastRaw_ && (nowMs - lastEdgeMs_) >= 80U) {
    lastRaw_ = raw;
    lastEdgeMs_ = nowMs;
    reading_.present = raw;
    reading_.distanceCm = raw ? nominalDistanceCm_ : 350;
    reading_.frameUpdated = true;
  }
}

void PirSensor::enterDeepSleepUntilMotion(int rtcPin) {
#if defined(ESP32)
  esp_sleep_enable_ext0_wakeup(static_cast<gpio_num_t>(rtcPin), 1);
  esp_deep_sleep_start();
#else
  (void)rtcPin;
#endif
}

}  // namespace grudge_hw
