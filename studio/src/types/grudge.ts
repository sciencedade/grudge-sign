export type SignState = 'PETTABLE' | 'BUSY' | 'DO_NOT_DISTURB' | 'DEAD';
export type RuleMode = 'MATRIX' | 'AUTO_ESCALATE';
export type RestingPose = 'AMBUSH' | 'ALWAYS_OPEN';
export type ServoTemper = 'GENTLE' | 'BRISK' | 'SLAM' | 'JITTER' | 'PEEK' | 'FLOP_DEAD';
export type BuzzerTone = 'NONE' | 'CHIME' | 'BLIP' | 'WARN' | 'ALARM' | 'FLATLINE';
export type Lang = 'zh' | 'en';

export interface TierRule {
  minGrudgeCount: number;
  temper: ServoTemper;
  tone: BuzzerTone;
}

export interface RuleConfig {
  mode: RuleMode;
  restingPose: RestingPose;
  triggerDistanceCm: number;
  dwellMs: number;
  cooldownMs: number;
  lingerPenaltyMs: number;
  closeDelayMs: number;
  autoDeadThreshold: number;
  autoDeadEnabled: boolean;
  muted: boolean;
  servoTrimDeg: number;
  fullRefreshInterval: number;
  tiers: [TierRule, TierRule, TierRule, TierRule];
}

export type CardBorderStyle = 'DOUBLE' | 'SOLID' | 'DASHED' | 'NONE';

export interface CardDesign {
  slot: string; // e.g. "BUSY_2"
  state: SignState;
  tier: 0 | 1 | 2 | 3;
  title: string;
  subtitle: string;
  kaomoji: string;
  footerNote: string;
  titleSize: number; // px
  subtitleSize: number; // px
  border: CardBorderStyle;
  invert: boolean;
  showGrudgeBadge: boolean;
  customImageDataUrl?: string;
}

export interface PresetPack {
  id: string;
  nameZh: string;
  nameEn: string;
  descZh: string;
  descEn: string;
  config: RuleConfig;
  cards: Record<string, CardDesign>;
}

export interface DeviceStatus {
  state: SignState;
  effectiveState: SignState;
  mode: RuleMode;
  restingPose: RestingPose;
  grudgeCount: number;
  grudgeTier: 0 | 1 | 2 | 3;
  plaqueOpen: boolean;
  distanceCm: number;
  present: boolean;
  dwellProgress: number;
  muted: boolean;
  lastTemper: ServoTemper;
  partialRefreshCount: number;
  hiddenCleanPulse: number;
}

export interface DisturbanceEvent {
  id: string;
  timeLabel: string;
  distanceCm: number;
  grudgeAfter: number;
  effectiveState: SignState;
  temper: ServoTemper;
}

export interface SerialLogEntry {
  dir: 'tx' | 'rx' | 'evt';
  text: string;
  ts: string;
}

export const ALL_STATES: SignState[] = ['PETTABLE', 'BUSY', 'DO_NOT_DISTURB', 'DEAD'];
export const ALL_TIERS: (0 | 1 | 2 | 3)[] = [0, 1, 2, 3];

export function makeSlotId(state: SignState, tier: 0 | 1 | 2 | 3): string {
  return `${state}_${tier}`;
}
