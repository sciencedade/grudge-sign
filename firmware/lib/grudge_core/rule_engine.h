#pragma once

#include <cstdint>
#include <string>
#include "types.h"

namespace grudge {

struct EngineOutput {
  bool grudgeIncremented = false;
  bool shouldOpenPlaque = false;
  bool shouldClosePlaque = false;
  bool shouldRefreshCard = false;
  bool shouldPlayTone = false;
  bool midnightRolledOver = false;
  ServoTemper temperToPlay = ServoTemper::GENTLE;
  BuzzerTone toneToPlay = BuzzerTone::NONE;
  SignState effectiveState = SignState::BUSY;
  uint8_t grudgeTier = 0;
};

struct DisturbanceSample {
  uint32_t uptimeMs = 0;
  int64_t epochSec = 0;
  uint16_t distanceCm = 0;
  uint16_t grudgeAfter = 0;
  SignState effectiveState = SignState::BUSY;
};

/**
 * Pure deterministic Grudge & Presence Rule Engine.
 * Handles dwell filtering, cooldown gating, lingering penalty, daily rollover,
 * and MATRIX vs AUTO_ESCALATE state/tier resolution.
 */
class RuleEngine {
 public:
  static constexpr int kMaxHistory = 32;

  RuleEngine();

  void setConfig(const RuleConfig& cfg);
  const RuleConfig& config() const { return config_; }

  void setOwnerState(SignState state);
  SignState ownerState() const { return ownerState_; }
  SignState cycleOwnerState();

  void setRestingPose(RestingPose pose);
  RestingPose toggleRestingPose();

  void forgive();
  void setGrudgeCount(uint16_t count);
  uint16_t grudgeCount() const { return grudgeCount_; }

  // Sync wall clock for daily midnight rollover (tzOffsetMin e.g. +480 for UTC+8)
  void syncTime(int64_t epochSec, int16_t tzOffsetMin, uint32_t nowMs);
  int32_t currentLocalDay() const;
  int64_t currentEpochSec(uint32_t nowMs) const;

  // Evaluate sensor state on each loop tick
  EngineOutput update(uint32_t nowMs, bool rawPresent, uint16_t distanceCm);

  // Explicit manual plaque open/close toggle
  void notifyPlaqueState(bool open);
  bool isPlaqueOpen() const { return plaqueOpen_; }

  SignState effectiveState() const;
  uint8_t currentTier() const;
  float dwellProgress(uint32_t nowMs) const;
  std::string activeSlotId() const;

  int historyCount() const { return historyCount_; }
  const DisturbanceSample& historyAt(int idx) const;

 private:
  void recordDisturbance(uint32_t nowMs, uint16_t distanceCm);
  void checkDayRollover(uint32_t nowMs);
  int32_t computeLocalDay(int64_t epochSec) const;

  RuleConfig config_;
  SignState ownerState_ = SignState::BUSY;
  uint16_t grudgeCount_ = 0;
  bool plaqueOpen_ = false;

  bool inZone_ = false;
  uint32_t zoneEnteredMs_ = 0;
  uint32_t lastTriggerMs_ = 0;
  uint32_t lastLingerPenaltyMs_ = 0;
  uint32_t lastZoneExitMs_ = 0;
  bool hasEverTriggered_ = false;
  bool triggeredThisVisit_ = false;

  bool timeSynced_ = false;
  int64_t syncEpochSec_ = 0;
  uint32_t syncUptimeMs_ = 0;
  int16_t tzOffsetMin_ = 0;
  int32_t lastKnownDay_ = -1;

  DisturbanceSample history_[kMaxHistory];
  int historyHead_ = 0;
  int historyCount_ = 0;
};

}  // namespace grudge
