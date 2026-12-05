import React from 'react';
import { Flame, PackageOpen, Sliders } from 'lucide-react';
import {
  BuzzerTone,
  Lang,
  PresetPack,
  RuleConfig,
  ServoTemper,
} from '../types/grudge';

interface Props {
  lang: Lang;
  config: RuleConfig;
  presets: PresetPack[];
  activePresetId: string;
  onSelectPreset: (preset: PresetPack) => void;
  onChangeConfig: (next: RuleConfig) => void;
}

const TEMPERS: { id: ServoTemper; zh: string; en: string }[] = [
  { id: 'GENTLE', zh: '温柔慢翻 (700ms)', en: 'Gentle (700ms)' },
  { id: 'BRISK', zh: '利落翻牌 (320ms)', en: 'Brisk (320ms)' },
  { id: 'SLAM', zh: '怒摔拍板 (回弹)', en: 'Slam (Bounce)' },
  { id: 'JITTER', zh: '暴躁震怒 (高频抖)', en: 'Jitter (Furious)' },
  { id: 'PEEK', zh: '偷窥试探 (半翻停)', en: 'Peek (Hesitate)' },
  { id: 'FLOP_DEAD', zh: '瘫软装死 (160°)', en: 'Flop Dead (160°)' },
];

const TONES: BuzzerTone[] = ['NONE', 'CHIME', 'BLIP', 'WARN', 'ALARM', 'FLATLINE'];

export const GrudgeRuleEditor: React.FC<Props> = ({
  lang,
  config,
  presets,
  activePresetId,
  onSelectPreset,
  onChangeConfig,
}) => {
  const zh = lang === 'zh';

  const updateTier = (idx: number, patch: Partial<RuleConfig['tiers'][number]>) => {
    const nextTiers = config.tiers.map((t, i) => (i === idx ? { ...t, ...patch } : t)) as RuleConfig['tiers'];
    onChangeConfig({ ...config, tiers: nextTiers });
  };

  return (
    <section className="hw-chassis space-y-4 p-5 sm:p-6">
      <span className="hw-screw pointer-events-none absolute left-3 top-3" />
      <span className="hw-screw pointer-events-none absolute right-3 top-3" />
      <span className="hw-screw pointer-events-none absolute bottom-3 left-3" />
      <span className="hw-screw pointer-events-none absolute bottom-3 right-3" />

      {/* Preset Selector Cartridge Bay */}
      <div className="hw-subpanel p-4">
        <div className="mb-3 flex items-center gap-2">
          <PackageOpen className="h-4 w-4 text-[#FF4D2E]" />
          <h3 className="text-sm font-extrabold text-[#17181C]">
            {zh ? '可插拔人设语录卡带 (5 套双语预设)' : 'Persona Preset Cartridges (5 Bilingual Packs)'}
          </h3>
        </div>
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-5">
          {presets.map((p) => {
            const active = p.id === activePresetId;
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => onSelectPreset(p)}
                className={`p-3 text-left ${
                  active ? 'hw-keycap-orange' : 'hw-keycap'
                }`}
              >
                <div className="flex items-center justify-between gap-1">
                  <span className="text-xs font-extrabold">{zh ? p.nameZh : p.nameEn}</span>
                  <span className={`hw-led ${active ? 'hw-led-emerald' : 'hw-led-off'}`} />
                </div>
                <div
                  className={`mt-1 line-clamp-2 text-[11px] ${
                    active ? 'text-white/90' : 'text-black/60'
                  }`}
                >
                  {zh ? p.descZh : p.descEn}
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Unified Rule Mode & Machined Faders */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="hw-subpanel space-y-3 p-4">
          <div className="flex items-center gap-2">
            <Sliders className="h-4 w-4 text-[#FF4D2E]" />
            <h4 className="text-xs font-extrabold uppercase tracking-wider text-black/75">
              {zh ? '记仇逻辑拨片与雷达滤波推子' : 'Grudge Logic & Radar Faders'}
            </h4>
          </div>

          <div className="grid grid-cols-2 gap-2.5">
            <button
              type="button"
              onClick={() => onChangeConfig({ ...config, mode: 'MATRIX' })}
              className={`p-2.5 text-left text-xs ${
                config.mode === 'MATRIX' ? 'hw-keycap-dark' : 'hw-keycap'
              }`}
            >
              <div className="font-extrabold">{zh ? '状态 × 记仇黑化' : 'Matrix Escalation'}</div>
              <div className="mt-0.5 text-[10px] opacity-75">
                {zh ? '主人定主状态，记仇逐级黑化语气' : 'Owner sets state; grudge mutates tone'}
              </div>
            </button>
            <button
              type="button"
              onClick={() => onChangeConfig({ ...config, mode: 'AUTO_ESCALATE' })}
              className={`p-2.5 text-left text-xs ${
                config.mode === 'AUTO_ESCALATE' ? 'hw-keycap-dark' : 'hw-keycap'
              }`}
            >
              <div className="font-extrabold">{zh ? '全自动社恐升级' : 'Auto Escalate'}</div>
              <div className="mt-0.5 text-[10px] opacity-75">
                {zh ? '每天从可撸自动升级到已死' : 'Pettable -> Busy -> DND -> Dead'}
              </div>
            </button>
          </div>

          <div className="grid grid-cols-2 gap-3.5 pt-1 text-xs">
            <label className="block">
              <span className="font-bold text-black/75">
                {zh ? `触发距离: ${config.triggerDistanceCm} cm` : `Trigger: ${config.triggerDistanceCm} cm`}
              </span>
              <input
                type="range"
                min={30}
                max={250}
                value={config.triggerDistanceCm}
                onChange={(e) =>
                  onChangeConfig({ ...config, triggerDistanceCm: Number(e.target.value) })
                }
                className="hw-fader mt-2 w-full"
              />
            </label>
            <label className="block">
              <span className="font-bold text-black/75">
                {zh ? `停留防误触: ${(config.dwellMs / 1000).toFixed(1)} s` : `Dwell: ${(config.dwellMs / 1000).toFixed(1)} s`}
              </span>
              <input
                type="range"
                min={0}
                max={5000}
                step={200}
                value={config.dwellMs}
                onChange={(e) => onChangeConfig({ ...config, dwellMs: Number(e.target.value) })}
                className="hw-fader mt-2 w-full"
              />
            </label>
            <label className="block">
              <span className="font-bold text-black/75">
                {zh ? `冷却时间: ${(config.cooldownMs / 1000).toFixed(0)} s` : `Cooldown: ${(config.cooldownMs / 1000).toFixed(0)} s`}
              </span>
              <input
                type="range"
                min={1000}
                max={30000}
                step={1000}
                value={config.cooldownMs}
                onChange={(e) =>
                  onChangeConfig({ ...config, cooldownMs: Number(e.target.value) })
                }
                className="hw-fader mt-2 w-full"
              />
            </label>
            <label className="block">
              <span className="font-bold text-black/75">
                {zh ? `滞留追加记仇: ${(config.lingerPenaltyMs / 1000).toFixed(0)} s` : `Linger Penalty: ${(config.lingerPenaltyMs / 1000).toFixed(0)} s`}
              </span>
              <input
                type="range"
                min={2000}
                max={30000}
                step={1000}
                value={config.lingerPenaltyMs}
                onChange={(e) =>
                  onChangeConfig({ ...config, lingerPenaltyMs: Number(e.target.value) })
                }
                className="hw-fader mt-2 w-full"
              />
            </label>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 border-t border-black/10 pt-2.5 text-xs">
            <label className="flex items-center gap-2 font-bold">
              <input
                type="checkbox"
                checked={config.autoDeadEnabled}
                onChange={(e) =>
                  onChangeConfig({ ...config, autoDeadEnabled: e.target.checked })
                }
                className="accent-[#FF4D2E]"
              />
              {zh ? '记仇满额自动切为「已死」:' : 'Auto-Dead Threshold:'}
            </label>
            <input
              type="number"
              min={2}
              max={99}
              value={config.autoDeadThreshold}
              onChange={(e) =>
                onChangeConfig({ ...config, autoDeadThreshold: Number(e.target.value) })
              }
              className="w-16 rounded-lg border border-black/20 bg-white px-2 py-1 font-mono text-xs font-bold shadow-inner"
            />
          </div>
        </div>

        {/* Tier Escalation Matrix */}
        <div className="hw-subpanel space-y-2.5 p-4">
          <div className="flex items-center gap-2">
            <Flame className="h-4 w-4 text-[#FF4D2E]" />
            <h4 className="text-xs font-extrabold uppercase tracking-wider text-black/75">
              {zh ? '4 阶记仇舵机脾气与音效表' : '4-Tier Servo Temper & Buzzer Escalation'}
            </h4>
          </div>

          <div className="space-y-2">
            {config.tiers.map((tier, idx) => (
              <div
                key={idx}
                className="grid grid-cols-12 items-center gap-2 rounded-xl border border-black/10 bg-black/[0.04] p-2 text-xs shadow-inner"
              >
                <span className="col-span-2 font-mono font-extrabold text-[#17181C]">
                  Tier {idx}
                </span>
                <label className="col-span-3 flex items-center gap-1">
                  <span className="text-[10px] font-bold text-black/55">≥</span>
                  <input
                    type="number"
                    min={0}
                    max={99}
                    value={tier.minGrudgeCount}
                    onChange={(e) =>
                      updateTier(idx, { minGrudgeCount: Number(e.target.value) })
                    }
                    className="w-full rounded-lg border border-black/15 bg-white px-1.5 py-1 font-mono text-xs shadow-inner"
                  />
                </label>
                <select
                  value={tier.temper}
                  onChange={(e) =>
                    updateTier(idx, { temper: e.target.value as ServoTemper })
                  }
                  className="col-span-4 rounded-lg border border-black/15 bg-white px-1.5 py-1 text-[11px] font-semibold shadow-inner"
                >
                  {TEMPERS.map((tm) => (
                    <option key={tm.id} value={tm.id}>
                      {zh ? tm.zh : tm.en}
                    </option>
                  ))}
                </select>
                <select
                  value={tier.tone}
                  onChange={(e) =>
                    updateTier(idx, { tone: e.target.value as BuzzerTone })
                  }
                  className="col-span-3 rounded-lg border border-black/15 bg-white px-1.5 py-1 font-mono text-[11px] font-semibold shadow-inner"
                >
                  {TONES.map((tn) => (
                    <option key={tn} value={tn}>
                      {tn}
                    </option>
                  ))}
                </select>
              </div>
            ))}
          </div>

          <div className="flex items-center justify-between pt-1.5 text-xs font-semibold text-black/65">
            <span>
              {zh
                ? `舵机机械归零微调: ${config.servoTrimDeg}°`
                : `Servo Mechanical Trim: ${config.servoTrimDeg}°`}
            </span>
            <input
              type="range"
              min={-15}
              max={15}
              value={config.servoTrimDeg}
              onChange={(e) =>
                onChangeConfig({ ...config, servoTrimDeg: Number(e.target.value) })
              }
              className="hw-fader w-40"
            />
          </div>
        </div>
      </div>
    </section>
  );
};
