#include "buzzer_driver.h"

namespace grudge_hw {

BuzzerDriver::BuzzerDriver(int pin, int ledcChannel) : pin_(pin), channel_(ledcChannel) {}

void BuzzerDriver::begin() {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcAttach(pin_, 2000, 8);
  ledcWriteTone(pin_, 0);
#else
  ledcSetup(channel_, 2000, 8);
  ledcAttachPin(pin_, channel_);
  ledcWriteTone(channel_, 0);
#endif
}

void BuzzerDriver::stop() {
  queue_.clear();
  playing_ = false;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcWriteTone(pin_, 0);
#else
  ledcWriteTone(channel_, 0);
#endif
}

void BuzzerDriver::playTone(grudge::BuzzerTone tone, uint32_t nowMs, bool muted) {
  if (muted || tone == grudge::BuzzerTone::NONE) {
    stop();
    return;
  }
  queue_.clear();
  switch (tone) {
    case grudge::BuzzerTone::CHIME:
      queue_ = {{1047, 70}, {1319, 90}};
      break;
    case grudge::BuzzerTone::BLIP:
      queue_ = {{1175, 80}, {0, 40}, {1175, 80}};
      break;
    case grudge::BuzzerTone::WARN:
      queue_ = {{880, 120}, {0, 40}, {659, 160}};
      break;
    case grudge::BuzzerTone::ALARM:
      queue_ = {{1568, 90}, {0, 35}, {1568, 90}, {0, 35}, {1568, 120}};
      break;
    case grudge::BuzzerTone::FLATLINE:
      queue_ = {{440, 420}};
      break;
    case grudge::BuzzerTone::NONE:
      break;
  }
  idx_ = 0;
  stepStartMs_ = nowMs;
  playing_ = !queue_.empty();
  if (playing_) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
    ledcWriteTone(pin_, queue_[0].freqHz);
#else
    ledcWriteTone(channel_, queue_[0].freqHz);
#endif
  }
}

void BuzzerDriver::update(uint32_t nowMs) {
  if (!playing_ || idx_ >= queue_.size()) return;
  if ((nowMs - stepStartMs_) >= queue_[idx_].durMs) {
    ++idx_;
    if (idx_ >= queue_.size()) {
      stop();
    } else {
      stepStartMs_ = nowMs;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
      ledcWriteTone(pin_, queue_[idx_].freqHz);
#else
      ledcWriteTone(channel_, queue_[idx_].freqHz);
#endif
    }
  }
}

}  // namespace grudge_hw
