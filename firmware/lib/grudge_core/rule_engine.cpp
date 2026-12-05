#include "rule_engine.h"
#include <algorithm>

namespace grudge {

RuleEngine::RuleEngine() = default;

void RuleEngine::setConfig(const RuleConfig& cfg) {
  config_ = cfg;
  // Ensure sane bounds
  if (config_.triggerDistanceCm < 15) config_.triggerDistanceCm = 15;
  if (config_.triggerDistanceCm > 400) config_.triggerDistanceCm = 400;
  if (config_.cooldownMs < 500) config_.cooldownMs = 500;
  if (config_.servoTrimDeg < -15) config_.servoTrimDeg = -15;
  if (config_.servoTrimDeg > 15) config_.servoTrimDeg = 15;
  if (config_.fullRefreshInterval == 0) config_.fullRefreshInterval = 6;
}

void RuleEngine::setOwnerState(SignState state) {
  ownerState_ = state;
}

SignState RuleEngine::cycleOwnerState() {
  uint8_t next = (static_cast<uint8_t>(ownerState_) + 1) % 4;
  ownerState_ = static_cast<SignState>(next);
  return ownerState_;
}

void RuleEngine::setRestingPose(RestingPose pose) {
  config_.restingPose = pose;
}

RestingPose RuleEngine::toggleRestingPose() {
  config_.restingPose = (config_.restingPose == RestingPose::AMBUSH)
                            ? RestingPose::ALWAYS_OPEN
                            : RestingPose::AMBUSH;
  return config_.restingPose;
}

void RuleEngine::forgive() {
  grudgeCount_ = 0;
  triggeredThisVisit_ = false;
  hasEverTriggered_ = false;
}

void RuleEngine::setGrudgeCount(uint16_t count) {
  grudgeCount_ = count;
}

int32_t RuleEngine::computeLocalDay(int64_t epochSec) const {
  int64_t localSec = epochSec + static_cast<int64_t>(tzOffsetMin_) * 60LL;
  if (localSec >= 0) {
    return static_cast<int32_t>(localSec / 86400LL);
  }
  return static_cast<int32_t>((localSec - 86399LL) / 86400LL);
}

void RuleEngine::syncTime(int64_t epochSec, int16_t tzOffsetMin, uint32_t nowMs) {
  syncEpochSec_ = epochSec;
  syncUptimeMs_ = nowMs;
  tzOffsetMin_ = tzOffsetMin;
  int32_t day = computeLocalDay(epochSec);
  if (timeSynced_ && lastKnownDay_ >= 0 && day != lastKnownDay_) {
    grudgeCount_ = 0;
  }
  lastKnownDay_ = day;
  timeSynced_ = true;
}

int64_t RuleEngine::currentEpochSec(uint32_t nowMs) const {
  if (!timeSynced_) return 0;
  uint32_t elapsedSec = (nowMs - syncUptimeMs_) / 1000U;
  return syncEpochSec_ + static_cast<int64_t>(elapsedSec);
}

int32_t RuleEngine::currentLocalDay() const {
  return lastKnownDay_;
}

void RuleEngine::checkDayRollover(uint32_t nowMs) {
  if (!timeSynced_) return;
  int64_t epoch = currentEpochSec(nowMs);
  int32_t day = computeLocalDay(epoch);
  if (lastKnownDay_ >= 0 && day != lastKnownDay_) {
    lastKnownDay_ = day;
    grudgeCount_ = 0;
  }
}

SignState RuleEngine::effectiveState() const {
  if (config_.mode == RuleMode::AUTO_ESCALATE) {
    uint8_t tier = currentTier();
    switch (tier) {
      case 0: return SignState::PETTABLE;
      case 1: return SignState::BUSY;
      case 2: return SignState::DO_NOT_DISTURB;
      default: return SignState::DEAD;
    }
  }
  if (config_.autoDeadEnabled && grudgeCount_ >= config_.autoDeadThreshold) {
    return SignState::DEAD;
  }
  return ownerState_;
}

uint8_t RuleEngine::currentTier() const {
  uint8_t tier = 0;
  for (uint8_t i = 0; i < 4; ++i) {
    if (grudgeCount_ >= config_.tiers[i].minGrudgeCount) {
      tier = i;
    }
  }
  return tier;
}

std::string RuleEngine::activeSlotId() const {
  SignState st = effectiveState();
  uint8_t tier = currentTier();
  return std::string(stateToString(st)) + "_" + std::to_string(tier);
}

float RuleEngine::dwellProgress(uint32_t nowMs) const {
  if (!inZone_ || triggeredThisVisit_) return triggeredThisVisit_ ? 1.0f : 0.0f;
  if (config_.dwellMs == 0) return 1.0f;
  uint32_t elapsed = nowMs - zoneEnteredMs_;
  float p = static_cast<float>(elapsed) / static_cast<float>(config_.dwellMs);
  return std::min(1.0f, std::max(0.0f, p));
}

void RuleEngine::notifyPlaqueState(bool open) {
  plaqueOpen_ = open;
}

void RuleEngine::recordDisturbance(uint32_t nowMs, uint16_t distanceCm) {
  DisturbanceSample sample;
  sample.uptimeMs = nowMs;
  sample.epochSec = currentEpochSec(nowMs);
  sample.distanceCm = distanceCm;
  sample.grudgeAfter = grudgeCount_;
  sample.effectiveState = effectiveState();
  history_[historyHead_] = sample;
  historyHead_ = (historyHead_ + 1) % kMaxHistory;
  if (historyCount_ < kMaxHistory) {
    ++historyCount_;
  }
}

const DisturbanceSample& RuleEngine::historyAt(int idx) const {
  int start = (historyHead_ - historyCount_ + kMaxHistory) % kMaxHistory;
  int realIdx = (start + idx) % kMaxHistory;
  return history_[realIdx];
}

EngineOutput RuleEngine::update(uint32_t nowMs, bool rawPresent, uint16_t distanceCm) {
  EngineOutput out;
  uint16_t prevGrudge = grudgeCount_;
  SignState prevEff = effectiveState();
  uint8_t prevTier = currentTier();

  checkDayRollover(nowMs);
  if (prevGrudge != grudgeCount_) {
    out.midnightRolledOver = true;
    out.shouldRefreshCard = true;
  }

  const bool withinRange = rawPresent && (distanceCm > 0 && distanceCm <= config_.triggerDistanceCm);

  if (withinRange) {
    if (!inZone_) {
      inZone_ = true;
      zoneEnteredMs_ = nowMs;
      triggeredThisVisit_ = false;
    }

    const bool dwellSatisfied = (nowMs - zoneEnteredMs_) >= config_.dwellMs;
    const bool cooldownClear =
        !hasEverTriggered_ || (nowMs - lastTriggerMs_) >= config_.cooldownMs;

    if (!triggeredThisVisit_ && dwellSatisfied && cooldownClear) {
      triggeredThisVisit_ = true;
      hasEverTriggered_ = true;
      lastTriggerMs_ = nowMs;
      lastLingerPenaltyMs_ = nowMs;
      ++grudgeCount_;
      out.grudgeIncremented = true;
      recordDisturbance(nowMs, distanceCm);
    } else if (triggeredThisVisit_ && config_.lingerPenaltyMs > 0 &&
               (nowMs - lastLingerPenaltyMs_) >= config_.lingerPenaltyMs) {
      lastLingerPenaltyMs_ = nowMs;
      ++grudgeCount_;
      out.grudgeIncremented = true;
      recordDisturbance(nowMs, distanceCm);
    }
  } else {
    if (inZone_) {
      inZone_ = false;
      lastZoneExitMs_ = nowMs;
      triggeredThisVisit_ = false;
    }
  }

  SignState newEff = effectiveState();
  uint8_t newTier = currentTier();
  out.effectiveState = newEff;
  out.grudgeTier = newTier;

  ServoTemper tierTemper = config_.tiers[newTier].temper;
  BuzzerTone tierTone = config_.tiers[newTier].tone;
  if (newEff == SignState::DEAD) {
    tierTemper = ServoTemper::FLOP_DEAD;
    tierTone = BuzzerTone::FLATLINE;
  }

  if (out.grudgeIncremented) {
    out.temperToPlay = tierTemper;
    out.toneToPlay = tierTone;
    out.shouldPlayTone = !config_.muted && (tierTone != BuzzerTone::NONE);
    out.shouldRefreshCard = true;
    if (!plaqueOpen_) {
      out.shouldOpenPlaque = true;
    } else if (config_.restingPose == RestingPose::ALWAYS_OPEN) {
      // Re-trigger temper wiggle even when already open
      out.shouldOpenPlaque = true;
    }
  } else if (newEff != prevEff || newTier != prevTier) {
    out.shouldRefreshCard = true;
  }

  // Handle Ambush auto-close after visitor leaves
  if (config_.restingPose == RestingPose::AMBUSH) {
    if (!inZone_ && plaqueOpen_ &&
        (nowMs - lastZoneExitMs_) >= config_.closeDelayMs) {
      out.shouldClosePlaque = true;
    }
  } else {
    // ALWAYS_OPEN mode: keep plaque open
    if (!plaqueOpen_) {
      out.shouldOpenPlaque = true;
    }
  }

  return out;
}

}  // namespace grudge
