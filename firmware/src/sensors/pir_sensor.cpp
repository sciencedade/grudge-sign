#include "pir_sensor.h"
#if defined(ESP32)
#include <driver/gpio.h>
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

bool PirSensor::wokeFromMotion() {
#if defined(ESP32)
  return esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_EXT0;
#else
  return false;
#endif
}

void PirSensor::releaseSleepHolds(int servoPwrPin) {
#if defined(ESP32)
  if (servoPwrPin >= 0) {
    gpio_hold_dis(static_cast<gpio_num_t>(servoPwrPin));
  }
  gpio_deep_sleep_hold_dis();
#else
  (void)servoPwrPin;
#endif
}

void PirSensor::enterDeepSleepUntilMotion(int rtcPin, int servoPwrPin) {
#if defined(ESP32)
  if (servoPwrPin >= 0) {
    digitalWrite(servoPwrPin, LOW);
    gpio_hold_en(static_cast<gpio_num_t>(servoPwrPin));
    gpio_deep_sleep_hold_en();
  }
  esp_sleep_enable_ext0_wakeup(static_cast<gpio_num_t>(rtcPin), 1);
  esp_deep_sleep_start();
#else
  (void)rtcPin;
  (void)servoPwrPin;
#endif
}

}  // namespace grudge_hw
