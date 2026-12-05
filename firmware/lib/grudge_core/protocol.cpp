#include "protocol.h"
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <cstdlib>

namespace grudge {

namespace {

std::string jsonEscape(const std::string& s) {
  std::string out;
  out.reserve(s.size() + 4);
  for (char c : s) {
    switch (c) {
      case '"': out += "\\\""; break;
      case '\\': out += "\\\\"; break;
      case '\n': out += "\\n"; break;
      case '\r': out += "\\r"; break;
      case '\t': out += "\\t"; break;
      default:
        if (static_cast<unsigned char>(c) >= 0x20) out.push_back(c);
        break;
    }
  }
  return out;
}

size_t skipWs(const std::string& s, size_t pos) {
  while (pos < s.size() && std::isspace(static_cast<unsigned char>(s[pos]))) ++pos;
  return pos;
}

// Find top-level JSON field value slice (or inside a given JSON object substring)
bool findFieldValue(const std::string& json, const std::string& key, size_t& valStart,
                    size_t& valEnd) {
  size_t i = skipWs(json, 0);
  if (i >= json.size() || json[i] != '{') return false;
  ++i;

  while (i < json.size()) {
    i = skipWs(json, i);
    if (i >= json.size() || json[i] == '}') return false;
    if (json[i] == ',') { ++i; continue; }
    if (json[i] != '"') return false;
    ++i;
    std::string curKey;
    while (i < json.size() && json[i] != '"') {
      if (json[i] == '\\' && i + 1 < json.size()) ++i;
      curKey.push_back(json[i++]);
    }
    if (i >= json.size()) return false;
    ++i;  // skip closing quote
    i = skipWs(json, i);
    if (i >= json.size() || json[i] != ':') return false;
    ++i;
    i = skipWs(json, i);
    if (i >= json.size()) return false;

    size_t start = i;
    if (json[i] == '"') {
      ++i;
      while (i < json.size()) {
        if (json[i] == '\\' && i + 1 < json.size()) { i += 2; continue; }
        if (json[i] == '"') { ++i; break; }
        ++i;
      }
    } else if (json[i] == '{' || json[i] == '[') {
      char openC = json[i];
      char closeC = (openC == '{') ? '}' : ']';
      int depth = 1;
      ++i;
      while (i < json.size() && depth > 0) {
        if (json[i] == '"') {
          ++i;
          while (i < json.size()) {
            if (json[i] == '\\' && i + 1 < json.size()) { i += 2; continue; }
            if (json[i] == '"') { ++i; break; }
            ++i;
          }
          continue;
        }
        if (json[i] == openC) ++depth;
        else if (json[i] == closeC) --depth;
        ++i;
      }
    } else {
      while (i < json.size() && json[i] != ',' && json[i] != '}' &&
             !std::isspace(static_cast<unsigned char>(json[i]))) {
        ++i;
      }
    }
    size_t end = i;
    if (curKey == key) {
      valStart = start;
      valEnd = end;
      return true;
    }
  }
  return false;
}

bool getStringField(const std::string& json, const std::string& key, std::string& out) {
  size_t s = 0, e = 0;
  if (!findFieldValue(json, key, s, e) || e - s < 2 || json[s] != '"' || json[e - 1] != '"') {
    return false;
  }
  out.clear();
  for (size_t i = s + 1; i + 1 < e; ++i) {
    if (json[i] == '\\' && i + 2 < e) {
      ++i;
      switch (json[i]) {
        case 'n': out.push_back('\n'); break;
        case 'r': out.push_back('\r'); break;
        case 't': out.push_back('\t'); break;
        default: out.push_back(json[i]); break;
      }
    } else {
      out.push_back(json[i]);
    }
  }
  return true;
}

bool getIntField(const std::string& json, const std::string& key, int64_t& out) {
  size_t s = 0, e = 0;
  if (!findFieldValue(json, key, s, e)) return false;
  std::string raw = json.substr(s, e - s);
  if (raw.empty() || raw[0] == '"') return false;
  char* endPtr = nullptr;
  long long v = std::strtoll(raw.c_str(), &endPtr, 10);
  if (endPtr != raw.c_str() + raw.size()) return false;
  out = static_cast<int64_t>(v);
  return true;
}

bool getBoolField(const std::string& json, const std::string& key, bool& out) {
  size_t s = 0, e = 0;
  if (!findFieldValue(json, key, s, e)) return false;
  std::string raw = json.substr(s, e - s);
  if (raw == "true") { out = true; return true; }
  if (raw == "false") { out = false; return true; }
  return false;
}

bool getRawField(const std::string& json, const std::string& key, std::string& out) {
  size_t s = 0, e = 0;
  if (!findFieldValue(json, key, s, e)) return false;
  out = json.substr(s, e - s);
  return true;
}

bool splitArrayObjects(const std::string& arrJson, std::vector<std::string>& items) {
  items.clear();
  size_t i = skipWs(arrJson, 0);
  if (i >= arrJson.size() || arrJson[i] != '[') return false;
  ++i;
  while (i < arrJson.size()) {
    i = skipWs(arrJson, i);
    if (i >= arrJson.size()) return false;
    if (arrJson[i] == ']') return true;
    if (arrJson[i] == ',') { ++i; continue; }
    if (arrJson[i] != '{') return false;
    size_t start = i;
    int depth = 1;
    ++i;
    while (i < arrJson.size() && depth > 0) {
      if (arrJson[i] == '"') {
        ++i;
        while (i < arrJson.size()) {
          if (arrJson[i] == '\\' && i + 1 < arrJson.size()) { i += 2; continue; }
          if (arrJson[i] == '"') { ++i; break; }
          ++i;
        }
        continue;
      }
      if (arrJson[i] == '{') ++depth;
      else if (arrJson[i] == '}') --depth;
      ++i;
    }
    if (depth != 0) return false;
    items.push_back(arrJson.substr(start, i - start));
  }
  return false;
}

bool isValidSlotName(const std::string& slot) {
  if (slot.empty() || slot.size() > 32) return false;
  for (char c : slot) {
    if (!std::isalnum(static_cast<unsigned char>(c)) && c != '_' && c != '-') return false;
  }
  return true;
}

bool isValidJsonObject(const std::string& line) {
  size_t s = skipWs(line, 0);
  if (s >= line.size() || line[s] != '{') return false;
  size_t e = line.size();
  while (e > s && std::isspace(static_cast<unsigned char>(line[e - 1]))) --e;
  return e > s + 1 && line[e - 1] == '}';
}

}  // namespace

ProtocolHandler::ProtocolHandler(RuleEngine& engine, ServoChoreo& servo,
                                 ProtocolCallbacks callbacks)
    : engine_(engine), servo_(servo), callbacks_(std::move(callbacks)) {}

std::vector<std::string> ProtocolHandler::feedBytes(const uint8_t* data, size_t len,
                                                    uint32_t nowMs) {
  std::vector<std::string> replies;
  for (size_t i = 0; i < len; ++i) {
    char c = static_cast<char>(data[i]);
    if (c == '\r') continue;
    if (c == '\n') {
      if (droppingOversize_) {
        droppingOversize_ = false;
        rxBuffer_.clear();
        replies.push_back(makeErr("", "LINE_TOO_LONG", "Command line exceeded 2048 bytes"));
      } else if (!rxBuffer_.empty()) {
        replies.push_back(processLine(rxBuffer_, nowMs));
        rxBuffer_.clear();
      }
      continue;
    }
    if (!droppingOversize_) {
      if (rxBuffer_.size() >= kMaxLineLen) {
        droppingOversize_ = true;
      } else {
        rxBuffer_.push_back(c);
      }
    }
  }
  return replies;
}

std::string ProtocolHandler::makeOk(const std::string& idJson, const std::string& cmd,
                                    const std::string& extraFields) const {
  std::string out = "{";
  if (!idJson.empty()) {
    out += "\"id\":" + idJson + ",";
  }
  out += "\"ok\":true,\"cmd\":\"" + jsonEscape(cmd) + "\"";
  if (!extraFields.empty()) {
    out += "," + extraFields;
  }
  out += "}\n";
  return out;
}

std::string ProtocolHandler::makeErr(const std::string& idJson, const std::string& code,
                                     const std::string& message) const {
  std::string out = "{";
  if (!idJson.empty()) {
    out += "\"id\":" + idJson + ",";
  }
  out += "\"ok\":false,\"error\":\"" + jsonEscape(code) + "\",\"message\":\"" +
         jsonEscape(message) + "\"}\n";
  return out;
}

std::string ProtocolHandler::buildStatusFields(uint32_t nowMs) const {
  const auto& cfg = engine_.config();
  char buf[512];
  std::snprintf(
      buf, sizeof(buf),
      "\"state\":\"%s\",\"effectiveState\":\"%s\",\"mode\":\"%s\",\"restingPose\":\"%s\","
      "\"grudgeCount\":%u,\"grudgeTier\":%u,\"plaqueOpen\":%s,\"distanceCm\":%u,"
      "\"present\":%s,\"muted\":%s,\"uptimeMs\":%lu,\"epochSec\":%lld",
      stateToString(engine_.ownerState()), stateToString(engine_.effectiveState()),
      modeToString(cfg.mode), poseToString(cfg.restingPose),
      static_cast<unsigned>(engine_.grudgeCount()), static_cast<unsigned>(engine_.currentTier()),
      engine_.isPlaqueOpen() ? "true" : "false", static_cast<unsigned>(lastDistanceCm_),
      lastPresent_ ? "true" : "false", cfg.muted ? "true" : "false",
      static_cast<unsigned long>(nowMs), static_cast<long long>(engine_.currentEpochSec(nowMs)));
  return std::string(buf);
}

std::string ProtocolHandler::buildConfigJson() const {
  const auto& cfg = engine_.config();
  std::string out;
  char head[384];
  std::snprintf(
      head, sizeof(head),
      "{\"mode\":\"%s\",\"restingPose\":\"%s\",\"triggerDistanceCm\":%u,\"dwellMs\":%lu,"
      "\"cooldownMs\":%lu,\"lingerPenaltyMs\":%lu,\"closeDelayMs\":%lu,"
      "\"autoDeadThreshold\":%u,\"autoDeadEnabled\":%s,\"muted\":%s,"
      "\"servoTrimDeg\":%d,\"fullRefreshInterval\":%u,\"tiers\":[",
      modeToString(cfg.mode), poseToString(cfg.restingPose),
      static_cast<unsigned>(cfg.triggerDistanceCm), static_cast<unsigned long>(cfg.dwellMs),
      static_cast<unsigned long>(cfg.cooldownMs), static_cast<unsigned long>(cfg.lingerPenaltyMs),
      static_cast<unsigned long>(cfg.closeDelayMs), static_cast<unsigned>(cfg.autoDeadThreshold),
      cfg.autoDeadEnabled ? "true" : "false", cfg.muted ? "true" : "false",
      static_cast<int>(cfg.servoTrimDeg), static_cast<unsigned>(cfg.fullRefreshInterval));
  out = head;
  for (int i = 0; i < 4; ++i) {
    char tbuf[128];
    std::snprintf(tbuf, sizeof(tbuf),
                  "%s{\"minGrudgeCount\":%u,\"temper\":\"%s\",\"tone\":\"%s\"}",
                  (i > 0 ? "," : ""), static_cast<unsigned>(cfg.tiers[i].minGrudgeCount),
                  temperToString(cfg.tiers[i].temper), toneToString(cfg.tiers[i].tone));
    out += tbuf;
  }
  out += "]}";
  return out;
}

bool ProtocolHandler::applyConfigJson(const std::string& body, std::string& errMsg) {
  RuleConfig next = engine_.config();
  std::string sVal;
  int64_t iVal = 0;
  bool bVal = false;

  if (getStringField(body, "mode", sVal)) {
    if (sVal == "MATRIX") next.mode = RuleMode::MATRIX;
    else if (sVal == "AUTO_ESCALATE") next.mode = RuleMode::AUTO_ESCALATE;
    else { errMsg = "Invalid mode"; return false; }
  }
  if (getStringField(body, "restingPose", sVal)) {
    if (sVal == "AMBUSH") next.restingPose = RestingPose::AMBUSH;
    else if (sVal == "ALWAYS_OPEN") next.restingPose = RestingPose::ALWAYS_OPEN;
    else { errMsg = "Invalid restingPose"; return false; }
  }
  if (getIntField(body, "triggerDistanceCm", iVal)) {
    if (iVal < 15 || iVal > 400) { errMsg = "triggerDistanceCm out of range [15,400]"; return false; }
    next.triggerDistanceCm = static_cast<uint16_t>(iVal);
  }
  if (getIntField(body, "dwellMs", iVal)) {
    if (iVal < 0 || iVal > 30000) { errMsg = "dwellMs out of range"; return false; }
    next.dwellMs = static_cast<uint32_t>(iVal);
  }
  if (getIntField(body, "cooldownMs", iVal)) {
    if (iVal < 500 || iVal > 300000) { errMsg = "cooldownMs out of range"; return false; }
    next.cooldownMs = static_cast<uint32_t>(iVal);
  }
  if (getIntField(body, "lingerPenaltyMs", iVal)) {
    if (iVal < 0 || iVal > 300000) { errMsg = "lingerPenaltyMs out of range"; return false; }
    next.lingerPenaltyMs = static_cast<uint32_t>(iVal);
  }
  if (getIntField(body, "closeDelayMs", iVal)) {
    if (iVal < 200 || iVal > 120000) { errMsg = "closeDelayMs out of range"; return false; }
    next.closeDelayMs = static_cast<uint32_t>(iVal);
  }
  if (getIntField(body, "autoDeadThreshold", iVal)) {
    if (iVal < 1 || iVal > 200) { errMsg = "autoDeadThreshold out of range"; return false; }
    next.autoDeadThreshold = static_cast<uint8_t>(iVal);
  }
  if (getBoolField(body, "autoDeadEnabled", bVal)) next.autoDeadEnabled = bVal;
  if (getBoolField(body, "muted", bVal)) next.muted = bVal;
  if (getIntField(body, "servoTrimDeg", iVal)) {
    if (iVal < -15 || iVal > 15) { errMsg = "servoTrimDeg out of range [-15,15]"; return false; }
    next.servoTrimDeg = static_cast<int8_t>(iVal);
  }
  if (getIntField(body, "fullRefreshInterval", iVal)) {
    if (iVal < 1 || iVal > 50) { errMsg = "fullRefreshInterval out of range"; return false; }
    next.fullRefreshInterval = static_cast<uint8_t>(iVal);
  }

  std::string tiersRaw;
  if (getRawField(body, "tiers", tiersRaw)) {
    std::vector<std::string> items;
    if (!splitArrayObjects(tiersRaw, items) || items.size() != 4) {
      errMsg = "tiers must be array of 4 objects";
      return false;
    }
    for (size_t i = 0; i < 4; ++i) {
      int64_t minG = 0;
      std::string tStr, bStr;
      if (!getIntField(items[i], "minGrudgeCount", minG) || minG < 0 || minG > 250) {
        errMsg = "Invalid tier minGrudgeCount";
        return false;
      }
      if (!getStringField(items[i], "temper", tStr) ||
          !parseTemper(tStr, next.tiers[i].temper)) {
        errMsg = "Invalid tier temper";
        return false;
      }
      if (!getStringField(items[i], "tone", bStr) || !parseTone(bStr, next.tiers[i].tone)) {
        errMsg = "Invalid tier tone";
        return false;
      }
      next.tiers[i].minGrudgeCount = static_cast<uint8_t>(minG);
    }
  }

  engine_.setConfig(next);
  servo_.setTrimDeg(next.servoTrimDeg);
  if (callbacks_.onConfigChanged) callbacks_.onConfigChanged();
  return true;
}

std::string ProtocolHandler::processLine(const std::string& line, uint32_t nowMs) {
  if (!isValidJsonObject(line)) {
    return makeErr("", "INVALID_JSON", "Malformed JSON object");
  }

  std::string idJson;
  getRawField(line, "id", idJson);

  std::string cmd;
  if (!getStringField(line, "cmd", cmd) || cmd.empty()) {
    return makeErr(idJson, "MISSING_CMD", "Missing string field 'cmd'");
  }

  if (cmd == "ping") {
    return makeOk(idJson, cmd, "\"version\":\"1.0.0\",\"board\":\"esp32s3\"");
  }

  if (cmd == "status") {
    return makeOk(idJson, cmd, buildStatusFields(nowMs));
  }

  if (cmd == "set_state") {
    std::string stStr;
    SignState st;
    if (!getStringField(line, "state", stStr) || !parseState(stStr, st)) {
      return makeErr(idJson, "INVALID_STATE", "Invalid 'state'");
    }
    engine_.setOwnerState(st);
    if (callbacks_.onStateChanged) callbacks_.onStateChanged();
    return makeOk(idJson, cmd, buildStatusFields(nowMs));
  }

  if (cmd == "forgive") {
    engine_.forgive();
    if (callbacks_.onStateChanged) callbacks_.onStateChanged();
    return makeOk(idJson, cmd, buildStatusFields(nowMs));
  }

  if (cmd == "flip") {
    bool open = false;
    if (!getBoolField(line, "open", open)) {
      return makeErr(idJson, "INVALID_ARGS", "Missing boolean 'open'");
    }
    ServoTemper temper = engine_.config().tiers[engine_.currentTier()].temper;
    std::string tStr;
    if (getStringField(line, "temper", tStr) && !parseTemper(tStr, temper)) {
      return makeErr(idJson, "INVALID_TEMPER", "Invalid 'temper'");
    }
    engine_.notifyPlaqueState(open);
    if (open) servo_.playOpen(temper, nowMs);
    else servo_.playClose(temper, nowMs);
    if (callbacks_.onManualFlip) callbacks_.onManualFlip(open, temper);
    return makeOk(idJson, cmd, buildStatusFields(nowMs));
  }

  if (cmd == "sync_time") {
    int64_t epochSec = 0;
    if (!getIntField(line, "epochSec", epochSec) || epochSec < 1577836800LL) {
      return makeErr(idJson, "INVALID_TIME", "Invalid 'epochSec'");
    }
    int64_t tzMin = 0;
    getIntField(line, "tzOffsetMin", tzMin);
    if (tzMin < -720 || tzMin > 840) {
      return makeErr(idJson, "INVALID_TZ", "tzOffsetMin out of range");
    }
    engine_.syncTime(epochSec, static_cast<int16_t>(tzMin), nowMs);
    return makeOk(idJson, cmd, buildStatusFields(nowMs));
  }

  if (cmd == "get_config") {
    return makeOk(idJson, cmd, "\"config\":" + buildConfigJson());
  }

  if (cmd == "set_config") {
    std::string cfgRaw;
    if (!getRawField(line, "config", cfgRaw) || !isValidJsonObject(cfgRaw)) {
      return makeErr(idJson, "INVALID_CONFIG", "Missing 'config' object");
    }
    std::string errMsg;
    if (!applyConfigJson(cfgRaw, errMsg)) {
      return makeErr(idJson, "CONFIG_REJECTED", errMsg);
    }
    return makeOk(idJson, cmd, "\"config\":" + buildConfigJson());
  }

  if (cmd == "card_begin") {
    std::string slot, crc;
    int64_t rawLen = 0, rleLen = 0;
    if (!getStringField(line, "slot", slot) || !isValidSlotName(slot)) {
      return makeErr(idJson, "INVALID_SLOT", "Invalid card slot name");
    }
    if (!getIntField(line, "rawLen", rawLen) || rawLen != static_cast<int64_t>(kRawBitmapBytes)) {
      return makeErr(idJson, "INVALID_RAW_LEN", "rawLen must equal 4736");
    }
    if (!getIntField(line, "rleLen", rleLen) || rleLen <= 0 || rleLen > 16384) {
      return makeErr(idJson, "INVALID_RLE_LEN", "Invalid rleLen");
    }
    if (!getStringField(line, "crc32", crc) || crc.size() != 8) {
      return makeErr(idJson, "INVALID_CRC", "crc32 must be 8 hex chars");
    }
    for (char& ch : crc) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    bool badge = true;
    getBoolField(line, "showGrudgeBadge", badge);

    upload_.active = true;
    upload_.slot = slot;
    upload_.rawLen = static_cast<size_t>(rawLen);
    upload_.rleLen = static_cast<size_t>(rleLen);
    upload_.expectedCrc = crc;
    upload_.showGrudgeBadge = badge;
    upload_.nextSeq = 0;
    upload_.rleBuffer.clear();
    upload_.rleBuffer.reserve(upload_.rleLen);
    return makeOk(idJson, cmd, "\"slot\":\"" + slot + "\"");
  }

  if (cmd == "card_chunk") {
    if (!upload_.active) {
      return makeErr(idJson, "NO_UPLOAD", "No active card_begin session");
    }
    std::string slot, b64;
    int64_t seq = -1;
    if (!getStringField(line, "slot", slot) || slot != upload_.slot) {
      return makeErr(idJson, "SLOT_MISMATCH", "Chunk slot does not match session");
    }
    if (!getIntField(line, "seq", seq) || seq != static_cast<int64_t>(upload_.nextSeq)) {
      return makeErr(idJson, "SEQ_MISMATCH", "Unexpected chunk sequence number");
    }
    if (!getStringField(line, "data", b64)) {
      return makeErr(idJson, "MISSING_DATA", "Missing base64 'data'");
    }
    std::vector<uint8_t> chunk;
    if (!base64Decode(b64, chunk) ||
        upload_.rleBuffer.size() + chunk.size() > upload_.rleLen) {
      upload_.active = false;
      return makeErr(idJson, "CHUNK_CORRUPT", "Invalid base64 chunk or length overflow");
    }
    upload_.rleBuffer.insert(upload_.rleBuffer.end(), chunk.begin(), chunk.end());
    ++upload_.nextSeq;
    char extra[96];
    std::snprintf(extra, sizeof(extra), "\"received\":%zu", upload_.rleBuffer.size());
    return makeOk(idJson, cmd, extra);
  }

  if (cmd == "card_commit") {
    if (!upload_.active) {
      return makeErr(idJson, "NO_UPLOAD", "No active upload session");
    }
    std::string slot;
    if (!getStringField(line, "slot", slot) || slot != upload_.slot) {
      return makeErr(idJson, "SLOT_MISMATCH", "Commit slot mismatch");
    }
    upload_.active = false;
    if (upload_.rleBuffer.size() != upload_.rleLen) {
      return makeErr(idJson, "LEN_MISMATCH", "Incomplete RLE byte stream");
    }
    std::vector<uint8_t> raw;
    if (!rleDecode(upload_.rleBuffer.data(), upload_.rleBuffer.size(), raw, kRawBitmapBytes) ||
        raw.size() != kRawBitmapBytes) {
      return makeErr(idJson, "DECODE_FAILED", "RLE decompression failed or wrong pixel size");
    }
    std::string actualCrc = crc32Hex(raw.data(), raw.size());
    if (actualCrc != upload_.expectedCrc) {
      return makeErr(idJson, "CRC_MISMATCH",
                     "Expected " + upload_.expectedCrc + " got " + actualCrc);
    }
    if (callbacks_.onCardCommitted) {
      callbacks_.onCardCommitted(upload_.slot, upload_.rleBuffer, upload_.showGrudgeBadge);
    }
    return makeOk(idJson, cmd,
                  "\"slot\":\"" + upload_.slot + "\",\"crc32\":\"" + actualCrc + "\"");
  }

  if (cmd == "list_cards") {
    std::vector<std::string> cards;
    if (callbacks_.onListCards) cards = callbacks_.onListCards();
    std::string arr = "\"cards\":[";
    for (size_t i = 0; i < cards.size(); ++i) {
      if (i > 0) arr += ",";
      arr += "\"" + jsonEscape(cards[i]) + "\"";
    }
    arr += "]";
    return makeOk(idJson, cmd, arr);
  }

  if (cmd == "delete_card") {
    std::string slot;
    if (!getStringField(line, "slot", slot) || !isValidSlotName(slot)) {
      return makeErr(idJson, "INVALID_SLOT", "Invalid slot name");
    }
    bool deleted = callbacks_.onDeleteCard ? callbacks_.onDeleteCard(slot) : false;
    return makeOk(idJson, cmd,
                  std::string("\"deleted\":") + (deleted ? "true" : "false"));
  }

  if (cmd == "sim_approach") {
    bool present = false;
    int64_t dist = 100;
    if (!getBoolField(line, "present", present) ||
        !getIntField(line, "distanceCm", dist) || dist < 0 || dist > 500) {
      return makeErr(idJson, "INVALID_ARGS", "Invalid sim_approach args");
    }
    lastPresent_ = present;
    lastDistanceCm_ = static_cast<uint16_t>(dist);
    if (callbacks_.onSimApproach) callbacks_.onSimApproach(present, lastDistanceCm_);
    return makeOk(idJson, cmd, buildStatusFields(nowMs));
  }

  return makeErr(idJson, "UNKNOWN_CMD", "Unknown command: " + cmd);
}

std::string ProtocolHandler::formatTelemetryEvent(uint32_t nowMs, bool present,
                                                  uint16_t distanceCm) const {
  char buf[320];
  std::snprintf(
      buf, sizeof(buf),
      "{\"evt\":\"telemetry\",\"distanceCm\":%u,\"present\":%s,\"dwellProgress\":%.2f,"
      "\"plaqueOpen\":%s,\"grudgeCount\":%u,\"state\":\"%s\",\"effectiveState\":\"%s\","
      "\"grudgeTier\":%u}\n",
      static_cast<unsigned>(distanceCm), present ? "true" : "false",
      static_cast<double>(engine_.dwellProgress(nowMs)),
      engine_.isPlaqueOpen() ? "true" : "false", static_cast<unsigned>(engine_.grudgeCount()),
      stateToString(engine_.ownerState()), stateToString(engine_.effectiveState()),
      static_cast<unsigned>(engine_.currentTier()));
  return std::string(buf);
}

std::string ProtocolHandler::formatGrudgeEvent(uint32_t nowMs, const EngineOutput& eo) const {
  char buf[256];
  std::snprintf(
      buf, sizeof(buf),
      "{\"evt\":\"grudge\",\"grudgeCount\":%u,\"grudgeTier\":%u,\"effectiveState\":\"%s\","
      "\"temper\":\"%s\",\"timestamp\":%lld}\n",
      static_cast<unsigned>(engine_.grudgeCount()), static_cast<unsigned>(eo.grudgeTier),
      stateToString(eo.effectiveState), temperToString(eo.temperToPlay),
      static_cast<long long>(engine_.currentEpochSec(nowMs)));
  return std::string(buf);
}

}  // namespace grudge
