#pragma once

#include <cstdint>
#include <string>

namespace grudge {

enum class SignState : uint8_t {
  PETTABLE = 0,       // 可撸
  BUSY = 1,           // 在忙
  DO_NOT_DISTURB = 2, // 别烦
  DEAD = 3            // 已死
};

enum class RuleMode : uint8_t {
  MATRIX = 0,        // Owner selects base state; grudge escalates tier/temper
  AUTO_ESCALATE = 1  // Starts PETTABLE and escalates state with daily grudge count
};

enum class RestingPose : uint8_t {
  AMBUSH = 0,      // Closed (0 deg) when idle, flips 180 deg on approach
  ALWAYS_OPEN = 1  // Open (180 deg) continuously
};

enum class ServoTemper : uint8_t {
  GENTLE = 0,
  BRISK = 1,
  SLAM = 2,
  JITTER = 3,
  PEEK = 4,
  FLOP_DEAD = 5
};

enum class BuzzerTone : uint8_t {
  NONE = 0,
  CHIME = 1,
  BLIP = 2,
  WARN = 3,
  ALARM = 4,
  FLATLINE = 5
};

struct TierRule {
  uint8_t minGrudgeCount = 0;
  ServoTemper temper = ServoTemper::GENTLE;
  BuzzerTone tone = BuzzerTone::NONE;
};

struct RuleConfig {
  RuleMode mode = RuleMode::MATRIX;
  RestingPose restingPose = RestingPose::AMBUSH;
  uint16_t triggerDistanceCm = 120;
  uint32_t dwellMs = 1500;
  uint32_t cooldownMs = 8000;
  uint32_t lingerPenaltyMs = 10000;
  uint32_t closeDelayMs = 4000;
  uint8_t autoDeadThreshold = 10;
  bool autoDeadEnabled = true;
  bool muted = false;
  int8_t servoTrimDeg = 0;
  uint8_t fullRefreshInterval = 6;
  TierRule tiers[4] = {
      {0, ServoTemper::GENTLE, BuzzerTone::CHIME},
      {2, ServoTemper::BRISK, BuzzerTone::BLIP},
      {4, ServoTemper::SLAM, BuzzerTone::WARN},
      {7, ServoTemper::JITTER, BuzzerTone::ALARM},
  };
};

inline const char* stateToString(SignState s) {
  switch (s) {
    case SignState::PETTABLE: return "PETTABLE";
    case SignState::BUSY: return "BUSY";
    case SignState::DO_NOT_DISTURB: return "DO_NOT_DISTURB";
    case SignState::DEAD: return "DEAD";
  }
  return "BUSY";
}

inline bool parseState(const std::string& str, SignState& out) {
  if (str == "PETTABLE") { out = SignState::PETTABLE; return true; }
  if (str == "BUSY") { out = SignState::BUSY; return true; }
  if (str == "DO_NOT_DISTURB") { out = SignState::DO_NOT_DISTURB; return true; }
  if (str == "DEAD") { out = SignState::DEAD; return true; }
  return false;
}

inline const char* temperToString(ServoTemper t) {
  switch (t) {
    case ServoTemper::GENTLE: return "GENTLE";
    case ServoTemper::BRISK: return "BRISK";
    case ServoTemper::SLAM: return "SLAM";
    case ServoTemper::JITTER: return "JITTER";
    case ServoTemper::PEEK: return "PEEK";
    case ServoTemper::FLOP_DEAD: return "FLOP_DEAD";
  }
  return "GENTLE";
}

inline bool parseTemper(const std::string& str, ServoTemper& out) {
  if (str == "GENTLE") { out = ServoTemper::GENTLE; return true; }
  if (str == "BRISK") { out = ServoTemper::BRISK; return true; }
  if (str == "SLAM") { out = ServoTemper::SLAM; return true; }
  if (str == "JITTER") { out = ServoTemper::JITTER; return true; }
  if (str == "PEEK") { out = ServoTemper::PEEK; return true; }
  if (str == "FLOP_DEAD") { out = ServoTemper::FLOP_DEAD; return true; }
  return false;
}

inline const char* toneToString(BuzzerTone t) {
  switch (t) {
    case BuzzerTone::NONE: return "NONE";
    case BuzzerTone::CHIME: return "CHIME";
    case BuzzerTone::BLIP: return "BLIP";
    case BuzzerTone::WARN: return "WARN";
    case BuzzerTone::ALARM: return "ALARM";
    case BuzzerTone::FLATLINE: return "FLATLINE";
  }
  return "NONE";
}

inline bool parseTone(const std::string& str, BuzzerTone& out) {
  if (str == "NONE") { out = BuzzerTone::NONE; return true; }
  if (str == "CHIME") { out = BuzzerTone::CHIME; return true; }
  if (str == "BLIP") { out = BuzzerTone::BLIP; return true; }
  if (str == "WARN") { out = BuzzerTone::WARN; return true; }
  if (str == "ALARM") { out = BuzzerTone::ALARM; return true; }
  if (str == "FLATLINE") { out = BuzzerTone::FLATLINE; return true; }
  return false;
}

inline const char* modeToString(RuleMode m) {
  return m == RuleMode::AUTO_ESCALATE ? "AUTO_ESCALATE" : "MATRIX";
}

inline const char* poseToString(RestingPose p) {
  return p == RestingPose::ALWAYS_OPEN ? "ALWAYS_OPEN" : "AMBUSH";
}

}  // namespace grudge
