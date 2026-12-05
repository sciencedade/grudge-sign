#pragma once

#include <cstdint>
#include <vector>
#include "types.h"

namespace grudge {

struct MotionKeyframe {
  float targetDeg = 0.0f;
  uint32_t durationMs = 300;
};

/**
 * Non-blocking keyframe servo choreography planner.
 * Strictly clamps physical servo output to [0, 180] degrees and automatically
 * cuts MOSFET power after an idle settle delay to prevent buzz/brownout.
 */
class ServoChoreo {
 public:
  static constexpr uint32_t kPowerHoldAfterMoveMs = 400;

  void setTrimDeg(int8_t trimDeg);
  int8_t trimDeg() const { return trimDeg_; }

  void playOpen(ServoTemper temper, uint32_t nowMs);
  void playClose(ServoTemper temper, uint32_t nowMs);
  void emergencyStop();

  // Returns true if PWM output should be updated this tick
  bool update(uint32_t nowMs);

  float currentDeg() const { return currentDeg_; }
  float physicalOutputDeg() const;
  bool isMoving() const { return moving_; }
  bool isPowerEnabled() const { return powerEnabled_; }
  bool isOpenPose() const { return targetOpen_; }

 private:
  void startSequence(const std::vector<MotionKeyframe>& seq, uint32_t nowMs);
  static float clampDeg(float deg);

  std::vector<MotionKeyframe> queue_;
  size_t stepIndex_ = 0;
  uint32_t stepStartMs_ = 0;
  float stepStartDeg_ = 0.0f;
  float currentDeg_ = 0.0f;
  uint32_t lastMoveDoneMs_ = 0;
  int8_t trimDeg_ = 0;
  bool moving_ = false;
  bool powerEnabled_ = false;
  bool targetOpen_ = false;
  bool estopped_ = false;
};

}  // namespace grudge
