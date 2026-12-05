#include "servo_driver.h"

namespace grudge_hw {

namespace {
constexpr uint32_t kServoFreqHz = 50;
constexpr uint8_t kServoResBits = 14;  // 16384 counts per 20,000 us
constexpr uint32_t kMinPulseUs = 500;
constexpr uint32_t kMaxPulseUs = 2500;
}  // namespace

ServoDriver::ServoDriver(int pwmPin, int pwrEnablePin, int ledcChannel)
    : pwmPin_(pwmPin), pwrEnablePin_(pwrEnablePin), channel_(ledcChannel) {}

void ServoDriver::begin(grudge::ServoChoreo& choreo) {
  pinMode(pwrEnablePin_, OUTPUT);
  digitalWrite(pwrEnablePin_, LOW);
  pinMode(pwmPin_, OUTPUT);
  digitalWrite(pwmPin_, LOW);
  lastPowerState_ = false;
  (void)choreo;
}

void ServoDriver::attachPwm() {
  if (attached_) return;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcAttach(pwmPin_, kServoFreqHz, kServoResBits);
#else
  ledcSetup(channel_, kServoFreqHz, kServoResBits);
  ledcAttachPin(pwmPin_, channel_);
#endif
  attached_ = true;
}

void ServoDriver::detachPwm() {
  if (!attached_) return;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcWrite(pwmPin_, 0);
  ledcDetach(pwmPin_);
#else
  ledcWrite(channel_, 0);
  ledcDetachPin(pwmPin_);
#endif
  pinMode(pwmPin_, OUTPUT);
  digitalWrite(pwmPin_, LOW);
  attached_ = false;
}

void ServoDriver::writeDegrees(int deg) {
  if (!attached_) return;
  if (deg < 0) deg = 0;
  if (deg > 180) deg = 180;
  uint32_t pulseUs = kMinPulseUs + (static_cast<uint32_t>(deg) * (kMaxPulseUs - kMinPulseUs)) / 180U;
  uint32_t duty = (pulseUs * (1U << kServoResBits)) / 20000U;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcWrite(pwmPin_, duty);
#else
  ledcWrite(channel_, duty);
#endif
}

void ServoDriver::update(grudge::ServoChoreo& choreo, uint32_t nowMs) {
  bool changed = choreo.update(nowMs);
  bool pwr = choreo.isPowerEnabled();

  if (pwr && !lastPowerState_) {
    attachPwm();
    digitalWrite(pwrEnablePin_, HIGH);
    lastPowerState_ = true;
  }

  if (changed && pwr && attached_) {
    int deg = static_cast<int>(choreo.physicalOutputDeg() + 0.5f);
    writeDegrees(deg);
  }

  if (!pwr && lastPowerState_) {
    detachPwm();
    digitalWrite(pwrEnablePin_, LOW);
    lastPowerState_ = false;
  }
}

void ServoDriver::emergencyStop(grudge::ServoChoreo& choreo) {
  choreo.emergencyStop();
  detachPwm();
  digitalWrite(pwrEnablePin_, LOW);
  lastPowerState_ = false;
}

}  // namespace grudge_hw
