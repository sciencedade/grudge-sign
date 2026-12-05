import {
  ALL_STATES,
  BuzzerTone,
  DeviceStatus,
  DisturbanceEvent,
  RuleConfig,
  ServoTemper,
  SignState,
} from '../types/grudge';

/**
 * Pure TypeScript virtual ESP32-S3 simulator mirroring firmware/lib/grudge_core.
 * Powers the zero-hardware 3D Virtual Flip Simulator & Vitest unit tests.
 */
export class MockGrudgeDevice {
  private config: RuleConfig;
  private ownerState: SignState = 'BUSY';
  private grudgeCount = 0;
  private plaqueOpen = false;
  private present = false;
  private distanceCm = 220;
  private inZone = false;
  private zoneEnteredMs = 0;
  private lastTriggerMs = 0;
  private lastLingerMs = 0;
  private lastExitMs = 0;
  private hasEverTriggered = false;
  private triggeredThisVisit = false;
  private lastTemper: ServoTemper = 'GENTLE';
  private partialRefreshCount = 0;
  private hiddenCleanPulse = 0;
  private events: DisturbanceEvent[] = [];

  constructor(initialConfig: RuleConfig) {
    this.config = structuredClone(initialConfig);
    this.plaqueOpen = this.config.restingPose === 'ALWAYS_OPEN';
  }

  getConfig(): RuleConfig {
    return this.config;
  }

  setConfig(next: RuleConfig): void {
    this.config = structuredClone(next);
    if (this.config.restingPose === 'ALWAYS_OPEN') {
      this.plaqueOpen = true;
    }
  }

  setOwnerState(state: SignState): void {
    this.ownerState = state;
  }

  cycleOwnerState(): SignState {
    const idx = ALL_STATES.indexOf(this.ownerState);
    this.ownerState = ALL_STATES[(idx + 1) % ALL_STATES.length];
    return this.ownerState;
  }

  toggleRestingPose(): void {
    this.config.restingPose =
      this.config.restingPose === 'AMBUSH' ? 'ALWAYS_OPEN' : 'AMBUSH';
    this.plaqueOpen = this.config.restingPose === 'ALWAYS_OPEN';
  }

  forgive(): void {
    this.grudgeCount = 0;
    this.triggeredThisVisit = false;
    this.hasEverTriggered = false;
  }

  setManualFlip(open: boolean, nowMs: number = Date.now()): void {
    this.plaqueOpen = open;
    this.lastTemper = this.config.tiers[this.currentTier()].temper;
    if (open) {
      this.lastExitMs = nowMs;
    }
  }

  setRadarInput(present: boolean, distanceCm: number): void {
    this.present = present;
    this.distanceCm = distanceCm;
  }

  currentTier(): 0 | 1 | 2 | 3 {
    let tier: 0 | 1 | 2 | 3 = 0;
    for (let i = 0; i < 4; i++) {
      if (this.grudgeCount >= this.config.tiers[i].minGrudgeCount) {
        tier = i as 0 | 1 | 2 | 3;
      }
    }
    return tier;
  }

  effectiveState(): SignState {
    if (this.config.mode === 'AUTO_ESCALATE') {
      const tier = this.currentTier();
      return ALL_STATES[tier];
    }
    if (this.config.autoDeadEnabled && this.grudgeCount >= this.config.autoDeadThreshold) {
      return 'DEAD';
    }
    return this.ownerState;
  }

  dwellProgress(nowMs: number): number {
    if (!this.inZone) return 0;
    if (this.triggeredThisVisit || this.config.dwellMs <= 0) return 1;
    return Math.min(1, Math.max(0, (nowMs - this.zoneEnteredMs) / this.config.dwellMs));
  }

  getEvents(): DisturbanceEvent[] {
    return this.events;
  }

  getStatus(nowMs: number): DeviceStatus {
    return {
      state: this.ownerState,
      effectiveState: this.effectiveState(),
      mode: this.config.mode,
      restingPose: this.config.restingPose,
      grudgeCount: this.grudgeCount,
      grudgeTier: this.currentTier(),
      plaqueOpen: this.plaqueOpen,
      distanceCm: this.distanceCm,
      present: this.present,
      dwellProgress: this.dwellProgress(nowMs),
      muted: this.config.muted,
      lastTemper: this.lastTemper,
      partialRefreshCount: this.partialRefreshCount,
      hiddenCleanPulse: this.hiddenCleanPulse,
    };
  }

  tick(nowMs: number): {
    grudgeTriggered: boolean;
    tone: BuzzerTone;
    temper: ServoTemper;
    hiddenFullRefresh: boolean;
  } {
    let grudgeTriggered = false;
    let hiddenFullRefresh = false;
    const withinRange =
      this.present && this.distanceCm > 0 && this.distanceCm <= this.config.triggerDistanceCm;

    if (withinRange) {
      if (!this.inZone) {
        this.inZone = true;
        this.zoneEnteredMs = nowMs;
        this.triggeredThisVisit = false;
      }
      const dwellOk = nowMs - this.zoneEnteredMs >= this.config.dwellMs;
      const cooldownOk =
        !this.hasEverTriggered || nowMs - this.lastTriggerMs >= this.config.cooldownMs;

      if (!this.triggeredThisVisit && dwellOk && cooldownOk) {
        this.triggeredThisVisit = true;
        this.hasEverTriggered = true;
        this.lastTriggerMs = nowMs;
        this.lastLingerMs = nowMs;
        this.grudgeCount++;
        grudgeTriggered = true;
      } else if (
        this.triggeredThisVisit &&
        this.config.lingerPenaltyMs > 0 &&
        nowMs - this.lastLingerMs >= this.config.lingerPenaltyMs
      ) {
        this.lastLingerMs = nowMs;
        this.grudgeCount++;
        grudgeTriggered = true;
      }
    } else if (this.inZone) {
      this.inZone = false;
      this.lastExitMs = nowMs;
      this.triggeredThisVisit = false;
    }

    const tier = this.currentTier();
    const eff = this.effectiveState();
    let temper = this.config.tiers[tier].temper;
    let tone = this.config.tiers[tier].tone;
    if (eff === 'DEAD') {
      temper = 'FLOP_DEAD';
      tone = 'FLATLINE';
    }

    if (grudgeTriggered) {
      this.lastTemper = temper;
      this.plaqueOpen = true;
      this.partialRefreshCount++;
      this.events = [
        {
          id: `${nowMs}-${this.grudgeCount}`,
          timeLabel: new Date().toLocaleTimeString([], { hour12: false }),
          distanceCm: this.distanceCm,
          grudgeAfter: this.grudgeCount,
          effectiveState: eff,
          temper,
        },
        ...this.events,
      ].slice(0, 32);
    }

    if (this.config.restingPose === 'AMBUSH') {
      if (!this.inZone && this.plaqueOpen && nowMs - this.lastExitMs >= this.config.closeDelayMs) {
        this.plaqueOpen = false;
        if (this.partialRefreshCount >= this.config.fullRefreshInterval) {
          this.partialRefreshCount = 0;
          this.hiddenCleanPulse++;
          hiddenFullRefresh = true;
        }
      }
    } else if (!this.plaqueOpen) {
      this.plaqueOpen = true;
    }

    return {
      grudgeTriggered,
      tone: grudgeTriggered && !this.config.muted ? tone : 'NONE',
      temper,
      hiddenFullRefresh,
    };
  }
}

/**
 * Lightweight WebAudio piezo synth matching firmware/src/actuators/buzzer_driver.cpp.
 */
export function playWebAudioTone(tone: BuzzerTone): void {
  if (tone === 'NONE' || typeof window === 'undefined') return;
  const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AudioCtx) return;

  try {
    const ctx = new AudioCtx();
    const seq: Array<[number, number, number]> =
      tone === 'CHIME'
        ? [[1047, 0, 0.07], [1319, 0.08, 0.09]]
        : tone === 'BLIP'
        ? [[1175, 0, 0.08], [1175, 0.12, 0.08]]
        : tone === 'WARN'
        ? [[880, 0, 0.12], [659, 0.16, 0.16]]
        : tone === 'ALARM'
        ? [[1568, 0, 0.09], [1568, 0.125, 0.09], [1568, 0.25, 0.12]]
        : [[440, 0, 0.42]];

    for (const [freq, startOff, dur] of seq) {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'square';
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0.035, ctx.currentTime + startOff);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + startOff + dur);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(ctx.currentTime + startOff);
      osc.stop(ctx.currentTime + startOff + dur + 0.01);
    }
    setTimeout(() => void ctx.close(), 700);
  } catch {
    // Ignore autoplay restriction before user gesture
  }
}

/**
 * Crisp tactile micro-switch click sound for physical 3D button presses.
 */
export function playSwitchClick(): void {
  if (typeof window === 'undefined') return;
  const AudioCtx =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AudioCtx) return;

  try {
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(1450, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(420, ctx.currentTime + 0.028);
    gain.gain.setValueAtTime(0.04, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.03);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.032);
    setTimeout(() => void ctx.close(), 120);
  } catch {
    // Ignore before gesture
  }
}

/**
 * Subtle synthesized MG90S gear motor sweep synchronized with servo temper.
 */
export function playServoWhir(temper: ServoTemper): void {
  if (typeof window === 'undefined') return;
  const AudioCtx =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AudioCtx) return;

  try {
    const ctx = new AudioCtx();
    const dur =
      temper === 'SLAM' || temper === 'JITTER'
        ? 0.16
        : temper === 'BRISK'
          ? 0.24
          : 0.45;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(temper === 'FLOP_DEAD' ? 140 : 195, ctx.currentTime);
    osc.frequency.linearRampToValueAtTime(
      temper === 'SLAM' ? 320 : temper === 'FLOP_DEAD' ? 95 : 245,
      ctx.currentTime + dur * 0.7
    );
    osc.frequency.linearRampToValueAtTime(160, ctx.currentTime + dur);
    gain.gain.setValueAtTime(0.014, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.0008, ctx.currentTime + dur);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + dur + 0.02);
    setTimeout(() => void ctx.close(), 600);
  } catch {
    // Ignore before gesture
  }
}
