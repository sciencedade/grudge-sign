import React, { useEffect, useRef, useState } from 'react';
import { ImagePlus, Send, Sparkles, Trash2 } from 'lucide-react';
import {
  ALL_STATES,
  ALL_TIERS,
  CardBorderStyle,
  CardDesign,
  Lang,
  SignState,
  makeSlotId,
} from '../types/grudge';
import {
  EPD_HEIGHT,
  EPD_WIDTH,
  canvasToEpdBitmap,
  renderCardToCanvas,
  rleEncode,
} from '../protocol/bitmapCodec';

interface Props {
  lang: Lang;
  cards: Record<string, CardDesign>;
  selectedSlot: string;
  onSelectSlot: (slot: string) => void;
  onUpdateCard: (card: CardDesign) => void;
  onPushSingleCard: (card: CardDesign, useDither: boolean) => void;
  usbConnected: boolean;
  grudgeCountPreview: number;
}

const STATE_NAMES: Record<SignState, { zh: string; en: string }> = {
  PETTABLE: { zh: '可撸', en: 'Pettable' },
  BUSY: { zh: '在忙', en: 'Busy' },
  DO_NOT_DISTURB: { zh: '别烦', en: 'DND' },
  DEAD: { zh: '已死', en: 'Dead' },
};

const KAOMOJI_STAMPS = [
  '(｡･ω･｡)ﾉ',
  '(￣ー￣)',
  '(¬_¬)',
  '(╬ಠ益ಠ)',
  '(╯°□°）╯︵ ┻━┻',
  '(×_×)',
  '†┏┛墓┗┓†',
  '(=^･ω･^=)',
];

export const CardStudioEditor: React.FC<Props> = ({
  lang,
  cards,
  selectedSlot,
  onSelectSlot,
  onUpdateCard,
  onPushSingleCard,
  usbConnected,
  grudgeCountPreview,
}) => {
  const zh = lang === 'zh';
  const card = cards[selectedSlot] ?? Object.values(cards)[0];
  const previewRef = useRef<HTMLCanvasElement | null>(null);
  const [useDither, setUseDither] = useState(true);
  const [rleSize, setRleSize] = useState(0);

  useEffect(() => {
    const canvas = previewRef.current;
    if (!canvas || !card) return;
    const finalize = () => {
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      const raw = canvasToEpdBitmap(ctx, Boolean(card.customImageDataUrl && useDither));
      setRleSize(rleEncode(raw).length);
    };

    if (card.customImageDataUrl) {
      const img = new Image();
      img.onload = () => {
        renderCardToCanvas(canvas, card, grudgeCountPreview, {
          drawLiveBadge: true,
          customImage: img,
        });
        finalize();
      };
      img.src = card.customImageDataUrl;
    } else {
      renderCardToCanvas(canvas, card, grudgeCountPreview, { drawLiveBadge: true });
      finalize();
    }
  }, [card, grudgeCountPreview, useDither]);

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !card) return;
    const reader = new FileReader();
    reader.onload = () => {
      onUpdateCard({ ...card, customImageDataUrl: String(reader.result) });
    };
    reader.readAsDataURL(file);
  };

  if (!card) return null;

  return (
    <div className="space-y-4 rounded-2xl border border-black/10 bg-[#F6F4EF] p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-bold text-[#171717]">
            {zh ? '2.9" 墨水屏牌面像素工坊 (296×128)' : '2.9" E-Ink Card Studio (296×128)'}
          </h3>
          <p className="text-xs text-black/55">
            {zh
              ? '支持任意中文、颜文字、涂鸦与图片抖动二值化，压缩后通过 USB 下发'
              : 'Supports any CJK font, kaomoji & Atkinson-dithered images over RLE+CRC32'}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded bg-black/5 px-2 py-1 font-mono text-[11px] text-black/60">
            RLE: {rleSize} / 4736 B
          </span>
          <button
            type="button"
            disabled={!usbConnected}
            onClick={() => onPushSingleCard(card, Boolean(card.customImageDataUrl && useDither))}
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#171717] px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-black disabled:opacity-40"
          >
            <Send className="h-3.5 w-3.5 text-[#FF4D2E]" />
            {zh ? '推送此牌面到真机' : 'Push Card to Device'}
          </button>
        </div>
      </div>

      {/* 4x4 Slot Matrix Selector */}
      <div className="rounded-xl border border-black/10 bg-white p-3">
        <div className="mb-2 text-xs font-bold text-black/60">
          {zh ? '选择要编辑的「状态 × 记仇阶梯」牌槽 (共 16 张)' : 'Select State × Grudge Tier Slot (16 total)'}
        </div>
        <div className="grid grid-cols-4 gap-1.5">
          {ALL_STATES.map((st) => (
            <div key={st} className="space-y-1">
              <div className="text-center font-mono text-[10px] font-bold text-black/50">
                {zh ? STATE_NAMES[st].zh : STATE_NAMES[st].en}
              </div>
              {ALL_TIERS.map((tier) => {
                const slot = makeSlotId(st, tier);
                const c = cards[slot];
                const active = selectedSlot === slot;
                return (
                  <button
                    key={slot}
                    type="button"
                    onClick={() => onSelectSlot(slot)}
                    className={`w-full truncate rounded-md border px-2 py-1 text-left text-[11px] transition ${
                      active
                        ? 'border-[#FF4D2E] bg-[#FF4D2E]/10 font-bold text-[#171717]'
                        : 'border-black/10 bg-[#F9F8F5] text-black/70 hover:bg-black/5'
                    }`}
                  >
                    <span className="mr-1 font-mono text-[9px] text-black/40">T{tier}</span>
                    {c?.title ?? slot}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      </div>

      {/* Live 1-bit Canvas + Form Controls */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div className="flex flex-col items-center justify-center rounded-xl border border-black/10 bg-[#E7E3DA] p-4 lg:col-span-6">
          <div className="w-full max-w-[444px] rounded-lg border-4 border-[#232323] bg-[#F4F1EA] p-2 shadow-md">
            <canvas
              ref={previewRef}
              width={EPD_WIDTH}
              height={EPD_HEIGHT}
              className="eink-canvas w-full rounded-sm"
            />
          </div>
          <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
            <label className="inline-flex cursor-pointer items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1 text-xs font-medium hover:bg-black/5">
              <ImagePlus className="h-3.5 w-3.5 text-[#FF4D2E]" />
              {zh ? '导入底图 (Atkinson 抖动)' : 'Import Image (Dither)'}
              <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" />
            </label>
            {card.customImageDataUrl && (
              <button
                type="button"
                onClick={() => onUpdateCard({ ...card, customImageDataUrl: undefined })}
                className="inline-flex items-center gap-1 rounded-lg border border-red-300 bg-red-50 px-2.5 py-1 text-xs text-red-700 hover:bg-red-100"
              >
                <Trash2 className="h-3.5 w-3.5" />
                {zh ? '清除底图' : 'Clear Image'}
              </button>
            )}
          </div>
        </div>

        <div className="space-y-3 rounded-xl border border-black/10 bg-white p-4 lg:col-span-6">
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="mb-1 block text-[11px] font-bold text-black/60">
                {zh ? '主标题' : 'Headline'}
              </label>
              <input
                type="text"
                value={card.title}
                onChange={(e) => onUpdateCard({ ...card, title: e.target.value })}
                className="w-full rounded-lg border border-black/15 px-2.5 py-1.5 text-sm font-bold outline-none focus:border-[#FF4D2E]"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-bold text-black/60">
                {zh ? '颜文字 / 表情' : 'Kaomoji'}
              </label>
              <input
                type="text"
                value={card.kaomoji}
                onChange={(e) => onUpdateCard({ ...card, kaomoji: e.target.value })}
                className="w-full rounded-lg border border-black/15 px-2.5 py-1.5 font-mono text-xs outline-none focus:border-[#FF4D2E]"
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-1">
            {KAOMOJI_STAMPS.map((k) => (
              <button
                key={k}
                type="button"
                onClick={() => onUpdateCard({ ...card, kaomoji: k })}
                className="rounded border border-black/10 bg-[#F6F4EF] px-1.5 py-0.5 font-mono text-[10px] hover:border-[#FF4D2E]"
              >
                {k}
              </button>
            ))}
          </div>

          <div>
            <label className="mb-1 block text-[11px] font-bold text-black/60">
              {zh ? '记仇副文案' : 'Grudge Subtitle'}
            </label>
            <input
              type="text"
              value={card.subtitle}
              onChange={(e) => onUpdateCard({ ...card, subtitle: e.target.value })}
              className="w-full rounded-lg border border-black/15 px-2.5 py-1.5 text-xs outline-none focus:border-[#FF4D2E]"
            />
          </div>

          <div>
            <label className="mb-1 block text-[11px] font-bold text-black/60">
              {zh ? '底部状态小字' : 'Footer Note'}
            </label>
            <input
              type="text"
              value={card.footerNote}
              onChange={(e) => onUpdateCard({ ...card, footerNote: e.target.value })}
              className="w-full rounded-lg border border-black/15 px-2.5 py-1.5 font-mono text-xs outline-none focus:border-[#FF4D2E]"
            />
          </div>

          <div className="grid grid-cols-3 gap-2 pt-1">
            <div>
              <label className="mb-1 block text-[11px] font-bold text-black/60">
                {zh ? '字号' : 'Title px'}
              </label>
              <input
                type="number"
                min={16}
                max={48}
                value={card.titleSize}
                onChange={(e) => onUpdateCard({ ...card, titleSize: Number(e.target.value) })}
                className="w-full rounded-lg border border-black/15 px-2 py-1 font-mono text-xs"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-bold text-black/60">
                {zh ? '边框' : 'Border'}
              </label>
              <select
                value={card.border}
                onChange={(e) =>
                  onUpdateCard({ ...card, border: e.target.value as CardBorderStyle })
                }
                className="w-full rounded-lg border border-black/15 px-2 py-1 text-xs"
              >
                <option value="DOUBLE">DOUBLE</option>
                <option value="SOLID">SOLID</option>
                <option value="DASHED">DASHED</option>
                <option value="NONE">NONE</option>
              </select>
            </div>
            <div className="flex flex-col justify-end gap-1 text-xs">
              <label className="flex cursor-pointer items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={card.invert}
                  onChange={(e) => onUpdateCard({ ...card, invert: e.target.checked })}
                  className="accent-[#171717]"
                />
                <span>{zh ? '黑底反白' : 'Invert'}</span>
              </label>
              <label className="flex cursor-pointer items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={card.showGrudgeBadge}
                  onChange={(e) => onUpdateCard({ ...card, showGrudgeBadge: e.target.checked })}
                  className="accent-[#FF4D2E]"
                />
                <span>{zh ? '实时记仇角标' : 'Live Badge'}</span>
              </label>
            </div>
          </div>

          {card.customImageDataUrl && (
            <label className="flex items-center gap-2 text-xs text-black/70">
              <input
                type="checkbox"
                checked={useDither}
                onChange={(e) => setUseDither(e.target.checked)}
                className="accent-[#FF4D2E]"
              />
              <Sparkles className="h-3.5 w-3.5 text-[#FF4D2E]" />
              {zh ? '启用 Atkinson 经典墨水屏抖动' : 'Enable Atkinson 1-bit dithering'}
            </label>
          )}
        </div>
      </div>
    </div>
  );
};
