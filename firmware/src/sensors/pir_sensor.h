#pragma once

#include <Arduino.h>
#include "proximity_sensor.h"

namespace grudge_hw {

/**
 * Low-power AM312 PIR sensor driver for the Wireless Battery Edition.
 * Reports a deterministic nominal distance (60 cm) when triggered so the core
 * RuleEngine dwell/cooldown pipeline operates identically.
 */
class PirSensor : public ProximitySensor {
 public:
  explicit PirSensor(int dataPin, uint16_t nominalDistanceCm = 60);

  void begin() override;
  void update(uint32_t nowMs) override;
  ProximityReading read() const override { return reading_; }
  const char* driverName() const override { return "AM312-PIR"; }

  static bool wokeFromMotion();
  static void releaseSleepHolds(int servoPwrPin);
  static void enterDeepSleepUntilMotion(int rtcPin, int servoPwrPin = -1);

 private:
  int dataPin_;
  uint16_t nominalDistanceCm_;
  ProximityReading reading_;
  uint32_t lastEdgeMs_ = 0;
  bool lastRaw_ = false;
};

}  // namespace grudge_hw
