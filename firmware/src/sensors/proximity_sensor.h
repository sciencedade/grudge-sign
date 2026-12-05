#pragma once

#include <cstdint>

namespace grudge_hw {

struct ProximityReading {
  bool present = false;
  uint16_t distanceCm = 0;
  bool frameUpdated = false;
};

/**
 * Hardware sensor abstraction separating presence detection from the core RuleEngine.
 * Implemented by Ld2410Sensor (standard USB-C mmWave radar) and PirSensor (optional battery mod).
 */
class ProximitySensor {
 public:
  virtual ~ProximitySensor() = default;
  virtual void begin() = 0;
  virtual void update(uint32_t nowMs) = 0;
  virtual ProximityReading read() const = 0;
  virtual const char* driverName() const = 0;
};

}  // namespace grudge_hw
