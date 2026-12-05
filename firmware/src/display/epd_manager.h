#pragma once

#include <Arduino.h>
#include <cstdint>
#include <string>
#include <vector>
#include "bitmap_codec.h"
#include "types.h"

namespace grudge_hw {

/**
 * Manages the Waveshare 2.9" B/W V2 (296x128) fast partial-refresh E-Ink panel.
 * Loads RLE-compressed cards from LittleFS `/cards/<slot>.rle` with fallback rendering,
 * overlays the live daily grudge badge when requested, and triggers hidden full-refresh
 * anti-ghosting cycles while the plaque is closed (`0 deg`).
 */
class EpdManager {
 public:
  void begin();

  // Render active slot card (uses partial refresh by default, or full refresh when requested)
  void renderSlot(const std::string& slotId, grudge::SignState effState, uint16_t grudgeCount,
                  uint8_t tier, bool forceFull = false);

  // Perform a clean full refresh while plaque is hidden in ambush closed pose
  void performHiddenAntiGhostRefreshIfNeeded(uint8_t interval, bool plaqueOpen);

  uint16_t partialRefreshCount() const { return partialSinceFull_; }

 private:
  bool loadCardMetaAndBitmap(const std::string& slotId, std::vector<uint8_t>& rawOut,
                             bool& showBadgeOut);
  void pushBitmapToEpd(const std::vector<uint8_t>& raw, bool fullRefresh);

  uint16_t partialSinceFull_ = 0;
  bool pendingFullClean_ = false;
  std::string lastRenderedSlot_;
  uint16_t lastRenderedGrudge_ = 0xFFFF;
};

}  // namespace grudge_hw
