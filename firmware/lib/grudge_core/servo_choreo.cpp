#include "servo_choreo.h"
#include <algorithm>
#include <cmath>

namespace grudge {

float ServoChoreo::clampDeg(float deg) {
  if (std::isnan(deg) || std::isinf(deg)) return 0.0f;
  return std::min(180.0f, std::max(0.0f, deg));
}

void ServoChoreo::setTrimDeg(int8_t trimDeg) {
  if (trimDeg < -15) trimDeg = -15;
  if (trimDeg > 15) trimDeg = 15;
  trimDeg_ = trimDeg;
}

float ServoChoreo::physicalOutputDeg() const {
  return clampDeg(currentDeg_ + static_cast<float>(trimDeg_));
}

void ServoChoreo::startSequence(const std::vector<MotionKeyframe>& seq, uint32_t nowMs) {
  estopped_ = false;
  queue_ = seq;
  stepIndex_ = 0;
  stepStartMs_ = nowMs;
  stepStartDeg_ = currentDeg_;
  moving_ = !queue_.empty();
  if (moving_) {
    powerEnabled_ = true;
  }
}

void ServoChoreo::playOpen(ServoTemper temper, uint32_t nowMs) {
  targetOpen_ = true;
  std::vector<MotionKeyframe> seq;
  switch (temper) {
    case ServoTemper::GENTLE:
      seq = {{180.0f, 700}};
      break;
    case ServoTemper::BRISK:
      seq = {{180.0f, 320}};
      break;
    case ServoTemper::SLAM:
      seq = {{180.0f, 160}, {162.0f, 90}, {180.0f, 90}};
      break;
    case ServoTemper::JITTER:
      seq = {{180.0f, 180}, {166.0f, 70}, {180.0f, 70}, {168.0f, 70}, {180.0f, 70}};
      break;
    case ServoTemper::PEEK:
      seq = {{105.0f, 350}, {105.0f, 260}, {180.0f, 220}};
      break;
    case ServoTemper::FLOP_DEAD:
      seq = {{145.0f, 450}, {165.0f, 500}, {158.0f, 300}};
      break;
  }
  startSequence(seq, nowMs);
}

void ServoChoreo::playClose(ServoTemper temper, uint32_t nowMs) {
  targetOpen_ = false;
  uint32_t dur = 500;
  if (temper == ServoTemper::SLAM || temper == ServoTemper::JITTER) {
    dur = 220;
  } else if (temper == ServoTemper::GENTLE || temper == ServoTemper::FLOP_DEAD) {
    dur = 680;
  }
  startSequence({{0.0f, dur}}, nowMs);
}

void ServoChoreo::emergencyStop() {
  estopped_ = true;
  moving_ = false;
  powerEnabled_ = false;
  queue_.clear();
}

bool ServoChoreo::update(uint32_t nowMs) {
  if (estopped_) return false;

  if (moving_) {
    const MotionKeyframe& kf = queue_[stepIndex_];
    uint32_t elapsed = nowMs - stepStartMs_;
    if (kf.durationMs == 0 || elapsed >= kf.durationMs) {
      currentDeg_ = clampDeg(kf.targetDeg);
      ++stepIndex_;
      if (stepIndex_ >= queue_.size()) {
        moving_ = false;
        lastMoveDoneMs_ = nowMs;
      } else {
        stepStartMs_ = nowMs;
        stepStartDeg_ = currentDeg_;
      }
    } else {
      float t = static_cast<float>(elapsed) / static_cast<float>(kf.durationMs);
      // Smoothstep easing for natural servo motion
      float eased = t * t * (3.0f - 2.0f * t);
      currentDeg_ = clampDeg(stepStartDeg_ + (kf.targetDeg - stepStartDeg_) * eased);
    }
    return true;
  }

  if (powerEnabled_ && (nowMs - lastMoveDoneMs_) >= kPowerHoldAfterMoveMs) {
    powerEnabled_ = false;
  }
  return false;
}

}  // namespace grudge
