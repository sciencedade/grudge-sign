#include "config_store.h"
#include <ArduinoJson.h>
#include <LittleFS.h>

namespace grudge_hw {

namespace {
constexpr const char* kStatePath = "/grudge_state.json";
constexpr uint32_t kDebounceWriteMs = 4000;
}  // namespace

bool ConfigStore::begin() {
  mounted_ = LittleFS.begin(true);
  if (mounted_ && !LittleFS.exists("/cards")) {
    LittleFS.mkdir("/cards");
  }
  return mounted_;
}

bool ConfigStore::loadConfig(grudge::RuleConfig& cfgOut, grudge::SignState& ownerStateOut,
                             uint16_t& grudgeOut, int32_t& savedDayOut) {
  if (!mounted_ || !LittleFS.exists(kStatePath)) return false;
  File f = LittleFS.open(kStatePath, "r");
  if (!f) return false;

  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, f);
  f.close();
  if (err) return false;

  std::string st = doc["ownerState"] | "BUSY";
  grudge::parseState(st, ownerStateOut);
  grudgeOut = doc["grudgeCount"] | 0;
  savedDayOut = doc["day"] | -1;

  std::string modeStr = doc["mode"] | "MATRIX";
  cfgOut.mode = (modeStr == "AUTO_ESCALATE") ? grudge::RuleMode::AUTO_ESCALATE
                                             : grudge::RuleMode::MATRIX;
  std::string poseStr = doc["restingPose"] | "AMBUSH";
  cfgOut.restingPose = (poseStr == "ALWAYS_OPEN") ? grudge::RestingPose::ALWAYS_OPEN
                                                  : grudge::RestingPose::AMBUSH;

  cfgOut.triggerDistanceCm = doc["triggerDistanceCm"] | cfgOut.triggerDistanceCm;
  cfgOut.dwellMs = doc["dwellMs"] | cfgOut.dwellMs;
  cfgOut.cooldownMs = doc["cooldownMs"] | cfgOut.cooldownMs;
  cfgOut.lingerPenaltyMs = doc["lingerPenaltyMs"] | cfgOut.lingerPenaltyMs;
  cfgOut.closeDelayMs = doc["closeDelayMs"] | cfgOut.closeDelayMs;
  cfgOut.autoDeadThreshold = doc["autoDeadThreshold"] | cfgOut.autoDeadThreshold;
  cfgOut.autoDeadEnabled = doc["autoDeadEnabled"] | cfgOut.autoDeadEnabled;
  cfgOut.muted = doc["muted"] | cfgOut.muted;
  cfgOut.servoTrimDeg = doc["servoTrimDeg"] | cfgOut.servoTrimDeg;
  cfgOut.fullRefreshInterval = doc["fullRefreshInterval"] | cfgOut.fullRefreshInterval;

  JsonArray tiers = doc["tiers"].as<JsonArray>();
  if (!tiers.isNull() && tiers.size() == 4) {
    for (size_t i = 0; i < 4; ++i) {
      cfgOut.tiers[i].minGrudgeCount = tiers[i]["minGrudgeCount"] | cfgOut.tiers[i].minGrudgeCount;
      std::string ts = tiers[i]["temper"] | "GENTLE";
      std::string bs = tiers[i]["tone"] | "NONE";
      grudge::parseTemper(ts, cfgOut.tiers[i].temper);
      grudge::parseTone(bs, cfgOut.tiers[i].tone);
    }
  }
  return true;
}

void ConfigStore::markDirty(uint32_t nowMs) {
  if (!dirty_) {
    dirty_ = true;
    dirtySinceMs_ = nowMs;
  }
}

void ConfigStore::flushIfNeeded(const grudge::RuleEngine& engine, uint32_t nowMs, bool force) {
  if (!mounted_ || !dirty_) return;
  if (!force && (nowMs - dirtySinceMs_) < kDebounceWriteMs) return;
  if (!force && (nowMs - lastWriteMs_) < kDebounceWriteMs) return;
  if (writeStateFile(engine)) {
    dirty_ = false;
    lastWriteMs_ = nowMs;
  }
}

bool ConfigStore::writeStateFile(const grudge::RuleEngine& engine) {
  JsonDocument doc;
  const auto& cfg = engine.config();
  doc["ownerState"] = grudge::stateToString(engine.ownerState());
  doc["grudgeCount"] = engine.grudgeCount();
  doc["day"] = engine.currentLocalDay();
  doc["mode"] = grudge::modeToString(cfg.mode);
  doc["restingPose"] = grudge::poseToString(cfg.restingPose);
  doc["triggerDistanceCm"] = cfg.triggerDistanceCm;
  doc["dwellMs"] = cfg.dwellMs;
  doc["cooldownMs"] = cfg.cooldownMs;
  doc["lingerPenaltyMs"] = cfg.lingerPenaltyMs;
  doc["closeDelayMs"] = cfg.closeDelayMs;
  doc["autoDeadThreshold"] = cfg.autoDeadThreshold;
  doc["autoDeadEnabled"] = cfg.autoDeadEnabled;
  doc["muted"] = cfg.muted;
  doc["servoTrimDeg"] = cfg.servoTrimDeg;
  doc["fullRefreshInterval"] = cfg.fullRefreshInterval;

  JsonArray tiers = doc["tiers"].to<JsonArray>();
  for (int i = 0; i < 4; ++i) {
    JsonObject obj = tiers.add<JsonObject>();
    obj["minGrudgeCount"] = cfg.tiers[i].minGrudgeCount;
    obj["temper"] = grudge::temperToString(cfg.tiers[i].temper);
    obj["tone"] = grudge::toneToString(cfg.tiers[i].tone);
  }

  File f = LittleFS.open("/grudge_state.tmp", "w");
  if (!f) return false;
  serializeJson(doc, f);
  f.close();
  LittleFS.remove(kStatePath);
  return LittleFS.rename("/grudge_state.tmp", kStatePath);
}

bool ConfigStore::saveCard(const std::string& slot, const std::vector<uint8_t>& rleData,
                           bool showBadge) {
  if (!mounted_) return false;
  std::string path = "/cards/" + slot + ".rle";
  File f = LittleFS.open(path.c_str(), "w");
  if (!f) return false;
  f.write(rleData.data(), rleData.size());
  f.close();

  std::string meta = "/cards/" + slot + ".meta";
  File mf = LittleFS.open(meta.c_str(), "w");
  if (mf) {
    mf.write(showBadge ? '1' : '0');
    mf.close();
  }
  return true;
}

std::vector<std::string> ConfigStore::listCards() const {
  std::vector<std::string> out;
  if (!mounted_) return out;
  File root = LittleFS.open("/cards");
  if (!root || !root.isDirectory()) return out;
  File f = root.openNextFile();
  while (f) {
    std::string name = f.name();
    size_t pos = name.rfind('/');
    if (pos != std::string::npos) name = name.substr(pos + 1);
    const std::string ext = ".rle";
    if (name.size() > ext.size() &&
        name.compare(name.size() - ext.size(), ext.size(), ext) == 0) {
      out.push_back(name.substr(0, name.size() - ext.size()));
    }
    f = root.openNextFile();
  }
  return out;
}

bool ConfigStore::deleteCard(const std::string& slot) {
  if (!mounted_) return false;
  std::string path = "/cards/" + slot + ".rle";
  std::string meta = "/cards/" + slot + ".meta";
  bool ok = LittleFS.remove(path.c_str());
  LittleFS.remove(meta.c_str());
  return ok;
}

}  // namespace grudge_hw
