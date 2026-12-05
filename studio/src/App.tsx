import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  CardDesign,
  DeviceStatus,
  DisturbanceEvent,
  Lang,
  PresetPack,
  RuleConfig,
  SerialLogEntry,
  SignState,
  makeSlotId,
} from './types/grudge';
import { PRESET_PACKS } from './data/presets';
import { MockGrudgeDevice, playWebAudioTone } from './protocol/mockDevice';
import { GrudgeSerialClient } from './protocol/serialClient';
import { EPD_HEIGHT, EPD_WIDTH, renderCardToCanvas } from './protocol/bitmapCodec';
import { ConnectionBar } from './components/ConnectionBar';
import { FlipSign3DPreview } from './components/FlipSign3DPreview';
import { CardStudioEditor } from './components/CardStudioEditor';
import { GrudgeRuleEditor } from './components/GrudgeRuleEditor';
import { LiveTelemetryPanel } from './components/LiveTelemetryPanel';

export function App() {
  const [lang, setLang] = useState<Lang>('zh');
  const [transportMode, setTransportMode] = useState<'mock' | 'usb'>('mock');
  const [activePresetId, setActivePresetId] = useState<string>(PRESET_PACKS[0].id);
  const [config, setConfig] = useState<RuleConfig>(() => structuredClone(PRESET_PACKS[0].config));
  const [cards, setCards] = useState<Record<string, CardDesign>>(() =>
    structuredClone(PRESET_PACKS[0].cards)
  );
  const [selectedSlot, setSelectedSlot] = useState<string>('BUSY_0');

  const mockRef = useRef<MockGrudgeDevice>(new MockGrudgeDevice(PRESET_PACKS[0].config));
  const [status, setStatus] = useState<DeviceStatus>(() => mockRef.current.getStatus(Date.now()));
  const [events, setEvents] = useState<DisturbanceEvent[]>([]);
  const [logs, setLogs] = useState<SerialLogEntry[]>([]);
  const [simApproachActive, setSimApproachActive] = useState(false);
  const [simDistanceCm, setSimDistanceCm] = useState(55);
  const [hiddenCleanToast, setHiddenCleanToast] = useState(false);

  const [usbConnected, setUsbConnected] = useState(false);
  const [pushProgress, setPushProgress] = useState<string | null>(null);
  const serialRef = useRef<GrudgeSerialClient | null>(null);

  const appendLog = useCallback((dir: SerialLogEntry['dir'], text: string) => {
    const ts = new Date().toLocaleTimeString([], { hour12: false });
    setLogs((prev) => [{ dir, text, ts }, ...prev].slice(0, 60));
  }, []);

  // Lazily initialize WebSerial client
  useEffect(() => {
    serialRef.current = new GrudgeSerialClient({
      onTelemetry: (patch) => {
        setStatus((prev) => ({ ...prev, ...patch }));
      },
      onGrudge: (evt) => {
        setEvents((prev) => [evt, ...prev].slice(0, 32));
      },
      onLog: appendLog,
      onDisconnect: () => {
        setUsbConnected(false);
        appendLog('evt', 'USB serial disconnected');
      },
    });
    return () => {
      void serialRef.current?.disconnect();
    };
  }, [appendLog]);

  // Virtual simulator loop (10 Hz)
  useEffect(() => {
    if (transportMode !== 'mock') return;
    const id = setInterval(() => {
      const dev = mockRef.current;
      dev.setRadarInput(simApproachActive, simDistanceCm);
      const res = dev.tick(Date.now());
      if (res.grudgeTriggered) {
        if (res.tone !== 'NONE') playWebAudioTone(res.tone);
        appendLog(
          'evt',
          JSON.stringify({
            evt: 'grudge',
            grudgeCount: dev.getStatus(Date.now()).grudgeCount,
            temper: res.temper,
          })
        );
      }
      if (res.hiddenFullRefresh) {
        setHiddenCleanToast(true);
        setTimeout(() => setHiddenCleanToast(false), 2600);
      }
      setStatus(dev.getStatus(Date.now()));
      setEvents([...dev.getEvents()]);
    }, 100);
    return () => clearInterval(id);
  }, [transportMode, simApproachActive, simDistanceCm, appendLog]);

  const activeSlotId = makeSlotId(status.effectiveState, status.grudgeTier);
  const activeCard = useMemo(() => {
    return cards[activeSlotId] ?? cards[selectedSlot] ?? Object.values(cards)[0];
  }, [cards, activeSlotId, selectedSlot]);

  const handleSelectPreset = async (preset: PresetPack) => {
    setActivePresetId(preset.id);
    const nextCfg = structuredClone(preset.config);
    const nextCards = structuredClone(preset.cards);
    setConfig(nextCfg);
    setCards(nextCards);
    mockRef.current.setConfig(nextCfg);
    appendLog('evt', `Loaded preset pack: ${preset.id}`);
    if (transportMode === 'usb' && usbConnected) {
      await serialRef.current?.pushConfig(nextCfg);
    }
  };

  const handleChangeConfig = async (next: RuleConfig) => {
    setConfig(next);
    mockRef.current.setConfig(next);
    setStatus(mockRef.current.getStatus(Date.now()));
    if (transportMode === 'usb' && usbConnected) {
      try {
        await serialRef.current?.pushConfig(next);
      } catch (err) {
        appendLog('rx', String(err));
      }
    }
  };

  const handleSelectState = async (s: SignState) => {
    mockRef.current.setOwnerState(s);
    setStatus(mockRef.current.getStatus(Date.now()));
    setSelectedSlot(makeSlotId(s, status.grudgeTier));
    if (transportMode === 'usb' && usbConnected) {
      await serialRef.current?.setState(s);
    }
  };

  const handleCycleState = async () => {
    const next = mockRef.current.cycleOwnerState();
    setStatus(mockRef.current.getStatus(Date.now()));
    setSelectedSlot(makeSlotId(next, status.grudgeTier));
    if (transportMode === 'usb' && usbConnected) {
      await serialRef.current?.setState(next);
    }
  };

  const handleForgive = async () => {
    mockRef.current.forgive();
    playWebAudioTone('CHIME');
    setStatus(mockRef.current.getStatus(Date.now()));
    if (transportMode === 'usb' && usbConnected) {
      await serialRef.current?.forgive();
    }
  };

  const handleToggleFlip = async () => {
    const nextOpen = !status.plaqueOpen;
    mockRef.current.setManualFlip(nextOpen);
    setStatus(mockRef.current.getStatus(Date.now()));
    if (transportMode === 'usb' && usbConnected) {
      await serialRef.current?.flip(nextOpen);
    }
  };

  const handleToggleMuted = async () => {
    const next = { ...config, muted: !config.muted };
    await handleChangeConfig(next);
  };

  const handleTogglePose = async () => {
    const next = {
      ...config,
      restingPose: config.restingPose === 'AMBUSH' ? 'ALWAYS_OPEN' : 'AMBUSH',
    } as RuleConfig;
    await handleChangeConfig(next);
  };

  const handleToggleSimApproach = async (active: boolean) => {
    setSimApproachActive(active);
    if (transportMode === 'usb' && usbConnected) {
      await serialRef.current?.sendCommand('sim_approach', {
        present: active,
        distanceCm: simDistanceCm,
      });
    }
  };

  const handleChangeDistance = (cm: number) => {
    setSimDistanceCm(cm);
    if (transportMode === 'mock') {
      mockRef.current.setRadarInput(simApproachActive, cm);
      setStatus(mockRef.current.getStatus(Date.now()));
    }
  };

  const handleConnectUsb = async () => {
    try {
      await serialRef.current?.connect();
      setUsbConnected(true);
      await serialRef.current?.ping();
      await serialRef.current?.getStatus();
    } catch (err) {
      appendLog('rx', String(err));
    }
  };

  const handlePushSingleCard = async (card: CardDesign, useDither: boolean) => {
    if (!serialRef.current?.isConnected) return;
    try {
      await serialRef.current.pushCardDesign(card, useDither);
      appendLog('tx', `Uploaded card ${card.slot}`);
    } catch (err) {
      appendLog('rx', String(err));
    }
  };

  const handlePushAll = async () => {
    if (!serialRef.current?.isConnected) return;
    const all = Object.values(cards);
    try {
      setPushProgress('Config...');
      await serialRef.current.pushConfig(config);
      for (let i = 0; i < all.length; i++) {
        setPushProgress(`${i + 1}/${all.length}`);
        await serialRef.current.pushCardDesign(all[i], Boolean(all[i].customImageDataUrl));
      }
      appendLog('tx', `Flashed ${all.length} cards + rules successfully`);
    } catch (err) {
      appendLog('rx', String(err));
    } finally {
      setPushProgress(null);
    }
  };

  const handleExportPack = () => {
    const payload = JSON.stringify({ config, cards }, null, 2);
    const blob = new Blob([payload], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `grudge-sign-pack-${activePresetId}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImportPack = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result)) as {
          config?: RuleConfig;
          cards?: Record<string, CardDesign>;
        };
        if (parsed.config) {
          setConfig(parsed.config);
          mockRef.current.setConfig(parsed.config);
        }
        if (parsed.cards) {
          setCards(parsed.cards);
        }
        appendLog('evt', `Imported pack from ${file.name}`);
      } catch (err) {
        appendLog('rx', `Import failed: ${String(err)}`);
      }
    };
    reader.readAsText(file);
  };

  const handleExportPoster = () => {
    const poster = document.createElement('canvas');
    poster.width = 920;
    poster.height = 520;
    const ctx = poster.getContext('2d');
    if (!ctx) return;

    ctx.fillStyle = '#F2EFE9';
    ctx.fillRect(0, 0, poster.width, poster.height);
    ctx.fillStyle = '#171717';
    ctx.fillRect(28, 28, poster.width - 56, 76);
    ctx.fillStyle = '#F4F1EA';
    ctx.font = '900 26px "Inter", "Noto Sans SC", sans-serif';
    ctx.fillText('GRUDGESIGN V2 · POCKET-MONOLITH', 52, 76);
    ctx.fillStyle = '#FF4D2E';
    ctx.font = '700 18px "JetBrains Mono", monospace';
    ctx.fillText(`TODAY GRUDGE #${status.grudgeCount}`, 670, 74);

    // Draw scaled E-Ink card in the center
    const cardCanvas = document.createElement('canvas');
    cardCanvas.width = EPD_WIDTH;
    cardCanvas.height = EPD_HEIGHT;
    renderCardToCanvas(cardCanvas, activeCard, status.grudgeCount, { drawLiveBadge: true });

    ctx.fillStyle = '#232323';
    ctx.fillRect(154, 134, 612, 276);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(cardCanvas, 164, 144, 592, 256);

    ctx.fillStyle = '#171717';
    ctx.font = '600 16px "JetBrains Mono", "Noto Sans SC", sans-serif';
    ctx.fillText(
      `STATE: ${status.effectiveState}  |  TIER: ${status.grudgeTier}  |  TEMPER: ${status.lastTemper}`,
      154,
      446
    );
    ctx.fillStyle = '#666666';
    ctx.font = '500 14px "JetBrains Mono", sans-serif';
    ctx.fillText('Open-Source ESP32-S3 + 2.9" E-Ink + 24GHz mmWave Radar · github.com/sciencedade/grudge-sign', 154, 476);

    const a = document.createElement('a');
    a.href = poster.toDataURL('image/png');
    a.download = `grudge-sign-${activeCard.slot}.png`;
    a.click();
  };

  return (
    <div className="desk-surface min-h-screen pb-16">
      <ConnectionBar
        lang={lang}
        onToggleLang={() => setLang((l) => (l === 'zh' ? 'en' : 'zh'))}
        transportMode={transportMode}
        onSwitchMode={setTransportMode}
        usbConnected={usbConnected}
        usbSupported={GrudgeSerialClient.isSupported()}
        onConnectUsb={() => void handleConnectUsb()}
        onDisconnectUsb={() => void serialRef.current?.disconnect()}
        onPushAll={() => void handlePushAll()}
        pushProgress={pushProgress}
        onSyncClock={() => void serialRef.current?.syncTime()}
        onExportPack={handleExportPack}
        onImportPack={handleImportPack}
        onExportPoster={handleExportPoster}
      />

      <main className="mx-auto mt-6 max-w-7xl space-y-6 px-4">
        <FlipSign3DPreview
          lang={lang}
          status={status}
          activeCard={activeCard}
          triggerDistanceCm={config.triggerDistanceCm}
          simApproachActive={simApproachActive}
          onToggleSimApproach={(a) => void handleToggleSimApproach(a)}
          onChangeDistance={handleChangeDistance}
          onCycleState={() => void handleCycleState()}
          onSelectState={(s) => void handleSelectState(s)}
          onForgive={() => void handleForgive()}
          onToggleFlip={() => void handleToggleFlip()}
          onToggleMuted={() => void handleToggleMuted()}
          onTogglePose={() => void handleTogglePose()}
          hiddenCleanToast={hiddenCleanToast}
        />

        <GrudgeRuleEditor
          lang={lang}
          config={config}
          presets={PRESET_PACKS}
          activePresetId={activePresetId}
          onSelectPreset={(p) => void handleSelectPreset(p)}
          onChangeConfig={(c) => void handleChangeConfig(c)}
        />

        <CardStudioEditor
          lang={lang}
          cards={cards}
          selectedSlot={selectedSlot}
          onSelectSlot={setSelectedSlot}
          onUpdateCard={(c) => setCards((prev) => ({ ...prev, [c.slot]: c }))}
          onPushSingleCard={(c, d) => void handlePushSingleCard(c, d)}
          usbConnected={transportMode === 'usb' && usbConnected}
          grudgeCountPreview={status.grudgeCount}
        />

        <LiveTelemetryPanel
          lang={lang}
          status={status}
          events={events}
          logs={logs}
        />
      </main>
    </div>
  );
}

export default App;
