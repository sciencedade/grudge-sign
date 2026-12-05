#include "button_handler.h"

namespace grudge_hw {

ButtonHandler::ButtonHandler(int pin, uint32_t longPressMs)
    : pin_(pin), longPressMs_(longPressMs) {}

void ButtonHandler::begin() {
  pinMode(pin_, INPUT_PULLUP);
  bool raw = (digitalRead(pin_) == HIGH);
  stableState_ = raw;
  lastRaw_ = raw;
}

ButtonEvent ButtonHandler::update(uint32_t nowMs) {
  bool raw = (digitalRead(pin_) == HIGH);
  if (raw != lastRaw_) {
    lastRaw_ = raw;
    lastEdgeMs_ = nowMs;
  }

  if ((nowMs - lastEdgeMs_) >= 30U && raw != stableState_) {
    stableState_ = raw;
    if (!stableState_) {
      // Pressed (active LOW)
      pressedAtMs_ = nowMs;
      longFired_ = false;
    } else {
      // Released
      if (!longFired_) {
        return ButtonEvent::SHORT_PRESS;
      }
    }
  }

  if (!stableState_ && !longFired_ && (nowMs - pressedAtMs_) >= longPressMs_) {
    longFired_ = true;
    return ButtonEvent::LONG_PRESS;
  }

  return ButtonEvent::NONE;
}

}  // namespace grudge_hw
