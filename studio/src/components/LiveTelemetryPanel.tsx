import React from 'react';
import { Activity, Terminal } from 'lucide-react';
import { DeviceStatus, DisturbanceEvent, Lang, SerialLogEntry } from '../types/grudge';

interface Props {
  lang: Lang;
  status: DeviceStatus;
  events: DisturbanceEvent[];
  logs: SerialLogEntry[];
  onSendRawCommand?: (jsonLine: string) => void;
}

export const LiveTelemetryPanel: React.FC<Props> = ({
  lang,
  status,
  events,
  logs,
}) => {
  const zh = lang === 'zh';

  return (
    <section className="hw-chassis grid grid-cols-1 gap-4 p-5 sm:p-6 lg:grid-cols-12">
      <span className="hw-screw pointer-events-none absolute left-3 top-3" />
      <span className="hw-screw pointer-events-none absolute right-3 top-3" />
      <span className="hw-screw pointer-events-none absolute bottom-3 left-3" />
      <span className="hw-screw pointer-events-none absolute bottom-3 right-3" />

      {/* Grudge Timeline Ledger */}
      <div className="hw-subpanel p-4 lg:col-span-6">
        <div className="mb-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity className="h-4 w-4 text-[#FF4D2E]" />
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-black/80">
              {zh ? '今日记仇小本本 (打扰日志)' : 'Today Disturbance Ledger'}
            </h3>
          </div>
          <span className="rounded bg-[#FF4D2E]/15 px-2 py-0.5 font-mono text-xs font-bold text-[#FF4D2E]">
            {events.length} {zh ? '条记录' : 'events'}
          </span>
        </div>

        {events.length === 0 ? (
          <div className="rounded-xl border border-dashed border-black/20 bg-black/[0.03] py-8 text-center text-xs text-black/50">
            {zh
              ? '今天暂时风平浪静。点击上方「模拟有人靠近停留」试试触发记仇！'
              : 'Peaceful so far today. Trigger an approach above to test grudge logging!'}
          </div>
        ) : (
          <div className="max-h-52 space-y-1.5 overflow-y-auto pr-1">
            {events.map((ev) => (
              <div
                key={ev.id}
                className="flex items-center justify-between rounded-lg border border-black/10 bg-white px-3 py-1.5 font-mono text-[11px] shadow-sm"
              >
                <span className="text-black/55">{ev.timeLabel}</span>
                <span className="font-bold text-[#FF4D2E]">#{ev.grudgeAfter}</span>
                <span>{ev.distanceCm > 0 ? `${ev.distanceCm}cm` : 'RADAR'}</span>
                <span className="rounded bg-black/5 px-1.5 py-0.5 font-bold">{ev.effectiveState}</span>
                <span className="text-black/65">{ev.temper}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recessed Dark Serial NDJSON Console */}
      <div className="hw-well p-4 text-zinc-200 lg:col-span-6">
        <div className="mb-3 flex items-center justify-between border-b border-white/10 pb-2">
          <div className="flex items-center gap-2">
            <Terminal className="h-4 w-4 text-[#FF4D2E]" />
            <h3 className="font-mono text-xs font-bold uppercase tracking-wider text-zinc-300">
              {zh ? 'USB NDJSON 串口监视器' : 'USB NDJSON Console'}
            </h3>
          </div>
          <span className="font-mono text-[10px] text-zinc-400">
            PARTIAL REFRESHES: {status.partialRefreshCount}
          </span>
        </div>
        <div className="h-48 space-y-1 overflow-y-auto font-mono text-[11px]">
          {logs.length === 0 ? (
            <div className="text-zinc-500">
              {zh ? '// 等待串口或虚拟事件输出...' : '// Waiting for serial or virtual telemetry...'}
            </div>
          ) : (
            logs.slice(0, 40).map((entry, idx) => (
              <div key={idx} className="break-all leading-relaxed">
                <span className="mr-1.5 text-zinc-500">{entry.ts}</span>
                <span
                  className={`mr-1.5 font-bold ${
                    entry.dir === 'tx'
                      ? 'text-sky-400'
                      : entry.dir === 'evt'
                        ? 'text-[#FF4D2E]'
                        : 'text-emerald-400'
                  }`}
                >
                  [{entry.dir.toUpperCase()}]
                </span>
                <span>{entry.text}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </section>
  );
};
