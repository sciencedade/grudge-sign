#pragma once

#include <Arduino.h>
#include <cstdint>

namespace grudge_hw {

enum class ButtonEvent : uint8_t {
  NONE = 0,
  SHORT_PRESS = 1,
  LONG_PRESS = 2
};

/**
 * Non-blocking debounced tactile button handler (active LOW with INPUT_PULLUP).
 */
class ButtonHandler {
 public:
  explicit ButtonHandler(int pin, uint32_t longPressMs = 900);

  void begin();
  ButtonEvent update(uint32_t nowMs);

 private:
  int pin_;
  uint32_t longPressMs_;
  bool stableState_ = true;
  bool lastRaw_ = true;
  uint32_t lastEdgeMs_ = 0;
  uint32_t pressedAtMs_ = 0;
  bool longFired_ = false;
};

}  // namespace grudge_hw
