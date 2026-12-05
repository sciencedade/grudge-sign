#include <Arduino.h>
#include <esp_task_wdt.h>
#include "pins.h"
#include "rule_engine.h"
#include "servo_choreo.h"
#include "protocol.h"
#include "display/epd_manager.h"
#include "actuators/servo_driver.h"
#include "actuators/buzzer_driver.h"
#include "input/button_handler.h"
#include "storage/config_store.h"

#if defined(GRUDGE_SENSOR_PIR)
#include "sensors/pir_sensor.h"
#include "power/battery_monitor.h"
#else
#include "sensors/ld2410_sensor.h"
#endif

namespace {

grudge::RuleEngine g_engine;
grudge::ServoChoreo g_servoChoreo;
grudge_hw::EpdManager g_epd;
grudge_hw::ServoDriver g_servoDriver(grudge_pins::SERVO_PWM, grudge_pins::SERVO_PWR_EN);
grudge_hw::BuzzerDriver g_buzzer(grudge_pins::BUZZER_PIN);
grudge_hw::ButtonHandler g_btnState(grudge_pins::BTN_STATE);
grudge_hw::ButtonHandler g_btnAction(grudge_pins::BTN_ACTION);
grudge_hw::ConfigStore g_store;

#if defined(GRUDGE_SENSOR_PIR)
grudge_hw::PirSensor g_sensor(grudge_pins::PIR_DATA);
grudge_hw::BatteryMonitor g_battery(grudge_pins::VBAT_ADC);
bool g_wokeFromMotion = false;
#else
HardwareSerial g_radarSerial(1);
grudge_hw::Ld2410Sensor g_sensor(g_radarSerial, grudge_pins::RADAR_RX, grudge_pins::RADAR_TX,
                                 grudge_pins::RADAR_OUT);
#endif

bool g_simOverrideActive = false;
bool g_simPresent = false;
uint16_t g_simDistanceCm = 250;
uint32_t g_lastTelemetryMs = 0;

void refreshDisplay(bool forceFull = false) {
  g_epd.renderSlot(g_engine.activeSlotId(), g_engine.effectiveState(),
                   g_engine.grudgeCount(), g_engine.currentTier(), forceFull);
}

grudge::ProtocolCallbacks makeCallbacks() {
  grudge::ProtocolCallbacks cb;
  cb.onCardCommitted = [](const std::string& slot, const std::vector<uint8_t>& rle, bool badge) {
    g_store.saveCard(slot, rle, badge);
    if (slot == g_engine.activeSlotId()) {
      refreshDisplay(false);
    }
  };
  cb.onListCards = []() { return g_store.listCards(); };
  cb.onDeleteCard = [](const std::string& slot) { return g_store.deleteCard(slot); };
  cb.onConfigChanged = []() {
    g_store.markDirty(millis());
    refreshDisplay(false);
  };
  cb.onStateChanged = []() {
    g_store.markDirty(millis());
    refreshDisplay(false);
  };
  cb.onManualFlip = [](bool open, grudge::ServoTemper temper) {
    (void)temper;
    if (open) {
      refreshDisplay(false);
    }
  };
  cb.onSimApproach = [](bool present, uint16_t dist) {
    g_simOverrideActive = present;
    g_simPresent = present;
    g_simDistanceCm = dist;
  };
  return cb;
}

grudge::ProtocolHandler g_protocol(g_engine, g_servoChoreo, makeCallbacks());

}  // namespace

void setup() {
  Serial.begin(115200);
#if defined(ESP_IDF_VERSION_MAJOR) && (ESP_IDF_VERSION_MAJOR >= 5)
  esp_task_wdt_config_t wdt_cfg = {
      .timeout_ms = 8000,
      .idle_core_mask = 0,
      .trigger_panic = true,
  };
  esp_task_wdt_reconfigure(&wdt_cfg);
#else
  esp_task_wdt_init(8, true);
#endif
  esp_task_wdt_add(nullptr);

#if defined(GRUDGE_ENABLE_DEEP_SLEEP)
  g_wokeFromMotion = grudge_hw::PirSensor::wokeFromMotion();
  grudge_hw::PirSensor::releaseSleepHolds(grudge_pins::SERVO_PWR_EN);
  g_battery.begin();
#endif

  g_servoDriver.begin(g_servoChoreo);
  g_buzzer.begin();
  g_btnState.begin();
  g_btnAction.begin();
  g_sensor.begin();
  g_store.begin();

  grudge::RuleConfig cfg;
  grudge::SignState ownerState = grudge::SignState::BUSY;
  uint16_t savedGrudge = 0;
  int32_t savedDay = -1;
  if (g_store.loadConfig(cfg, ownerState, savedGrudge, savedDay)) {
    g_engine.setConfig(cfg);
    g_engine.setOwnerState(ownerState);
    g_engine.setGrudgeCount(savedGrudge);
    g_servoChoreo.setTrimDeg(cfg.servoTrimDeg);
  } else {
    g_engine.setConfig(cfg);
  }

  g_epd.begin();
  // Skip full E-Ink flash on ext0 motion wakeup to respond immediately
#if defined(GRUDGE_ENABLE_DEEP_SLEEP)
  refreshDisplay(!g_wokeFromMotion);
  auto bat = g_battery.read();
  if (bat.criticalLow && !Serial) {
    g_store.flushIfNeeded(g_engine, millis(), true);
    grudge_hw::PirSensor::enterDeepSleepUntilMotion(grudge_pins::PIR_DATA, grudge_pins::SERVO_PWR_EN);
  }
#else
  refreshDisplay(true);
#endif

  uint32_t now = millis();
  if (g_engine.config().restingPose == grudge::RestingPose::ALWAYS_OPEN) {
    g_engine.notifyPlaqueState(true);
    g_servoChoreo.playOpen(grudge::ServoTemper::GENTLE, now);
  } else {
    g_engine.notifyPlaqueState(false);
    g_servoChoreo.playClose(grudge::ServoTemper::GENTLE, now);
  }
}

void loop() {
  esp_task_wdt_reset();
  uint32_t now = millis();

  // 1. Poll non-blocking USB CDC serial protocol
  if (Serial.available() > 0) {
    uint8_t rxBuf[128];
    int n = Serial.readBytes(rxBuf, std::min<int>(Serial.available(), sizeof(rxBuf)));
    if (n > 0) {
      auto replies = g_protocol.feedBytes(rxBuf, static_cast<size_t>(n), now);
      for (const auto& line : replies) {
        Serial.print(line.c_str());
      }
    }
  }

  // 2. Poll proximity sensor (LD2410C UART or PIR)
  g_sensor.update(now);
  grudge_hw::ProximityReading prox = g_sensor.read();
  bool present = g_simOverrideActive ? g_simPresent : prox.present;
  uint16_t distanceCm = g_simOverrideActive ? g_simDistanceCm : prox.distanceCm;

  // 3. Handle physical body buttons
  auto stEv = g_btnState.update(now);
  if (stEv == grudge_hw::ButtonEvent::SHORT_PRESS) {
    g_engine.cycleOwnerState();
    g_store.markDirty(now);
    refreshDisplay(false);
  } else if (stEv == grudge_hw::ButtonEvent::LONG_PRESS) {
    g_engine.toggleRestingPose();
    g_store.markDirty(now);
  }

  auto actEv = g_btnAction.update(now);
  if (actEv == grudge_hw::ButtonEvent::SHORT_PRESS) {
    bool nextOpen = !g_engine.isPlaqueOpen();
    g_engine.notifyPlaqueState(nextOpen);
    auto temper = g_engine.config().tiers[g_engine.currentTier()].temper;
    if (nextOpen) {
      refreshDisplay(false);
      g_servoChoreo.playOpen(temper, now);
    } else {
      g_servoChoreo.playClose(temper, now);
    }
  } else if (actEv == grudge_hw::ButtonEvent::LONG_PRESS) {
    g_engine.forgive();
    g_buzzer.playTone(grudge::BuzzerTone::CHIME, now, g_engine.config().muted);
    g_store.markDirty(now);
    refreshDisplay(false);
  }

  // 4. Evaluate unified Grudge & Presence RuleEngine
  grudge::EngineOutput eo = g_engine.update(now, present, distanceCm);

  if (eo.grudgeIncremented) {
    g_store.markDirty(now);
    Serial.print(g_protocol.formatGrudgeEvent(now, eo).c_str());
  }

  if (eo.shouldRefreshCard) {
    refreshDisplay(false);
  }

  if (eo.shouldOpenPlaque) {
    g_engine.notifyPlaqueState(true);
    g_servoChoreo.playOpen(eo.temperToPlay, now);
  } else if (eo.shouldClosePlaque) {
    g_engine.notifyPlaqueState(false);
    g_servoChoreo.playClose(eo.temperToPlay, now);
  }

  if (eo.shouldPlayTone) {
    g_buzzer.playTone(eo.toneToPlay, now, g_engine.config().muted);
  }

  // 5. Update non-blocking actuator drivers & hidden E-Ink anti-ghosting refresh
  g_servoDriver.update(g_servoChoreo, now);
  g_buzzer.update(now);

  if (!g_servoChoreo.isMoving()) {
    g_epd.performHiddenAntiGhostRefreshIfNeeded(g_engine.config().fullRefreshInterval,
                                                g_engine.isPlaqueOpen());
  }

  g_store.flushIfNeeded(g_engine, now, false);

  // 6. Emit periodic telemetry (~5 Hz) over USB CDC if host is listening
  if (Serial && (now - g_lastTelemetryMs) >= 200U) {
    g_lastTelemetryMs = now;
#if defined(GRUDGE_ENABLE_DEEP_SLEEP)
    auto bat = g_battery.read();
    std::string line = g_protocol.formatTelemetryEvent(now, present, distanceCm);
    if (line.size() >= 2 && line[line.size() - 2] == '}') {
      char buf[48];
      snprintf(buf, sizeof(buf), ",\"batteryMv\":%u,\"batteryPct\":%u}\n", bat.voltageMv, bat.percent);
      line.replace(line.size() - 2, 2, buf);
    }
    Serial.print(line.c_str());
#else
    Serial.print(g_protocol.formatTelemetryEvent(now, present, distanceCm).c_str());
#endif
  }

#if defined(GRUDGE_ENABLE_DEEP_SLEEP)
  // Wireless Battery Edition: gate servo rail & sleep cleanly on GPIO4 ext0 until motion
  if (!present && !g_engine.isPlaqueOpen() && !g_servoChoreo.isMoving() &&
      !g_servoChoreo.isPowerEnabled() && !Serial) {
    g_store.flushIfNeeded(g_engine, now, true);
    grudge_hw::PirSensor::enterDeepSleepUntilMotion(grudge_pins::PIR_DATA, grudge_pins::SERVO_PWR_EN);
  }
#endif
}
