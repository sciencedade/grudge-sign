#include "ld2410_sensor.h"

namespace grudge_hw {

namespace {
constexpr uint8_t kHeader[4] = {0xF4, 0xF3, 0xF2, 0xF1};
constexpr uint8_t kFooter[4] = {0xF8, 0xF7, 0xF6, 0xF5};
}  // namespace

Ld2410Sensor::Ld2410Sensor(HardwareSerial& serial, int rxPin, int txPin, int outPin)
    : serial_(serial), rxPin_(rxPin), txPin_(txPin), outPin_(outPin) {}

void Ld2410Sensor::begin() {
  pinMode(outPin_, INPUT);
  serial_.begin(256000, SERIAL_8N1, rxPin_, txPin_);
  lastFrameMs_ = millis();
}

void Ld2410Sensor::update(uint32_t nowMs) {
  reading_.frameUpdated = false;
  int budget = 128;
  while (serial_.available() > 0 && budget-- > 0) {
    feedByte(static_cast<uint8_t>(serial_.read()), nowMs);
  }

  // Fallback to digital OUT if UART frames haven't arrived within 1500 ms
  if ((nowMs - lastFrameMs_) > 1500U) {
    bool pinActive = (digitalRead(outPin_) == HIGH);
    reading_.present = pinActive;
    reading_.distanceCm = pinActive ? 75 : 300;
  }
}

void Ld2410Sensor::feedByte(uint8_t b, uint32_t nowMs) {
  switch (state_) {
    case ParseState::WAIT_HDR:
      if (b == kHeader[hdrMatch_]) {
        ++hdrMatch_;
        if (hdrMatch_ == 4) {
          hdrMatch_ = 0;
          state_ = ParseState::WAIT_LEN_LO;
        }
      } else {
        hdrMatch_ = (b == kHeader[0]) ? 1 : 0;
      }
      break;

    case ParseState::WAIT_LEN_LO:
      expectedLen_ = b;
      state_ = ParseState::WAIT_LEN_HI;
      break;

    case ParseState::WAIT_LEN_HI:
      expectedLen_ |= (static_cast<uint16_t>(b) << 8);
      if (expectedLen_ < 10 || expectedLen_ > sizeof(payload_)) {
        state_ = ParseState::WAIT_HDR;
      } else {
        payloadIdx_ = 0;
        state_ = ParseState::WAIT_PAYLOAD;
      }
      break;

    case ParseState::WAIT_PAYLOAD:
      payload_[payloadIdx_++] = b;
      if (payloadIdx_ >= expectedLen_) {
        ftrMatch_ = 0;
        state_ = ParseState::WAIT_FTR;
      }
      break;

    case ParseState::WAIT_FTR:
      if (b == kFooter[ftrMatch_]) {
        ++ftrMatch_;
        if (ftrMatch_ == 4) {
          parseFrame(nowMs);
          state_ = ParseState::WAIT_HDR;
        }
      } else {
        state_ = ParseState::WAIT_HDR;
      }
      break;
  }
}

void Ld2410Sensor::parseFrame(uint32_t nowMs) {
  // Normal reporting frame: payload[0] == 0x02 (basic) or 0x01 (engineering), payload[1] == 0xAA
  if (expectedLen_ < 13) return;
  if (payload_[1] != 0xAA) return;

  uint8_t targetState = payload_[2];
  // 0x00=none, 0x01=moving, 0x02=stationary, 0x03=both
  bool present = (targetState != 0x00);
  uint16_t movingDist = static_cast<uint16_t>(payload_[3]) |
                        (static_cast<uint16_t>(payload_[4]) << 8);
  uint16_t staticDist = static_cast<uint16_t>(payload_[6]) |
                        (static_cast<uint16_t>(payload_[7]) << 8);
  uint16_t detDist = static_cast<uint16_t>(payload_[9]) |
                     (static_cast<uint16_t>(payload_[10]) << 8);

  uint16_t dist = detDist;
  if (dist == 0) {
    dist = (targetState & 0x01) ? movingDist : staticDist;
  }
  if (!present && dist == 0) {
    dist = 350;
  }

  reading_.present = present;
  reading_.distanceCm = dist;
  reading_.frameUpdated = true;
  lastFrameMs_ = nowMs;
}

}  // namespace grudge_hw
