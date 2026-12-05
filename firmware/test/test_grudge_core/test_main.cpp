#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "bitmap_codec.h"
#include "protocol.h"
#include "rule_engine.h"
#include "servo_choreo.h"

namespace {

int g_testsRun = 0;
int g_testsFailed = 0;

#define EXPECT_TRUE(cond)                                                       \
  do {                                                                          \
    if (!(cond)) {                                                              \
      std::fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond);      \
      ++g_testsFailed;                                                          \
      return;                                                                   \
    }                                                                           \
  } while (0)

#define EXPECT_EQ(a, b)                                                         \
  do {                                                                          \
    if ((a) != (b)) {                                                           \
      std::fprintf(stderr, "FAIL %s:%d: %s != %s\n", __FILE__, __LINE__, #a, #b); \
      ++g_testsFailed;                                                          \
      return;                                                                   \
    }                                                                           \
  } while (0)

#define RUN_TEST_FN(fn)                     \
  do {                                      \
    ++g_testsRun;                           \
    int before = g_testsFailed;             \
    fn();                                   \
    if (g_testsFailed == before) {          \
      std::printf("[PASS] %s\n", #fn);      \
    }                                       \
  } while (0)

void test_canonical_rle_and_crc32() {
  // Canonical cross-language test vector from docs/protocol.md
  const uint8_t raw[12] = {0xff, 0xff, 0xff, 0xff, 0xff, 0x00,
                           0xaa, 0x55, 0x00, 0x00, 0x00, 0x00};
  const uint8_t expectedRle[8] = {0x82, 0xff, 0x02, 0x00,
                                  0xaa, 0x55, 0x81, 0x00};

  std::vector<uint8_t> rle = grudge::rleEncode(raw, sizeof(raw));
  EXPECT_EQ(rle.size(), sizeof(expectedRle));
  EXPECT_TRUE(std::memcmp(rle.data(), expectedRle, sizeof(expectedRle)) == 0);

  std::vector<uint8_t> decoded;
  EXPECT_TRUE(grudge::rleDecode(rle.data(), rle.size(), decoded, 64));
  EXPECT_EQ(decoded.size(), sizeof(raw));
  EXPECT_TRUE(std::memcmp(decoded.data(), raw, sizeof(raw)) == 0);

  EXPECT_EQ(grudge::crc32Hex(raw, sizeof(raw)), std::string("91c08b2a"));
}

void test_bitmap_296x128_roundtrip_and_badge() {
  std::vector<uint8_t> bmp = grudge::renderFallbackCard("BUSY", 5, 2);
  EXPECT_EQ(bmp.size(), grudge::kRawBitmapBytes);

  std::vector<uint8_t> rle = grudge::rleEncode(bmp.data(), bmp.size());
  EXPECT_TRUE(rle.size() < bmp.size());

  std::vector<uint8_t> decoded;
  EXPECT_TRUE(grudge::rleDecode(rle.data(), rle.size(), decoded, grudge::kRawBitmapBytes));
  EXPECT_EQ(decoded.size(), grudge::kRawBitmapBytes);
  EXPECT_EQ(grudge::crc32(decoded.data(), decoded.size()),
            grudge::crc32(bmp.data(), bmp.size()));

  std::string b64 = grudge::base64Encode(rle.data(), rle.size());
  std::vector<uint8_t> rleBack;
  EXPECT_TRUE(grudge::base64Decode(b64, rleBack));
  EXPECT_EQ(rleBack, rle);
}

void test_rule_engine_dwell_cooldown_linger_and_ambush() {
  grudge::RuleEngine engine;
  grudge::RuleConfig cfg;
  cfg.mode = grudge::RuleMode::MATRIX;
  cfg.restingPose = grudge::RestingPose::AMBUSH;
  cfg.triggerDistanceCm = 120;
  cfg.dwellMs = 1500;
  cfg.cooldownMs = 5000;
  cfg.lingerPenaltyMs = 4000;
  cfg.closeDelayMs = 2000;
  cfg.autoDeadThreshold = 5;
  cfg.autoDeadEnabled = true;
  engine.setConfig(cfg);
  engine.setOwnerState(grudge::SignState::BUSY);

  // Passerby outside range -> no trigger
  auto o1 = engine.update(100, true, 160);
  EXPECT_TRUE(!o1.grudgeIncremented);
  EXPECT_TRUE(!o1.shouldOpenPlaque);

  // Enter range at t=1000, wait only 1000ms (< 1500ms dwell) -> no trigger
  engine.update(1000, true, 70);
  auto o2 = engine.update(2000, true, 70);
  EXPECT_TRUE(!o2.grudgeIncremented);
  EXPECT_TRUE(engine.dwellProgress(2000) > 0.5f);

  // Pass dwell at t=2600 -> grudge #1, open plaque!
  auto o3 = engine.update(2600, true, 70);
  EXPECT_TRUE(o3.grudgeIncremented);
  EXPECT_TRUE(o3.shouldOpenPlaque);
  EXPECT_EQ(engine.grudgeCount(), static_cast<uint16_t>(1));
  engine.notifyPlaqueState(true);

  // Linger in zone until t=6700 (>= 4000ms linger) -> grudge #2
  auto o4 = engine.update(6700, true, 65);
  EXPECT_TRUE(o4.grudgeIncremented);
  EXPECT_EQ(engine.grudgeCount(), static_cast<uint16_t>(2));

  // Leave zone at t=7000, wait closeDelayMs=2000 -> auto close at t=9100
  engine.update(7000, false, 300);
  auto o5 = engine.update(8500, false, 300);
  EXPECT_TRUE(!o5.shouldClosePlaque);
  auto o6 = engine.update(9100, false, 300);
  EXPECT_TRUE(o6.shouldClosePlaque);
  engine.notifyPlaqueState(false);

  // Cooldown active (lastTrigger=2600, cooldown=5000 -> blocked until 7600, already > 7600!)
  // Test quick re-entry inside cooldown with custom short visit
  engine.setGrudgeCount(4);
  engine.update(15000, true, 50);
  auto o7 = engine.update(16600, true, 50);
  EXPECT_TRUE(o7.grudgeIncremented);
  EXPECT_EQ(engine.grudgeCount(), static_cast<uint16_t>(5));
  EXPECT_EQ(engine.effectiveState(), grudge::SignState::DEAD);
  EXPECT_EQ(o7.temperToPlay, grudge::ServoTemper::FLOP_DEAD);
}

void test_rule_engine_auto_escalate_and_midnight_rollover() {
  grudge::RuleEngine engine;
  grudge::RuleConfig cfg;
  cfg.mode = grudge::RuleMode::AUTO_ESCALATE;
  engine.setConfig(cfg);

  // Sync to 2026-12-05 23:59:50 UTC+8 (epoch 1796486390 + tz 480)
  // Compute deterministic UTC+0 epoch right before midnight: 86400 * 20000 - 10
  const int64_t beforeMidnight = 86400LL * 20000LL - 10LL;
  engine.syncTime(beforeMidnight, 0, 1000);
  engine.setGrudgeCount(7);
  EXPECT_EQ(engine.effectiveState(), grudge::SignState::DEAD);

  // Advance 15 seconds across midnight -> resets grudgeCount to 0 -> PETTABLE
  auto out = engine.update(16000, false, 300);
  EXPECT_TRUE(out.midnightRolledOver);
  EXPECT_EQ(engine.grudgeCount(), static_cast<uint16_t>(0));
  EXPECT_EQ(engine.effectiveState(), grudge::SignState::PETTABLE);
}

void test_servo_choreography_clamp_and_power_cut() {
  grudge::ServoChoreo servo;
  servo.setTrimDeg(12);
  servo.playOpen(grudge::ServoTemper::SLAM, 1000);
  EXPECT_TRUE(servo.isMoving());
  EXPECT_TRUE(servo.isPowerEnabled());

  // Step through slam keyframes (160 + 90 + 90 = 340 ms)
  for (uint32_t t = 1020; t <= 1400; t += 20) {
    servo.update(t);
    float deg = servo.physicalOutputDeg();
    EXPECT_TRUE(deg >= 0.0f && deg <= 180.0f);
  }
  EXPECT_TRUE(!servo.isMoving());
  EXPECT_TRUE(servo.isPowerEnabled());  // still in 400ms hold window

  // After 400ms idle, MOSFET power should turn off
  servo.update(1850);
  EXPECT_TRUE(!servo.isPowerEnabled());
}

void test_protocol_commands_and_chunked_bitmap_upload() {
  grudge::RuleEngine engine;
  grudge::ServoChoreo servo;
  std::string savedSlot;
  std::vector<uint8_t> savedRle;

  grudge::ProtocolCallbacks cb;
  cb.onCardCommitted = [&](const std::string& slot, const std::vector<uint8_t>& rle, bool badge) {
    (void)badge;
    savedSlot = slot;
    savedRle = rle;
  };
  grudge::ProtocolHandler proto(engine, servo, cb);

  // Ping & invalid JSON resilience
  std::string rPing = proto.processLine("{\"id\":1,\"cmd\":\"ping\"}", 100);
  EXPECT_TRUE(rPing.find("\"ok\":true") != std::string::npos);

  std::string rBad = proto.processLine("not-json{{{", 100);
  EXPECT_TRUE(rBad.find("\"ok\":false") != std::string::npos);

  std::string rOutOfRange = proto.processLine(
      "{\"id\":2,\"cmd\":\"set_config\",\"config\":{\"triggerDistanceCm\":9999}}", 100);
  EXPECT_TRUE(rOutOfRange.find("\"ok\":false") != std::string::npos);

  // Chunked card upload
  std::vector<uint8_t> card = grudge::renderFallbackCard("DEAD", 9, 3);
  std::vector<uint8_t> rle = grudge::rleEncode(card.data(), card.size());
  std::string crc = grudge::crc32Hex(card.data(), card.size());

  char beginCmd[256];
  std::snprintf(beginCmd, sizeof(beginCmd),
                "{\"id\":10,\"cmd\":\"card_begin\",\"slot\":\"DEAD_3\",\"rawLen\":4736,"
                "\"rleLen\":%zu,\"crc32\":\"%s\",\"showGrudgeBadge\":true}",
                rle.size(), crc.c_str());
  EXPECT_TRUE(proto.processLine(beginCmd, 200).find("\"ok\":true") != std::string::npos);

  size_t seq = 0;
  for (size_t off = 0; off < rle.size(); off += 256) {
    size_t chunkLen = std::min<size_t>(256, rle.size() - off);
    std::string b64 = grudge::base64Encode(rle.data() + off, chunkLen);
    std::string chunkCmd = "{\"id\":11,\"cmd\":\"card_chunk\",\"slot\":\"DEAD_3\",\"seq\":" +
                           std::to_string(seq++) + ",\"data\":\"" + b64 + "\"}";
    EXPECT_TRUE(proto.processLine(chunkCmd, 210).find("\"ok\":true") != std::string::npos);
  }

  std::string commitResp =
      proto.processLine("{\"id\":12,\"cmd\":\"card_commit\",\"slot\":\"DEAD_3\"}", 220);
  EXPECT_TRUE(commitResp.find("\"ok\":true") != std::string::npos);
  EXPECT_EQ(savedSlot, std::string("DEAD_3"));
  EXPECT_EQ(savedRle, rle);
}

}  // namespace

int main() {
  RUN_TEST_FN(test_canonical_rle_and_crc32);
  RUN_TEST_FN(test_bitmap_296x128_roundtrip_and_badge);
  RUN_TEST_FN(test_rule_engine_dwell_cooldown_linger_and_ambush);
  RUN_TEST_FN(test_rule_engine_auto_escalate_and_midnight_rollover);
  RUN_TEST_FN(test_servo_choreography_clamp_and_power_cut);
  RUN_TEST_FN(test_protocol_commands_and_chunked_bitmap_upload);

  std::printf("Summary: %d/%d tests passed\n", g_testsRun - g_testsFailed, g_testsRun);
  return (g_testsFailed == 0) ? 0 : 1;
}
