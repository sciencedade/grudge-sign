import React, { useEffect, useRef } from 'react';
import {
  Eye,
  HeartHandshake,
  Radar,
  RefreshCcw,
  RotateCw,
  Volume2,
  VolumeX,
} from 'lucide-react';
import {
  ALL_STATES,
  CardDesign,
  DeviceStatus,
  Lang,
  ServoTemper,
  SignState,
} from '../types/grudge';
import { EPD_HEIGHT, EPD_WIDTH, renderCardToCanvas } from '../protocol/bitmapCodec';

interface Props {
  lang: Lang;
  status: DeviceStatus;
  activeCard: CardDesign;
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

const STATE_LABELS: Record<SignState, { zh: string; en: string; color: string }> = {
  PETTABLE: { zh: '可撸', en: 'PETTABLE', color: 'bg-emerald-600 text-white' },
  BUSY: { zh: '在忙', en: 'BUSY', color: 'bg-amber-600 text-white' },
  DO_NOT_DISTURB: { zh: '别烦', en: 'DND', color: 'bg-[#FF4D2E] text-white' },
  DEAD: { zh: '已死', en: 'DEAD', color: 'bg-[#171717] text-white' },
};

function getFlipDuration(temper: ServoTemper): string {
  switch (temper) {
    case 'GENTLE':
      return '700ms cubic-bezier(0.25, 0.8, 0.25, 1)';
    case 'BRISK':
      return '320ms cubic-bezier(0.22, 1, 0.36, 1)';
    case 'SLAM':
      return '180ms cubic-bezier(0.2, 1.4, 0.4, 1)';
    case 'JITTER':
      return '200ms cubic-bezier(0.3, 1.5, 0.5, 1)';
    case 'PEEK':
      return '650ms cubic-bezier(0.35, 0.1, 0.2, 1)';
    case 'FLOP_DEAD':
      return '900ms cubic-bezier(0.4, 0, 0.2, 1)';
  }
}

export const FlipSign3DPreview: React.FC<Props> = ({
  lang,
  status,
  activeCard,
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
  const epdCanvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = epdCanvasRef.current;
    if (!canvas) return;
    if (activeCard.customImageDataUrl) {
      const img = new Image();
      img.onload = () => {
        renderCardToCanvas(canvas, activeCard, status.grudgeCount, {
          drawLiveBadge: true,
          customImage: img,
        });
      };
      img.src = activeCard.customImageDataUrl;
    } else {
      renderCardToCanvas(canvas, activeCard, status.grudgeCount, { drawLiveBadge: true });
    }
  }, [activeCard, status.grudgeCount]);

  // Plaque rotation: 0 deg = closed down covering body; 180 deg = flipped UP exposing E-Ink!
  // We hinge along the top of the base box so closed = rotateX(0deg) and open = rotateX(180deg)
  const isOpen = status.plaqueOpen;
  const openDeg = status.effectiveState === 'DEAD' && isOpen ? 162 : 180;
  const rotateExpr = isOpen ? `rotateX(${openDeg}deg)` : 'rotateX(0deg)';

  return (
    <section className="rounded-2xl border border-black/10 bg-[#EAE6DC] p-5 shadow-sm">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="inline-block h-2.5 w-2.5 rounded-full bg-[#FF4D2E]" />
          <h2 className="text-sm font-bold uppercase tracking-wider text-black/80">
            {zh ? '实时 3D 翻牌模拟器' : 'Live 3D Flip-Sign Simulator'}
          </h2>
          <span className="rounded bg-black/10 px-2 py-0.5 font-mono text-[11px] font-semibold">
            {status.restingPose === 'AMBUSH'
              ? zh
                ? '伏击模式 · 靠近才翻'
                : 'AMBUSH MODE'
              : zh
                ? '常亮模式'
                : 'ALWAYS OPEN'}
          </span>
          {hiddenCleanToast && (
            <span className="rounded bg-emerald-700 px-2 py-0.5 font-mono text-[10px] text-white">
              {zh ? '合盖悄悄全刷清残影 ✓' : 'Hidden E-Ink Anti-Ghost Refresh ✓'}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2 text-xs">
          <button
            type="button"
            onClick={onTogglePose}
            className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1 font-medium hover:bg-black/5"
          >
            <Eye className="h-3.5 w-3.5" />
            {status.restingPose === 'AMBUSH'
              ? zh
                ? '切为常亮'
                : 'Switch Always-Open'
              : zh
                ? '切为伏击翻牌'
                : 'Switch Ambush'}
          </button>
          <button
            type="button"
            onClick={onToggleMuted}
            className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1 font-medium hover:bg-black/5"
          >
            {status.muted ? (
              <VolumeX className="h-3.5 w-3.5 text-black/50" />
            ) : (
              <Volume2 className="h-3.5 w-3.5 text-[#FF4D2E]" />
            )}
            {status.muted ? (zh ? '已静音' : 'Muted') : zh ? '蜂鸣开' : 'Audio On'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        {/* 3D Plaque Stage */}
        <div className="relative flex min-h-[340px] flex-col items-center justify-end overflow-hidden rounded-xl border border-black/10 bg-gradient-to-b from-[#DFDBD0] via-[#E9E5DC] to-[#D4CFC3] pb-7 pt-24 lg:col-span-7">
          {/* Top Status Pill */}
          <div className="absolute left-3 top-3 flex items-center gap-2 font-mono text-[11px] text-black/60">
            <span>SERVO: {isOpen ? `${openDeg}° OPEN` : '0° AMBUSH'}</span>
            <span>·</span>
            <span>TEMPER: {status.lastTemper}</span>
          </div>
          <div className="absolute right-3 top-3 flex items-center gap-1.5 font-mono text-xs font-bold">
            <span className="rounded bg-[#171717] px-2 py-0.5 text-[#F4F1EA]">
              {zh ? `今日记仇 ${status.grudgeCount} 次` : `GRUDGE #${status.grudgeCount}`}
            </span>
          </div>

          {/* Hardware Assembly Container */}
          <div className="perspective-scene relative flex flex-col items-center">
            {/* Base Housing + Hinge Towers */}
            <div className="relative h-[168px] w-[348px] rounded-xl border-2 border-[#2A2A2A] bg-[#232323] shadow-2xl">
              {/* Left & Right Hinge Knuckles + Body Buttons */}
              <div className="absolute -top-3 left-0 flex h-8 w-[34px] items-center justify-center rounded-t-lg border-2 border-[#2A2A2A] bg-[#2D2D2D]">
                <div className="h-2.5 w-2.5 rounded-full bg-[#FF4D2E]" title="MG90S Servo Shaft" />
              </div>
              <div className="absolute -top-3 right-0 flex h-8 w-[34px] items-center justify-center gap-1 rounded-t-lg border-2 border-[#2A2A2A] bg-[#2D2D2D]">
                <button
                  type="button"
                  onClick={onCycleState}
                  title={zh ? '机身实体按键1：切换状态' : 'Physical Button 1: Cycle State'}
                  className="h-2.5 w-2.5 rounded-full bg-zinc-400 transition hover:bg-white active:scale-90"
                />
                <button
                  type="button"
                  onClick={onForgive}
                  title={zh ? '机身实体按键2：原谅清零' : 'Physical Button 2: Forgive'}
                  className="h-2.5 w-2.5 rounded-full bg-amber-400 transition hover:bg-amber-200 active:scale-90"
                />
              </div>

              {/* Inner Cavity (ESP32-S3 recessed silhouette visible when open) */}
              <div className="mx-9 mt-2 flex h-[96px] flex-col items-center justify-center rounded-lg border border-white/10 bg-[#181818] px-4 text-center">
                <span className="font-mono text-[10px] tracking-widest text-white/30">
                  GRUDGESIGN · ESP32-S3 CORE
                </span>
                <span className="mt-1 font-mono text-[10px] text-white/25">
                  {isOpen
                    ? zh
                      ? '翻牌已弹起 ↑'
                      : 'PLAQUE DEPLOYED ↑'
                    : zh
                      ? '待机合盖中'
                      : 'PLAQUE FOLDED'}
                </span>
              </div>

              {/* Unobstructed Lower 24GHz mmWave Radar Chin */}
              <div className="relative mx-6 mt-2 flex h-[44px] items-center justify-between overflow-hidden rounded-lg border border-white/10 bg-[#1B1B1B] px-4">
                <div className="flex items-center gap-2">
                  <div className="relative flex h-6 w-6 items-center justify-center">
                    {status.present && (
                      <span className="animate-radar-ring absolute inset-0 rounded-full border border-[#FF4D2E]" />
                    )}
                    <Radar
                      className={`h-4 w-4 ${
                        status.present ? 'text-[#FF4D2E]' : 'text-zinc-500'
                      }`}
                    />
                  </div>
                  <div>
                    <div className="font-mono text-[10px] font-semibold text-zinc-200">
                      24GHz mmWave CHIN · {status.distanceCm} cm
                    </div>
                    <div className="h-1.5 w-32 overflow-hidden rounded-full bg-zinc-800">
                      <div
                        className="h-full bg-[#FF4D2E] transition-all duration-100"
                        style={{ width: `${Math.round(status.dwellProgress * 100)}%` }}
                      />
                    </div>
                  </div>
                </div>
                <span
                  className={`rounded px-1.5 py-0.5 font-mono text-[10px] font-bold ${
                    status.present
                      ? 'bg-[#FF4D2E]/20 text-[#FF4D2E]'
                      : 'bg-zinc-800 text-zinc-400'
                  }`}
                >
                  {status.present ? 'TARGET' : 'CLEAR'}
                </span>
              </div>

              {/* 180-deg Rotating Flip Plaque Wing hinged at top edge */}
              <div
                className={`preserve-3d absolute left-[35px] top-[3px] h-[112px] w-[278px] origin-top ${
                  isOpen && status.lastTemper === 'JITTER' ? 'animate-jitter-open' : ''
                }`}
                style={{
                  transform: rotateExpr,
                  transition: `transform ${getFlipDuration(status.lastTemper)}`,
                }}
              >
                {/* Closed Front Face (0 deg): Minimalist Matte Backplate */}
                <div className="backface-hidden absolute inset-0 flex flex-col items-center justify-center rounded-lg border-2 border-[#3C3C3C] bg-gradient-to-br from-[#2B2B2B] to-[#1D1D1D] shadow-lg">
                  <div className="mb-1 h-1 w-14 rounded-full bg-white/10" />
                  <span className="font-mono text-xs font-bold tracking-[0.22em] text-zinc-400">
                    GRUDGESIGN
                  </span>
                  <span className="mt-1 font-mono text-[9px] text-zinc-500">
                    {zh ? '靠近触发 180° 翻牌' : 'APPROACH TO FLIP 180°'}
                  </span>
                </div>

                {/* Open Front Face (180 deg): Rotated so text is upright when flipped UP */}
                <div
                  className="backface-hidden absolute inset-0 flex items-center justify-center rounded-lg border-2 border-[#3C3C3C] bg-[#2B2B2B] p-1.5 shadow-xl"
                  style={{ transform: 'rotateX(180deg)' }}
                >
                  <div className="h-full w-full overflow-hidden rounded border border-black/30 bg-[#F4F1EA] p-1 shadow-inner">
                    <canvas
                      ref={epdCanvasRef}
                      width={EPD_WIDTH}
                      height={EPD_HEIGHT}
                      className="eink-canvas h-full w-full rounded-[2px] object-contain"
                    />
                  </div>
                </div>
              </div>
            </div>

            {/* Subtle Desk Stand Shadow */}
            <div className="mt-2 h-2.5 w-[280px] rounded-full bg-black/20 blur-[2px]" />
          </div>
        </div>

        {/* Interactive Controls */}
        <div className="flex flex-col justify-between gap-4 rounded-xl border border-black/10 bg-[#F6F4EF] p-4 lg:col-span-5">
          <div>
            <div className="mb-2 flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-black/60">
                {zh ? '主人当前状态（按键或点选）' : 'Owner State'}
              </span>
              <span className="font-mono text-[11px] text-black/50">
                {zh ? `生效: ${STATE_LABELS[status.effectiveState].zh}` : `EFF: ${status.effectiveState}`}
              </span>
            </div>
            <div className="grid grid-cols-4 gap-1.5">
              {ALL_STATES.map((st) => {
                const active = status.state === st;
                return (
                  <button
                    key={st}
                    type="button"
                    onClick={() => onSelectState(st)}
                    className={`rounded-lg px-2 py-2 text-xs font-bold transition ${
                      active
                        ? `${STATE_LABELS[st].color} shadow-sm`
                        : 'border border-black/10 bg-white text-black/70 hover:bg-black/5'
                    }`}
                  >
                    {zh ? STATE_LABELS[st].zh : STATE_LABELS[st].en}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Radar Proximity Simulation */}
          <div className="rounded-xl border border-black/10 bg-white p-3">
            <div className="mb-2 flex items-center justify-between">
              <span className="text-xs font-bold text-black/80">
                {zh ? '模拟访客靠近测试' : 'Simulate Visitor Approach'}
              </span>
              <span className="font-mono text-xs font-bold text-[#FF4D2E]">
                {status.distanceCm} cm
              </span>
            </div>
            <input
              type="range"
              min={15}
              max={240}
              value={status.distanceCm}
              onChange={(e) => onChangeDistance(Number(e.target.value))}
              className="mb-3 w-full accent-[#FF4D2E]"
            />
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => onToggleSimApproach(!simApproachActive)}
                className={`rounded-lg px-3 py-2 text-xs font-bold transition ${
                  simApproachActive
                    ? 'bg-[#FF4D2E] text-white shadow-sm'
                    : 'bg-[#171717] text-white hover:bg-black'
                }`}
              >
                {simApproachActive
                  ? zh
                    ? '⏹ 访客离开（停止靠近）'
                    : '⏹ Visitor Leave'
                  : zh
                    ? '▶ 模拟有人靠近并停留'
                    : '▶ Simulate Approach'}
              </button>
              <button
                type="button"
                onClick={onToggleFlip}
                className="inline-flex items-center justify-center gap-1 rounded-lg border border-black/15 bg-[#F2EFE9] px-3 py-2 text-xs font-semibold hover:bg-black/10"
              >
                <RotateCw className="h-3.5 w-3.5" />
                {zh ? '手动试翻牌' : 'Manual Flip'}
              </button>
            </div>
          </div>

          {/* Forgive & Tier Meter */}
          <div className="flex items-center justify-between gap-3 rounded-xl border border-black/10 bg-white p-3">
            <div>
              <div className="text-xs font-bold text-black/80">
                {zh
                  ? `记仇怒气阶梯：Tier ${status.grudgeTier}`
                  : `Grudge Tier: ${status.grudgeTier} / 3`}
              </div>
              <div className="mt-1 flex gap-1">
                {[0, 1, 2, 3].map((t) => (
                  <span
                    key={t}
                    className={`h-2 w-8 rounded-full ${
                      t <= status.grudgeTier ? 'bg-[#FF4D2E]' : 'bg-black/10'
                    }`}
                  />
                ))}
              </div>
            </div>
            <button
              type="button"
              onClick={onForgive}
              className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-600/30 bg-emerald-50 px-3 py-2 text-xs font-bold text-emerald-800 transition hover:bg-emerald-100"
            >
              <HeartHandshake className="h-4 w-4" />
              {zh ? '原谅清零' : 'Forgive'}
            </button>
          </div>

          <div className="flex items-center justify-between text-[11px] text-black/50">
            <span>
              {zh
                ? '提示：点击右侧黑壳上的圆点可体验机身实体双按键'
                : 'Tip: Click the two dots on the right hinge tower for body buttons'}
            </span>
            <button
              type="button"
              onClick={onCycleState}
              className="inline-flex items-center gap-1 font-mono text-black/70 hover:text-black"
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
