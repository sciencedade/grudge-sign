import { describe, expect, it } from 'vitest';
import {
  RAW_BITMAP_BYTES,
  atkinsonDither,
  crc32Hex,
  rleDecode,
  rleEncode,
} from '../protocol/bitmapCodec';
import { MockGrudgeDevice } from '../protocol/mockDevice';
import { DEFAULT_CONFIG, PRESET_PACKS } from '../data/presets';

describe('GrudgeSign Bitmap Codec & Cross-Language Parity', () => {
  it('matches canonical PackBits RLE & IEEE CRC32 vector from docs/protocol.md', () => {
    const raw = new Uint8Array([
      0xff, 0xff, 0xff, 0xff, 0xff, 0x00, 0xaa, 0x55, 0x00, 0x00, 0x00, 0x00,
    ]);
    const expectedRle = new Uint8Array([0x82, 0xff, 0x02, 0x00, 0xaa, 0x55, 0x81, 0x00]);

    const rle = rleEncode(raw);
    expect(Array.from(rle)).toEqual(Array.from(expectedRle));

    const decoded = rleDecode(rle, 64);
    expect(Array.from(decoded)).toEqual(Array.from(raw));
    expect(crc32Hex(raw)).toBe('91c08b2a');
  });

  it('roundtrips full 296x128 4736-byte buffers cleanly', () => {
    const raw = new Uint8Array(RAW_BITMAP_BYTES);
    for (let i = 0; i < raw.length; i++) {
      raw[i] = i % 100 < 40 ? 0xff : (i * 17) & 0xff;
    }
    const rle = rleEncode(raw);
    expect(rle.length).toBeLessThan(raw.length);
    const back = rleDecode(rle, RAW_BITMAP_BYTES);
    expect(back.length).toBe(RAW_BITMAP_BYTES);
    expect(crc32Hex(back)).toBe(crc32Hex(raw));
  });

  it('performs Atkinson 1-bit dithering cleanly to 0 or 255', () => {
    const gray = new Float32Array(16).fill(127);
    const out = atkinsonDither(gray, 4, 4);
    expect(out.every((v) => v === 0 || v === 255)).toBe(true);
  });
});

describe('MockGrudgeDevice & Preset Packs', () => {
  it('ships 5 complete preset packs with all 16 State x Tier slots', () => {
    expect(PRESET_PACKS.length).toBe(5);
    for (const pack of PRESET_PACKS) {
      expect(Object.keys(pack.cards).length).toBe(16);
    }
  });

  it('enforces dwell filter, ambush flip, linger penalty, and hidden anti-ghost refresh', () => {
    const cfg = structuredClone(DEFAULT_CONFIG);
    cfg.dwellMs = 1000;
    cfg.cooldownMs = 3000;
    cfg.lingerPenaltyMs = 2000;
    cfg.closeDelayMs = 1500;
    cfg.fullRefreshInterval = 2;

    const dev = new MockGrudgeDevice(cfg);
    dev.setOwnerState('BUSY');

    // Too far -> no trigger
    dev.setRadarInput(true, 180);
    expect(dev.tick(100).grudgeTriggered).toBe(false);

    // Enter range at t=1000
    dev.setRadarInput(true, 50);
    expect(dev.tick(1000).grudgeTriggered).toBe(false);
    expect(dev.tick(1500).grudgeTriggered).toBe(false);

    // Dwell passed at t=2100 -> grudge #1, opens plaque
    const r1 = dev.tick(2100);
    expect(r1.grudgeTriggered).toBe(true);
    expect(dev.getStatus(2100).plaqueOpen).toBe(true);
    expect(dev.getStatus(2100).grudgeCount).toBe(1);

    // Linger until t=4200 -> grudge #2
    const r2 = dev.tick(4200);
    expect(r2.grudgeTriggered).toBe(true);
    expect(dev.getStatus(4200).grudgeCount).toBe(2);

    // Leave at t=4500 -> closes at t=6100 and triggers hidden full refresh (partial=2 == interval 2)
    dev.setRadarInput(false, 220);
    dev.tick(4500);
    const rClose = dev.tick(6100);
    expect(dev.getStatus(6100).plaqueOpen).toBe(false);
    expect(rClose.hiddenFullRefresh).toBe(true);
  });
});
