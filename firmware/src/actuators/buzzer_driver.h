#pragma once

#include <Arduino.h>
#include <vector>
#include "types.h"

namespace grudge_hw {

/**
 * Non-blocking passive piezo buzzer sequencer using ESP32 LEDC PWM.
 */
class BuzzerDriver {
 public:
  explicit BuzzerDriver(int pin, int ledcChannel = 4);

  void begin();
  void playTone(grudge::BuzzerTone tone, uint32_t nowMs, bool muted);
  void stop();
  void update(uint32_t nowMs);

 private:
  struct Note {
    uint16_t freqHz;
    uint16_t durMs;
  };

  int pin_;
  int channel_;
  std::vector<Note> queue_;
  size_t idx_ = 0;
  uint32_t stepStartMs_ = 0;
  bool playing_ = false;
};

}  // namespace grudge_hw
