#pragma once

#include <cstdint>
#include <functional>
#include <string>
#include <vector>
#include "bitmap_codec.h"
#include "rule_engine.h"
#include "servo_choreo.h"

namespace grudge {

struct UploadSession {
  bool active = false;
  std::string slot;
  size_t rawLen = 0;
  size_t rleLen = 0;
  std::string expectedCrc;
  bool showGrudgeBadge = true;
  uint32_t nextSeq = 0;
  std::vector<uint8_t> rleBuffer;
};

struct ProtocolCallbacks {
  std::function<void(const std::string& slot, const std::vector<uint8_t>& rleData,
                     bool showGrudgeBadge)>
      onCardCommitted;
  std::function<std::vector<std::string>()> onListCards;
  std::function<bool(const std::string& slot)> onDeleteCard;
  std::function<void()> onConfigChanged;
  std::function<void(bool open, ServoTemper temper)> onManualFlip;
  std::function<void()> onStateChanged;
  std::function<void(bool present, uint16_t distanceCm)> onSimApproach;
};

/**
 * Pure C++17 NDJSON serial protocol processor.
 * Incremental line framing, strict input validation, chunked bitmap reassembly,
 * and deterministic JSON response generation.
 */
class ProtocolHandler {
 public:
  static constexpr size_t kMaxLineLen = 2048;

  ProtocolHandler(RuleEngine& engine, ServoChoreo& servo, ProtocolCallbacks callbacks = {});

  // Feed incoming serial bytes; returns zero or more NDJSON response lines (with trailing \n)
  std::vector<std::string> feedBytes(const uint8_t* data, size_t len, uint32_t nowMs);
  std::string processLine(const std::string& line, uint32_t nowMs);

  std::string formatTelemetryEvent(uint32_t nowMs, bool present, uint16_t distanceCm) const;
  std::string formatGrudgeEvent(uint32_t nowMs, const EngineOutput& eo) const;

 private:
  std::string makeOk(const std::string& idJson, const std::string& cmd,
                     const std::string& extraFields = "") const;
  std::string makeErr(const std::string& idJson, const std::string& code,
                      const std::string& message) const;
  std::string buildStatusFields(uint32_t nowMs) const;
  std::string buildConfigJson() const;
  bool applyConfigJson(const std::string& body, std::string& errMsg);

  RuleEngine& engine_;
  ServoChoreo& servo_;
  ProtocolCallbacks callbacks_;

  std::string rxBuffer_;
  bool droppingOversize_ = false;
  UploadSession upload_;
  uint16_t lastDistanceCm_ = 0;
  bool lastPresent_ = false;
};

}  // namespace grudge
