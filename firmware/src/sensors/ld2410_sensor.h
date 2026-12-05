#pragma once

#include <Arduino.h>
#include <HardwareSerial.h>
#include "proximity_sensor.h"

namespace grudge_hw {

/**
 * Non-blocking binary frame parser for HLK-LD2410C 24GHz mmWave Radar (256000 baud UART).
 * Syncs byte-by-byte to header F4 F3 F2 F1 and footer F8 F7 F6 F5 without delay().
 * Falls back smoothly to digital OUT pin if UART frame stream is absent.
 */
class Ld2410Sensor : public ProximitySensor {
 public:
  Ld2410Sensor(HardwareSerial& serial, int rxPin, int txPin, int outPin);

  void begin() override;
  void update(uint32_t nowMs) override;
  ProximityReading read() const override { return reading_; }
  const char* driverName() const override { return "HLK-LD2410C"; }

 private:
  void feedByte(uint8_t b, uint32_t nowMs);
  void parseFrame(uint32_t nowMs);

  HardwareSerial& serial_;
  int rxPin_;
  int txPin_;
  int outPin_;

  ProximityReading reading_;
  uint32_t lastFrameMs_ = 0;

  enum class ParseState : uint8_t {
    WAIT_HDR,
    WAIT_LEN_LO,
    WAIT_LEN_HI,
    WAIT_PAYLOAD,
    WAIT_FTR
  };
  ParseState state_ = ParseState::WAIT_HDR;
  uint8_t hdrMatch_ = 0;
  uint8_t ftrMatch_ = 0;
  uint16_t expectedLen_ = 0;
  uint8_t payload_[64];
  uint16_t payloadIdx_ = 0;
};

}  // namespace grudge_hw
