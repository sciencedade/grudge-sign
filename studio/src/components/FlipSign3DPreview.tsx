import React, { useState } from 'react';
import {
  BatteryCharging,
  Box,
  DoorClosed,
  Eye,
  HeartHandshake,
  Layers,
  Monitor,
  Radar,
  RefreshCcw,
  RotateCw,
  Scan,
  Volume2,
  VolumeX,
  Zap,
} from 'lucide-react';
import {
  ALL_STATES,
  CardDesign,
  DeviceStatus,
  Lang,
  SignState,
} from '../types/grudge';
import { playServoWhir, playSwitchClick } from '../protocol/mockDevice';
import { CameraPreset, GrudgeSign3DCanvas, HardwareVariant, MountMode } from './GrudgeSign3DCanvas';

interface Props {
  lang: Lang;
  status: DeviceStatus;
  activeCard: CardDesign;
  triggerDistanceCm: number;
  simApproachActive: boolean;
  onToggleSimApproach: (active: boolean) => void;
  onChangeDistance: (cm: number) => void;
  onCycleState: () => void;
  onSelectState: (s: SignState) => void;
  onForgive: () => void;
  onToggleFlip: () => void;
  onToggleMuted: () => void;
  onTogglePose: () => void;
  hiddenCleanToast: boolean;
}

const STATE_LABELS: Record<SignState, { zh: string; en: string; activeClass: string; led: string }> = {
  PETTABLE: { zh: '可撸', en: 'PETTABLE', activeClass: 'hw-keycap-emerald', led: 'hw-led-emerald' },
  BUSY: { zh: '在忙', en: 'BUSY', activeClass: 'hw-keycap-dark ring-2 ring-amber-400/70', led: 'hw-led-amber' },
  DO_NOT_DISTURB: { zh: '别烦', en: 'DND', activeClass: 'hw-keycap-orange', led: 'hw-led-orange' },
  DEAD: { zh: '已死', en: 'DEAD', activeClass: 'hw-keycap-dark', led: 'hw-led-orange' },
};

const CAM_LABELS: { id: CameraPreset; zh: string; en: string }[] = [
  { id: 'iso', zh: '轴测', en: 'Iso' },
  { id: 'front', zh: '正视', en: 'Front' },
  { id: 'side', zh: '侧视', en: 'Side' },
  { id: 'rear', zh: '背部', en: 'Rear' },
];

export const FlipSign3DPreview: React.FC<Props> = ({
  lang,
  status,
  activeCard,
  triggerDistanceCm,
  simApproachActive,
  onToggleSimApproach,
  onChangeDistance,
  onCycleState,
  onSelectState,
  onForgive,
  onToggleFlip,
  onToggleMuted,
  onTogglePose,
  hiddenCleanToast,
}) => {
  const zh = lang === 'zh';
  const [cameraPreset, setCameraPreset] = useState<CameraPreset>('iso');
  const [mountMode, setMountMode] = useState<MountMode>('desk');
  const [hardwareVariant, setHardwareVariant] = useState<HardwareVariant>('radar');
  const [xrayMode, setXrayMode] = useState(false);
  const [explodedMode, setExplodedMode] = useState(false);

  const clickSfx = () => {
    if (!status.muted) playSwitchClick();
  };

  const flipWithSfx = () => {
    if (!status.muted) {
      playSwitchClick();
      playServoWhir(status.lastTemper);
    }
    onToggleFlip();
  };

  const isOpen = status.plaqueOpen;
  const openDeg = status.effectiveState === 'DEAD' && isOpen ? 160 : 180;
  const inRange = simApproachActive && status.distanceCm <= triggerDistanceCm;

  return (
    <section className="hw-chassis p-5 sm:p-6">
      {/* Subtle machined corner screw accents */}
      <span className="hw-screw pointer-events-none absolute left-3 top-3" />
      <span className="hw-screw pointer-events-none absolute right-3 top-3" />
      <span className="hw-screw pointer-events-none absolute bottom-3 left-3" />
      <span className="hw-screw pointer-events-none absolute bottom-3 right-3" />

      {/* Header Telemetry & Deck Mode Row */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3 px-2">
        <div className="flex flex-wrap items-center gap-2.5">
          <span className={`hw-led ${isOpen ? 'hw-led-orange' : 'hw-led-emerald'}`} />
          <h2 className="text-sm font-extrabold uppercase tracking-wider text-[#1A1B1E]">
            {zh ? 'V2 实尺立体工作台 · Pocket-Monolith' : 'V2 3D Hardware Workbench · Pocket-Monolith'}
          </h2>
          <span className="rounded-md border border-black/15 bg-[#1B1D22] px-2 py-0.5 font-mono text-[10px] font-bold text-[#F4F1EA]">
            {hardwareVariant === 'battery' ? '126×57×29.5mm · 53µA' : '126×57×21.5mm · 24GHz'}
          </span>
          {/* Hardware Edition Switcher Pill */}
          <div className="flex gap-1 rounded-lg border border-black/15 bg-[#D4CEC2] p-0.5 text-[11px] font-bold shadow-inner">
            <button
              type="button"
              onClick={() => {
                clickSfx();
                setHardwareVariant('radar');
              }}
              className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 transition ${
                hardwareVariant === 'radar' ? 'hw-keycap-dark text-white' : 'text-black/65 hover:text-black'
              }`}
            >
              <Zap className="h-3 w-3 text-[#FF4D2E]" />
              {zh ? 'USB 雷达版' : 'USB Radar'}
            </button>
            <button
              type="button"
              onClick={() => {
                clickSfx();
                setHardwareVariant('battery');
                setMountMode('door');
              }}
              className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 transition ${
                hardwareVariant === 'battery' ? 'hw-keycap-emerald text-white' : 'text-black/65 hover:text-black'
              }`}
            >
              <BatteryCharging className="h-3 w-3" />
              {zh ? '无线电池挂门版' : 'Battery Mod'}
            </button>
          </div>
          <span className="rounded-md border border-black/15 bg-black/5 px-2 py-0.5 font-mono text-[11px] font-semibold text-black/75">
            {status.restingPose === 'AMBUSH'
              ? zh
                ? '伏击模式 · 靠近翻牌'
                : 'AMBUSH MODE'
              : zh
                ? '常亮模式'
                : 'ALWAYS OPEN'}
          </span>
          {hiddenCleanToast && (
            <span className="rounded-md bg-emerald-700 px-2 py-0.5 font-mono text-[10px] font-bold text-white shadow-sm">
              {zh ? '合盖悄悄全刷清残影 ✓' : 'Hidden E-Ink Refresh ✓'}
            </span>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <button
            type="button"
            onClick={() => {
              clickSfx();
              onTogglePose();
            }}
            className="hw-keycap inline-flex items-center gap-1.5 px-3 py-1.5 font-semibold"
          >
            <Eye className="h-3.5 w-3.5 text-[#FF4D2E]" />
            {status.restingPose === 'AMBUSH'
              ? zh
                ? '切为常亮'
                : 'Always-Open'
              : zh
                ? '切为伏击'
                : 'Ambush'}
          </button>
          <button
            type="button"
            onClick={onToggleMuted}
            className="hw-keycap inline-flex items-center gap-1.5 px-3 py-1.5 font-semibold"
          >
            {status.muted ? (
              <VolumeX className="h-3.5 w-3.5 text-black/45" />
            ) : (
              <Volume2 className="h-3.5 w-3.5 text-[#FF4D2E]" />
            )}
            {status.muted ? (zh ? '已静音' : 'Muted') : zh ? '音效开' : 'SFX On'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        {/* Interactive WebGL PBR 3D Hardware Viewport */}
        <div className="hw-well relative flex min-h-[450px] flex-col overflow-hidden lg:col-span-7 lg:min-h-[500px]">
          {/* Recessed Instrument Top Telemetry Strip */}
          <div className="z-10 flex flex-wrap items-center justify-between gap-2 border-b border-white/10 bg-[#14161A]/90 px-3.5 py-2 backdrop-blur-sm">
            <div className="flex flex-wrap items-center gap-3 font-mono text-[11px] text-zinc-300">
              <span className="flex items-center gap-1.5">
                <span className={`hw-led ${isOpen ? 'hw-led-orange' : 'hw-led-off'}`} />
                SERVO: <strong className="text-white">{isOpen ? `${openDeg}°` : '0°'}</strong>
              </span>
              <span className="text-zinc-600">|</span>
              <span>
                TEMPER: <strong className="text-amber-300">{status.lastTemper}</strong>
              </span>
              <span className="text-zinc-600">|</span>
              <span>
                {hardwareVariant === 'battery' ? 'AM312 PIR: ' : 'RADAR: '}
                <strong className={inRange ? 'text-[#FF4D2E]' : 'text-emerald-400'}>
                  {status.distanceCm}cm
                </strong>
              </span>
              {hardwareVariant === 'battery' && (
                <>
                  <span className="text-zinc-600">|</span>
                  <span className="text-emerald-400">BAT: 3.94V 82% · 53µA</span>
                </>
              )}
            </div>

            <div className="flex items-center gap-1.5 font-mono text-[11px] font-bold">
              <span className="rounded bg-[#FF4D2E]/20 px-2 py-0.5 text-[#FF6B4A] ring-1 ring-[#FF4D2E]/40">
                {zh ? `今日记仇 #${status.grudgeCount}` : `GRUDGE #${status.grudgeCount}`}
              </span>
            </div>
          </div>

          {/* 3D Canvas Area */}
          <div className="relative flex-1">
            <GrudgeSign3DCanvas
              lang={lang}
              status={status}
              activeCard={activeCard}
              triggerDistanceCm={triggerDistanceCm}
              simApproachActive={simApproachActive}
              cameraPreset={cameraPreset}
              mountMode={mountMode}
              hardwareVariant={hardwareVariant}
              xrayMode={xrayMode}
              explodedMode={explodedMode}
              onToggleFlip={flipWithSfx}
              onCycleState={() => {
                clickSfx();
                onCycleState();
              }}
              onForgive={() => {
                clickSfx();
                onForgive();
              }}
            />

            {/* Floating Camera & Hardware Inspection Dock */}
            <div className="pointer-events-none absolute inset-x-3 bottom-3 flex flex-wrap items-center justify-between gap-2">
              <div className="pointer-events-auto flex items-center gap-1 rounded-xl border border-white/10 bg-[#14161AE6] p-1 shadow-lg backdrop-blur">
                {CAM_LABELS.map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    onClick={() => {
                      clickSfx();
                      setCameraPreset(c.id);
                    }}
                    className={`rounded-lg px-2.5 py-1 font-mono text-[10px] font-bold transition ${
                      cameraPreset === c.id
                        ? 'bg-[#FF4D2E] text-white shadow'
                        : 'text-zinc-300 hover:bg-white/10 hover:text-white'
                    }`}
                  >
                    {zh ? c.zh : c.en}
                  </button>
                ))}
              </div>

              <div className="pointer-events-auto flex flex-wrap items-center gap-1.5 rounded-xl border border-white/10 bg-[#14161AE6] p-1 shadow-lg backdrop-blur">
                <button
                  type="button"
                  onClick={() => {
                    clickSfx();
                    setMountMode((m) => (m === 'desk' ? 'door' : 'desk'));
                  }}
                  className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-mono text-[10px] font-bold transition ${
                    mountMode === 'door'
                      ? 'bg-[#E8542A] text-white'
                      : 'bg-white/10 text-zinc-200 hover:bg-white/20'
                  }`}
                >
                  {mountMode === 'desk' ? (
                    <Monitor className="h-3 w-3" />
                  ) : (
                    <DoorClosed className="h-3 w-3" />
                  )}
                  {mountMode === 'desk' ? (zh ? '桌面底座' : 'Desk') : zh ? '挂门背扣' : 'Door'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    clickSfx();
                    setXrayMode((v) => !v);
                  }}
                  className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-mono text-[10px] font-bold transition ${
                    xrayMode ? 'bg-sky-500 text-white' : 'text-zinc-300 hover:bg-white/10'
                  }`}
                >
                  <Scan className="h-3 w-3" />
                  {zh ? '透视 X-Ray' : 'X-Ray'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    clickSfx();
                    setExplodedMode((v) => !v);
                  }}
                  className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-mono text-[10px] font-bold transition ${
                    explodedMode ? 'bg-amber-500 text-black' : 'text-zinc-300 hover:bg-white/10'
                  }`}
                >
                  <Layers className="h-3 w-3" />
                  {zh ? '爆炸拆解' : 'Explode'}
                </button>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between border-t border-white/10 bg-[#14161A] px-3.5 py-1.5 font-mono text-[10px] text-zinc-400">
            <span>
              {zh
                ? '🖱 拖拽旋转 3D 模型 · 滚轮缩放 · 直接点击翻牌或左侧黑/红实体按键'
                : 'Drag to orbit · Scroll to zoom · Click 3D wing or left tactile buttons'}
            </span>
            <span className="hidden items-center gap-1 text-zinc-500 sm:inline-flex">
              <Box className="h-3 w-3" /> Three.js PBR
            </span>
          </div>
        </div>

        {/* Right Tactile Hardware Console */}
        <div className="flex flex-col justify-between gap-4 lg:col-span-5">
          {/* Owner State Extruded Keycaps */}
          <div className="hw-subpanel p-4">
            <div className="mb-2.5 flex items-center justify-between">
              <span className="text-xs font-extrabold uppercase tracking-wider text-black/65">
                {zh ? '主状态机械按键组' : 'Owner State Keycaps'}
              </span>
              <span className="rounded bg-black/5 px-2 py-0.5 font-mono text-[10px] font-bold text-black/65">
                {zh
                  ? `输出: ${STATE_LABELS[status.effectiveState].zh}`
                  : `EFF: ${status.effectiveState}`}
              </span>
            </div>
            <div className="grid grid-cols-4 gap-2">
              {ALL_STATES.map((st) => {
                const active = status.state === st;
                return (
                  <button
                    key={st}
                    type="button"
                    onClick={() => {
                      clickSfx();
                      onSelectState(st);
                    }}
                    className={`flex flex-col items-center justify-center gap-1.5 px-2 py-2.5 text-xs font-extrabold ${
                      active ? STATE_LABELS[st].activeClass : 'hw-keycap text-black/75'
                    }`}
                  >
                    <span className={`hw-led ${active ? STATE_LABELS[st].led : 'hw-led-off'}`} />
                    <span>{zh ? STATE_LABELS[st].zh : STATE_LABELS[st].en}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* 24GHz mmWave Proximity Simulation Bay */}
          <div className="hw-subpanel p-4">
            <div className="mb-2 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Radar className={`h-4 w-4 ${inRange ? 'text-[#FF4D2E]' : 'text-black/55'}`} />
                <span className="text-xs font-extrabold text-black/80">
                  {zh ? '24GHz 雷达靠近与停留防误触' : '24GHz Radar & Dwell Gate'}
                </span>
              </div>
              <span className="rounded bg-[#1B1D22] px-2 py-0.5 font-mono text-xs font-bold text-[#FF4D2E]">
                {status.distanceCm} cm
              </span>
            </div>

            <input
              type="range"
              min={15}
              max={240}
              value={status.distanceCm}
              onChange={(e) => onChangeDistance(Number(e.target.value))}
              className="hw-fader mb-3 w-full"
            />

            {/* Dwell Progress Bar */}
            <div className="mb-3 flex items-center gap-2">
              <span className="font-mono text-[10px] font-semibold text-black/55">DWELL</span>
              <div className="h-2 flex-1 overflow-hidden rounded-full bg-black/15 shadow-inner">
                <div
                  className="h-full bg-[#FF4D2E] transition-all duration-100"
                  style={{ width: `${Math.round(status.dwellProgress * 100)}%` }}
                />
              </div>
              <span className="w-8 text-right font-mono text-[10px] font-bold text-black/70">
                {Math.round(status.dwellProgress * 100)}%
              </span>
            </div>

            <div className="grid grid-cols-2 gap-2.5">
              <button
                type="button"
                onClick={() => {
                  clickSfx();
                  onToggleSimApproach(!simApproachActive);
                }}
                className={`px-3 py-2.5 text-xs font-extrabold ${
                  simApproachActive ? 'hw-keycap-orange' : 'hw-keycap-dark'
                }`}
              >
                {simApproachActive
                  ? zh
                    ? '⏹ 访客离开（合盖）'
                    : '⏹ Visitor Leave'
                  : zh
                    ? '▶ 模拟有人靠近停留'
                    : '▶ Simulate Approach'}
              </button>
              <button
                type="button"
                onClick={flipWithSfx}
                className="hw-keycap inline-flex items-center justify-center gap-1.5 px-3 py-2.5 text-xs font-bold"
              >
                <RotateCw className="h-3.5 w-3.5 text-[#FF4D2E]" />
                {zh ? '手动试翻牌' : 'Manual Flip'}
              </button>
            </div>
          </div>

          {/* Grudge Tier LED Meter & Forgive Key */}
          <div className="hw-subpanel flex items-center justify-between gap-3 p-4">
            <div>
              <div className="text-xs font-extrabold text-black/80">
                {zh
                  ? `记仇怒气阶梯：Tier ${status.grudgeTier}`
                  : `Grudge Tier: ${status.grudgeTier} / 3`}
              </div>
              <div className="mt-2 flex gap-1.5 rounded-lg bg-[#1A1C21] p-1.5 shadow-inner">
                {[0, 1, 2, 3].map((t) => {
                  const lit = t <= status.grudgeTier && (status.grudgeCount > 0 || t === 0);
                  return (
                    <span
                      key={t}
                      className={`h-2.5 w-9 rounded-sm transition ${
                        lit
                          ? t >= 2
                            ? 'bg-[#FF4D2E] shadow-[0_0_8px_#FF4D2E]'
                            : 'bg-amber-400 shadow-[0_0_6px_#FBBF24]'
                          : 'bg-zinc-700'
                      }`}
                    />
                  );
                })}
              </div>
            </div>
            <button
              type="button"
              onClick={() => {
                clickSfx();
                onForgive();
              }}
              className="hw-keycap-emerald inline-flex items-center gap-1.5 px-3.5 py-2.5 text-xs font-extrabold"
            >
              <HeartHandshake className="h-4 w-4" />
              {zh ? '原谅清零' : 'Forgive'}
            </button>
          </div>

          {/* Physical Micro-Switch Shortcut Strip */}
          <div className="flex items-center justify-between rounded-xl border border-black/10 bg-black/5 px-3 py-2 text-[11px] text-black/65">
            <span>
              {zh
                ? '真实实体键：左侧 -X 灰键切状态，橙键原谅清零'
                : '3D Physical Switches: left -X side buttons'}
            </span>
            <button
              type="button"
              onClick={() => {
                clickSfx();
                onCycleState();
              }}
              className="hw-keycap inline-flex items-center gap-1 px-2 py-1 font-mono text-[10px] font-bold"
            >
              <RefreshCcw className="h-3 w-3" />
              BTN1
            </button>
          </div>
        </div>
      </div>
    </section>
  );
};
