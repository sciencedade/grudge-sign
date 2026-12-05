#include "epd_manager.h"
#include <LittleFS.h>
#include <SPI.h>
#include <GxEPD2_BW.h>
#include "pins.h"

namespace grudge_hw {

namespace {
// Waveshare 2.9" V2 / GDEY029T94 (296x128 fast partial refresh)
using EpdPanel = GxEPD2_BW<GxEPD2_290_T94_V2, GxEPD2_290_T94_V2::HEIGHT>;
EpdPanel* g_epd = nullptr;
}  // namespace

void EpdManager::begin() {
  SPI.begin(grudge_pins::EPD_SCK, -1, grudge_pins::EPD_MOSI, grudge_pins::EPD_CS);
  g_epd = new EpdPanel(GxEPD2_290_T94_V2(
      grudge_pins::EPD_CS, grudge_pins::EPD_DC, grudge_pins::EPD_RST, grudge_pins::EPD_BUSY));
  g_epd->init(0, true, 2, false);
  g_epd->setRotation(1);  // Landscape 296x128
  g_epd->hibernate();
}

bool EpdManager::loadCardMetaAndBitmap(const std::string& slotId, std::vector<uint8_t>& rawOut,
                                       bool& showBadgeOut) {
  showBadgeOut = true;
  std::string rlePath = "/cards/" + slotId + ".rle";
  if (!LittleFS.exists(rlePath.c_str())) {
    return false;
  }
  File f = LittleFS.open(rlePath.c_str(), "r");
  if (!f) return false;
  size_t sz = f.size();
  if (sz == 0 || sz > 16384) {
    f.close();
    return false;
  }
  std::vector<uint8_t> rle(sz);
  f.read(rle.data(), sz);
  f.close();

  std::string metaPath = "/cards/" + slotId + ".meta";
  if (LittleFS.exists(metaPath.c_str())) {
    File mf = LittleFS.open(metaPath.c_str(), "r");
    if (mf) {
      int flag = mf.read();
      showBadgeOut = (flag != '0');
      mf.close();
    }
  }

  return grudge::rleDecode(rle.data(), rle.size(), rawOut, grudge::kRawBitmapBytes) &&
         rawOut.size() == grudge::kRawBitmapBytes;
}

void EpdManager::pushBitmapToEpd(const std::vector<uint8_t>& raw, bool fullRefresh) {
  if (!g_epd || raw.size() != grudge::kRawBitmapBytes) return;

  if (fullRefresh) {
    g_epd->setFullWindow();
  } else {
    g_epd->setPartialWindow(0, 0, grudge::kEpdWidth, grudge::kEpdHeight);
  }
  g_epd->firstPage();
  do {
    g_epd->fillScreen(GxEPD_WHITE);
    g_epd->drawBitmap(0, 0, raw.data(), grudge::kEpdWidth, grudge::kEpdHeight, GxEPD_BLACK,
                      GxEPD_WHITE);
  } while (g_epd->nextPage());
  g_epd->hibernate();
}

void EpdManager::renderSlot(const std::string& slotId, grudge::SignState effState,
                            uint16_t grudgeCount, uint8_t tier, bool forceFull) {
  if (slotId == lastRenderedSlot_ && grudgeCount == lastRenderedGrudge_ && !forceFull) {
    return;
  }

  std::vector<uint8_t> raw;
  bool showBadge = true;
  if (loadCardMetaAndBitmap(slotId, raw, showBadge)) {
    if (showBadge) {
      grudge::overlayGrudgeBadge(raw, grudgeCount);
    }
  } else {
    raw = grudge::renderFallbackCard(grudge::stateToString(effState), grudgeCount, tier);
  }

  bool doFull = forceFull || (lastRenderedSlot_.empty());
  pushBitmapToEpd(raw, doFull);
  lastRenderedSlot_ = slotId;
  lastRenderedGrudge_ = grudgeCount;

  if (doFull) {
    partialSinceFull_ = 0;
    pendingFullClean_ = false;
  } else {
    ++partialSinceFull_;
    pendingFullClean_ = true;
  }
}

void EpdManager::performHiddenAntiGhostRefreshIfNeeded(uint8_t interval, bool plaqueOpen) {
  if (plaqueOpen || !pendingFullClean_ || partialSinceFull_ < interval || lastRenderedSlot_.empty()) {
    return;
  }
  std::vector<uint8_t> raw;
  bool showBadge = true;
  if (loadCardMetaAndBitmap(lastRenderedSlot_, raw, showBadge)) {
    if (showBadge) grudge::overlayGrudgeBadge(raw, lastRenderedGrudge_);
    pushBitmapToEpd(raw, true);
    partialSinceFull_ = 0;
    pendingFullClean_ = false;
  }
}

}  // namespace grudge_hw
