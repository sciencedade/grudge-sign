import {
  CardDesign,
  DeviceStatus,
  DisturbanceEvent,
  RuleConfig,
  SignState,
} from '../types/grudge';
import {
  EPD_HEIGHT,
  EPD_WIDTH,
  RAW_BITMAP_BYTES,
  canvasToEpdBitmap,
  crc32Hex,
  renderCardToCanvas,
  rleEncode,
  uint8ToBase64,
} from './bitmapCodec';

export interface SerialClientCallbacks {
  onTelemetry?: (status: Partial<DeviceStatus>) => void;
  onGrudge?: (evt: DisturbanceEvent) => void;
  onLog?: (dir: 'tx' | 'rx' | 'evt', text: string) => void;
  onDisconnect?: () => void;
}

interface PendingReq {
  resolve: (data: Record<string, unknown>) => void;
  reject: (err: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

/**
 * Chromium WebSerial NDJSON client for GrudgeSign ESP32-S3 hardware.
 */
export class GrudgeSerialClient {
  private port: SerialPort | null = null;
  private reader: ReadableStreamDefaultReader<Uint8Array> | null = null;
  private writer: WritableStreamDefaultWriter<Uint8Array> | null = null;
  private reading = false;
  private nextId = 1;
  private pending = new Map<number, PendingReq>();
  private callbacks: SerialClientCallbacks;

  constructor(callbacks: SerialClientCallbacks = {}) {
    this.callbacks = callbacks;
  }

  static isSupported(): boolean {
    return typeof navigator !== 'undefined' && 'serial' in navigator;
  }

  get isConnected(): boolean {
    return this.port !== null && this.writer !== null;
  }

  async connect(): Promise<void> {
    if (!GrudgeSerialClient.isSupported()) {
      throw new Error('WebSerial is not supported in this browser. Use Chrome or Edge.');
    }
    if (!navigator.serial) {
      throw new Error('WebSerial is not supported in this browser. Use Chrome or Edge.');
    }
    const serial = navigator.serial;
    const port = await serial.requestPort({
      filters: [{ usbVendorId: 0x303a }], // Espressif ESP32-S3 native USB CDC
    }).catch(() => serial.requestPort());

    await port.open({ baudRate: 115200 });
    this.port = port;
    this.writer = port.writable ? port.writable.getWriter() : null;
    this.startReadLoop();
    await this.syncTime();
  }

  async disconnect(): Promise<void> {
    this.reading = false;
    try {
      await this.reader?.cancel();
    } catch {
      // ignore
    }
    try {
      this.writer?.releaseLock();
    } catch {
      // ignore
    }
    try {
      await this.port?.close();
    } catch {
      // ignore
    }
    this.reader = null;
    this.writer = null;
    this.port = null;
    this.callbacks.onDisconnect?.();
  }

  private async startReadLoop(): Promise<void> {
    const readable = this.port?.readable;
    if (!readable) return;
    this.reading = true;
    const decoder = new TextDecoder();
    this.reader = readable.getReader();
    let buffer = '';

    try {
      while (this.reading) {
        const { value, done } = await this.reader.read();
        if (done) break;
        if (!value) continue;
        buffer += decoder.decode(value, { stream: true });
        let nl = buffer.indexOf('\n');
        while (nl !== -1) {
          const line = buffer.slice(0, nl).trim();
          buffer = buffer.slice(nl + 1);
          if (line.length > 0) {
            this.handleLine(line);
          }
          nl = buffer.indexOf('\n');
        }
      }
    } catch {
      if (this.reading) {
        this.callbacks.onDisconnect?.();
      }
    }
  }

  private handleLine(line: string): void {
    let obj: Record<string, unknown>;
    try {
      obj = JSON.parse(line) as Record<string, unknown>;
    } catch {
      return;
    }

    if (typeof obj.evt === 'string') {
      this.callbacks.onLog?.('evt', line);
      if (obj.evt === 'telemetry') {
        this.callbacks.onTelemetry?.({
          distanceCm: Number(obj.distanceCm ?? 0),
          present: Boolean(obj.present),
          dwellProgress: Number(obj.dwellProgress ?? 0),
          plaqueOpen: Boolean(obj.plaqueOpen),
          grudgeCount: Number(obj.grudgeCount ?? 0),
          state: obj.state as SignState,
          effectiveState: obj.effectiveState as SignState,
          grudgeTier: Number(obj.grudgeTier ?? 0) as 0 | 1 | 2 | 3,
        });
      } else if (obj.evt === 'grudge') {
        this.callbacks.onGrudge?.({
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
          timeLabel: new Date().toLocaleTimeString([], { hour12: false }),
          distanceCm: 0,
          grudgeAfter: Number(obj.grudgeCount ?? 0),
          effectiveState: obj.effectiveState as SignState,
          temper: (obj.temper as DisturbanceEvent['temper']) ?? 'GENTLE',
        });
      }
      return;
    }

    this.callbacks.onLog?.('rx', line);
    const id = typeof obj.id === 'number' ? obj.id : -1;
    const req = this.pending.get(id);
    if (req) {
      clearTimeout(req.timer);
      this.pending.delete(id);
      if (obj.ok) {
        req.resolve(obj);
      } else {
        req.reject(new Error(String(obj.message ?? obj.error ?? 'Device error')));
      }
    }
  }

  async sendCommand(cmd: string, payload: Record<string, unknown> = {}): Promise<Record<string, unknown>> {
    if (!this.writer) throw new Error('Serial device not connected');
    const id = this.nextId++;
    const line = JSON.stringify({ id, cmd, ...payload }) + '\n';
    this.callbacks.onLog?.('tx', line.trim());
    const encoded = new TextEncoder().encode(line);

    const promise = new Promise<Record<string, unknown>>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`Timeout waiting for ${cmd}`));
      }, 4000);
      this.pending.set(id, { resolve, reject, timer });
    });

    await this.writer.write(encoded);
    return promise;
  }

  async ping(): Promise<Record<string, unknown>> {
    return this.sendCommand('ping');
  }

  async getStatus(): Promise<Record<string, unknown>> {
    return this.sendCommand('status');
  }

  async setState(state: SignState): Promise<Record<string, unknown>> {
    return this.sendCommand('set_state', { state });
  }

  async forgive(): Promise<Record<string, unknown>> {
    return this.sendCommand('forgive');
  }

  async flip(open: boolean): Promise<Record<string, unknown>> {
    return this.sendCommand('flip', { open });
  }

  async syncTime(): Promise<Record<string, unknown>> {
    const now = new Date();
    return this.sendCommand('sync_time', {
      epochSec: Math.floor(now.getTime() / 1000),
      tzOffsetMin: -now.getTimezoneOffset(),
    });
  }

  async pushConfig(config: RuleConfig): Promise<Record<string, unknown>> {
    return this.sendCommand('set_config', { config });
  }

  async pushCardBitmap(
    slot: string,
    rawBitmap: Uint8Array,
    showGrudgeBadge: boolean
  ): Promise<void> {
    if (rawBitmap.length !== RAW_BITMAP_BYTES) {
      throw new Error(`Expected ${RAW_BITMAP_BYTES} raw bytes`);
    }
    const rle = rleEncode(rawBitmap);
    const crc = crc32Hex(rawBitmap);

    await this.sendCommand('card_begin', {
      slot,
      rawLen: RAW_BITMAP_BYTES,
      rleLen: rle.length,
      crc32: crc,
      showGrudgeBadge,
    });

    const chunkSize = 384;
    let seq = 0;
    for (let off = 0; off < rle.length; off += chunkSize) {
      const slice = rle.subarray(off, Math.min(rle.length, off + chunkSize));
      await this.sendCommand('card_chunk', {
        slot,
        seq: seq++,
        data: uint8ToBase64(slice),
      });
    }

    await this.sendCommand('card_commit', { slot });
  }

  async pushCardDesign(card: CardDesign, smudgeDither = false): Promise<void> {
    const canvas = document.createElement('canvas');
    canvas.width = EPD_WIDTH;
    canvas.height = EPD_HEIGHT;
    renderCardToCanvas(canvas, card, 0, { drawLiveBadge: false });
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('2D canvas unavailable');
    const raw = canvasToEpdBitmap(ctx, smudgeDither);
    await this.pushCardBitmap(card.slot, raw, card.showGrudgeBadge);
  }
}
