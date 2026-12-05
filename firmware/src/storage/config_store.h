#pragma once

#include <cstdint>
#include <string>
#include <vector>
#include "rule_engine.h"

namespace grudge_hw {

/**
 * LittleFS storage manager for RuleConfig, card RLE bitmaps, and debounced
 * daily grudge state persistence (coalesces writes to prevent flash wear).
 */
class ConfigStore {
 public:
  bool begin();

  bool loadConfig(grudge::RuleConfig& cfgOut, grudge::SignState& ownerStateOut,
                  uint16_t& grudgeOut, int32_t& savedDayOut);
  void markDirty(uint32_t nowMs);
  void flushIfNeeded(const grudge::RuleEngine& engine, uint32_t nowMs, bool force = false);

  bool saveCard(const std::string& slot, const std::vector<uint8_t>& rleData, bool showBadge);
  std::vector<std::string> listCards() const;
  bool deleteCard(const std::string& slot);

 private:
  bool writeStateFile(const grudge::RuleEngine& engine);

  bool mounted_ = false;
  bool dirty_ = false;
  uint32_t dirtySinceMs_ = 0;
  uint32_t lastWriteMs_ = 0;
};

}  // namespace grudge_hw
