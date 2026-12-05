#pragma once

#include <Arduino.h>
#include "servo_choreo.h"

namespace grudge_hw {

/**
 * Native ESP32 LEDC 50Hz hardware PWM driver + MOSFET power gate for MG90S servo.
 * Uses 14-bit LEDC resolution (16384 ticks / 20ms -> 500..2500 us pulse width)
 * with zero external servo library dependencies and full Arduino-ESP32 2.x/3.x support.
 */
class ServoDriver {
 public:
  ServoDriver(int pwmPin, int pwrEnablePin, int ledcChannel = 2);

  void begin(grudge::ServoChoreo& choreo);
  void update(grudge::ServoChoreo& choreo, uint32_t nowMs);
  void emergencyStop(grudge::ServoChoreo& choreo);

 private:
  void attachPwm();
  void detachPwm();
  void writeDegrees(int deg);

  int pwmPin_;
  int pwrEnablePin_;
  int channel_;
  bool attached_ = false;
  bool lastPowerState_ = false;
};

}  // namespace grudge_hw
