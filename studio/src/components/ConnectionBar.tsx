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
    <header className="sticky top-0 z-30 border-b border-black/10 bg-[#F2EFE9]/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#171717] text-[#F4F1EA] shadow-sm">
            <Cpu className="h-5 w-5 text-[#FF4D2E]" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-base font-bold tracking-tight text-[#171717]">
                GrudgeSign <span className="font-normal text-black/50">· 记仇翻牌上位机</span>
              </h1>
              <span className="rounded bg-[#171717] px-1.5 py-0.5 font-mono text-[10px] font-semibold text-[#F4F1EA]">
                v1.0
              </span>
            </div>
            <p className="text-xs text-black/55">
              {zh
                ? '180° 机械墨水屏反社交门牌 · 免安装 WebSerial + 3D 虚拟模拟器'
                : '180° Electromechanical E-Ink Plaque · WebSerial + 3D Simulator'}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Mode Switcher */}
          <div className="flex rounded-lg border border-black/15 bg-[#E7E3DA] p-0.5 text-xs font-medium">
            <button
              type="button"
              onClick={() => onSwitchMode('mock')}
              className={`rounded-md px-2.5 py-1 transition ${
                transportMode === 'mock'
                  ? 'bg-[#171717] text-white shadow-sm'
                  : 'text-black/70 hover:text-black'
              }`}
            >
              {zh ? '3D 虚拟硬件' : 'Virtual Sim'}
            </button>
            <button
              type="button"
              onClick={() => onSwitchMode('usb')}
              className={`rounded-md px-2.5 py-1 transition ${
                transportMode === 'usb'
                  ? 'bg-[#FF4D2E] text-white shadow-sm'
                  : 'text-black/70 hover:text-black'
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
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#FF4D2E] px-3 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-[#e54023] disabled:opacity-40"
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
                    className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1.5 text-xs font-medium hover:bg-black/5"
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    {zh ? '校时' : 'Sync Clock'}
                  </button>
                  <button
                    type="button"
                    onClick={onPushAll}
                    disabled={pushProgress !== null}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-[#171717] px-3 py-1.5 text-xs font-semibold text-white hover:bg-black disabled:opacity-60"
                  >
                    <Send className="h-3.5 w-3.5 text-[#FF4D2E]" />
                    {pushProgress ?? (zh ? '一键烧录全部牌面与规则' : 'Flash All Cards & Rules')}
                  </button>
                  <button
                    type="button"
                    onClick={onDisconnectUsb}
                    className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1.5 text-xs text-black/70 hover:bg-black/5"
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
            className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1.5 text-xs font-medium hover:bg-black/5"
            title={zh ? '导出社交平台分享海报 PNG' : 'Export shareable poster PNG'}
          >
            <Share2 className="h-3.5 w-3.5 text-[#FF4D2E]" />
            {zh ? '晒图海报' : 'Poster'}
          </button>

          <button
            type="button"
            onClick={onExportPack}
            className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1.5 text-xs font-medium hover:bg-black/5"
            title={zh ? '导出规则与牌面配置 JSON' : 'Export pack JSON'}
          >
            <Download className="h-3.5 w-3.5" />
            {zh ? '导出包' : 'Export'}
          </button>

          <label className="inline-flex cursor-pointer items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1.5 text-xs font-medium hover:bg-black/5">
            <Upload className="h-3.5 w-3.5" />
            {zh ? '导入包' : 'Import'}
            <input type="file" accept=".json" onChange={onImportPack} className="hidden" />
          </label>

          <button
            type="button"
            onClick={onToggleLang}
            className="inline-flex items-center gap-1 rounded-lg border border-black/15 bg-white px-2.5 py-1.5 font-mono text-xs font-semibold hover:bg-black/5"
          >
            <Languages className="h-3.5 w-3.5" />
            {zh ? 'EN' : '中'}
          </button>
        </div>
      </div>
    </header>
  );
};
