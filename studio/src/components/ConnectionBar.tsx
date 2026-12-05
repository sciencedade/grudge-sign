import React from 'react';
import {
  Cpu,
  Download,
  Languages,
  RefreshCw,
  Send,
  Share2,
  Upload,
  Usb,
  WifiOff,
} from 'lucide-react';
import { Lang } from '../types/grudge';

interface Props {
  lang: Lang;
  onToggleLang: () => void;
  transportMode: 'mock' | 'usb';
  onSwitchMode: (mode: 'mock' | 'usb') => void;
  usbConnected: boolean;
  usbSupported: boolean;
  onConnectUsb: () => void;
  onDisconnectUsb: () => void;
  onPushAll: () => void;
  pushProgress: string | null;
  onSyncClock: () => void;
  onExportPack: () => void;
  onImportPack: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onExportPoster: () => void;
}

export const ConnectionBar: React.FC<Props> = ({
  lang,
  onToggleLang,
  transportMode,
  onSwitchMode,
  usbConnected,
  usbSupported,
  onConnectUsb,
  onDisconnectUsb,
  onPushAll,
  pushProgress,
  onSyncClock,
  onExportPack,
  onImportPack,
  onExportPoster,
}) => {
  const zh = lang === 'zh';

  return (
    <header className="sticky top-0 z-30 border-b border-black/15 bg-gradient-to-b from-[#EDEAE2]/95 to-[#E2DDD2]/95 shadow-[0_8px_20px_-10px_rgba(0,0,0,0.28)] backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="hw-keycap-dark flex h-10 w-10 items-center justify-center rounded-xl">
            <Cpu className="h-5 w-5 text-[#FF4D2E]" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-base font-extrabold tracking-tight text-[#17181C]">
                GrudgeSign <span className="font-semibold text-black/55">· 记仇翻牌上位机</span>
              </h1>
              <span className="rounded-md bg-[#17181C] px-2 py-0.5 font-mono text-[10px] font-bold text-[#F4F1EA] shadow-sm">
                v2.0 Pocket-Monolith
              </span>
              <span
                className={`hw-led ${
                  transportMode === 'mock'
                    ? 'hw-led-emerald'
                    : usbConnected
                      ? 'hw-led-orange'
                      : 'hw-led-off'
                }`}
                title={transportMode === 'mock' ? '3D Simulator Active' : 'USB Serial Status'}
              />
            </div>
            <p className="text-xs text-black/60">
              {zh
                ? '180° 机械墨水屏反社交门牌 · Three.js 实时实尺 3D 工作台 + 免安装 WebSerial'
                : '180° Electromechanical E-Ink Plaque · Three.js V2 3D Workbench + WebSerial'}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Recessed Mode Switcher Bay */}
          <div className="flex gap-1 rounded-xl border border-black/15 bg-[#D4CEC2] p-1 text-xs font-bold shadow-inner">
            <button
              type="button"
              onClick={() => onSwitchMode('mock')}
              className={`rounded-lg px-3 py-1.5 transition ${
                transportMode === 'mock'
                  ? 'hw-keycap-dark text-white'
                  : 'text-black/65 hover:text-black'
              }`}
            >
              {zh ? '3D 虚拟硬件' : 'Virtual 3D'}
            </button>
            <button
              type="button"
              onClick={() => onSwitchMode('usb')}
              className={`rounded-lg px-3 py-1.5 transition ${
                transportMode === 'usb'
                  ? 'hw-keycap-orange text-white'
                  : 'text-black/65 hover:text-black'
              }`}
            >
              {zh ? 'USB 真机' : 'USB Hardware'}
            </button>
          </div>

          {transportMode === 'usb' && (
            <>
              {!usbConnected ? (
                <button
                  type="button"
                  disabled={!usbSupported}
                  onClick={onConnectUsb}
                  className="hw-keycap-orange inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-bold disabled:opacity-40"
                >
                  <Usb className="h-3.5 w-3.5" />
                  {usbSupported
                    ? zh
                      ? '连接 ESP32-S3'
                      : 'Connect USB'
                    : zh
                      ? '需 Chrome/Edge'
                      : 'Chrome/Edge Only'}
                </button>
              ) : (
                <>
                  <button
                    type="button"
                    onClick={onSyncClock}
                    className="hw-keycap inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-semibold"
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    {zh ? '校时' : 'Sync Clock'}
                  </button>
                  <button
                    type="button"
                    onClick={onPushAll}
                    disabled={pushProgress !== null}
                    className="hw-keycap-dark inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-bold disabled:opacity-60"
                  >
                    <Send className="h-3.5 w-3.5 text-[#FF4D2E]" />
                    {pushProgress ?? (zh ? '一键烧录全部牌面与规则' : 'Flash All Cards & Rules')}
                  </button>
                  <button
                    type="button"
                    onClick={onDisconnectUsb}
                    className="hw-keycap inline-flex items-center gap-1 px-2.5 py-1.5 text-xs text-black/70"
                  >
                    <WifiOff className="h-3.5 w-3.5" />
                  </button>
                </>
              )}
            </>
          )}

          <button
            type="button"
            onClick={onExportPoster}
            className="hw-keycap inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-bold"
            title={zh ? '导出社交平台分享海报 PNG' : 'Export shareable poster PNG'}
          >
            <Share2 className="h-3.5 w-3.5 text-[#FF4D2E]" />
            {zh ? '晒图海报' : 'Poster'}
          </button>

          <button
            type="button"
            onClick={onExportPack}
            className="hw-keycap inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-semibold"
            title={zh ? '导出规则与牌面配置 JSON' : 'Export pack JSON'}
          >
            <Download className="h-3.5 w-3.5" />
            {zh ? '导出包' : 'Export'}
          </button>

          <label className="hw-keycap inline-flex cursor-pointer items-center gap-1 px-2.5 py-1.5 text-xs font-semibold">
            <Upload className="h-3.5 w-3.5" />
            {zh ? '导入包' : 'Import'}
            <input type="file" accept=".json" onChange={onImportPack} className="hidden" />
          </label>

          <button
            type="button"
            onClick={onToggleLang}
            className="hw-keycap inline-flex items-center gap-1 px-2.5 py-1.5 font-mono text-xs font-bold"
          >
            <Languages className="h-3.5 w-3.5" />
            {zh ? 'EN' : '中'}
          </button>
        </div>
      </div>
    </header>
  );
};
