import { CardDesign } from '../types/grudge';

export const EPD_WIDTH = 296;
export const EPD_HEIGHT = 128;
export const EPD_STRIDE = EPD_WIDTH / 8; // 37 bytes per row
export const RAW_BITMAP_BYTES = EPD_STRIDE * EPD_HEIGHT; // 4736 bytes

const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) {
      c = (c & 1) !== 0 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[i] = c >>> 0;
  }
  return table;
})();

export function crc32(data: Uint8Array): number {
  let crc = 0xffffffff;
  for (let i = 0; i < data.length; i++) {
    crc = CRC_TABLE[(crc ^ data[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

export function crc32Hex(data: Uint8Array): string {
  return crc32(data).toString(16).padStart(8, '0');
}

/**
 * PackBits-style RLE matching firmware/lib/grudge_core/bitmap_codec.cpp:
 * - 0x00..0x7F: literal run of (ctrl + 1) bytes
 * - 0x80..0xFF: repeat next byte (ctrl - 0x80 + 3) times, max 130
 */
export function rleEncode(raw: Uint8Array): Uint8Array {
  const out: number[] = [];
  let i = 0;
  while (i < raw.length) {
    let run = 1;
    while (i + run < raw.length && run < 130 && raw[i + run] === raw[i]) {
      run++;
    }
    if (run >= 3) {
      out.push(0x80 | (run - 3));
      out.push(raw[i]);
      i += run;
    } else {
      const litStart = i;
      let litLen = 0;
      while (i < raw.length && litLen < 128) {
        let ahead = 1;
        while (i + ahead < raw.length && ahead < 3 && raw[i + ahead] === raw[i]) {
          ahead++;
        }
        if (ahead >= 3) break;
        i++;
        litLen++;
      }
      out.push(litLen - 1);
      for (let k = 0; k < litLen; k++) {
        out.push(raw[litStart + k]);
      }
    }
  }
  return new Uint8Array(out);
}

export function rleDecode(encoded: Uint8Array, maxOutLen = RAW_BITMAP_BYTES): Uint8Array {
  const out: number[] = [];
  let i = 0;
  while (i < encoded.length) {
    const ctrl = encoded[i++];
    if ((ctrl & 0x80) !== 0) {
      const count = (ctrl & 0x7f) + 3;
      if (i >= encoded.length) throw new Error('Truncated RLE repeat byte');
      const val = encoded[i++];
      if (out.length + count > maxOutLen) throw new Error('RLE decoded overflow');
      for (let k = 0; k < count; k++) out.push(val);
    } else {
      const count = ctrl + 1;
      if (i + count > encoded.length) throw new Error('Truncated RLE literal run');
      if (out.length + count > maxOutLen) throw new Error('RLE decoded overflow');
      for (let k = 0; k < count; k++) out.push(encoded[i++]);
    }
  }
  return new Uint8Array(out);
}

export function uint8ToBase64(bytes: Uint8Array): string {
  let bin = '';
  for (let i = 0; i < bytes.length; i++) {
    bin += String.fromCharCode(bytes[i]);
  }
  return btoa(bin);
}

/**
 * Atkinson 1-bit dithering on grayscale luminance array [0..255] -> 0 (black) or 255 (white).
 */
export function atkinsonDither(gray: Float32Array, width: number, height: number): Uint8Array {
  const out = new Uint8Array(width * height);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const idx = y * width + x;
      const oldVal = gray[idx];
      const newVal = oldVal >= 128 ? 255 : 0;
      out[idx] = newVal;
      const err = (oldVal - newVal) / 8;
      const neighbors: [number, number][] = [
        [x + 1, y],
        [x + 2, y],
        [x - 1, y + 1],
        [x, y + 1],
        [x + 1, y + 1],
        [x, y + 2],
      ];
      for (const [nx, ny] of neighbors) {
        if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
          gray[ny * width + nx] += err;
        }
      }
    }
  }
  return out;
}

/**
 * Convert an HTMLCanvasElement's RGBA image into the firmware's 4736-byte MSB-first 1-bit buffer
 * (1 = white, 0 = black), optionally using Atkinson dithering.
 */
export function canvasToEpdBitmap(
  ctx: CanvasRenderingContext2D,
  useDither = false
): Uint8Array {
  const img = ctx.getImageData(0, 0, EPD_WIDTH, EPD_HEIGHT);
  const rgba = img.data;
  const gray = new Float32Array(EPD_WIDTH * EPD_HEIGHT);
  for (let i = 0; i < gray.length; i++) {
    const r = rgba[i * 4];
    const g = rgba[i * 4 + 1];
    const b = rgba[i * 4 + 2];
    gray[i] = 0.299 * r + 0.587 * g + 0.114 * b;
  }

  const mono = useDither ? atkinsonDither(gray, EPD_WIDTH, EPD_HEIGHT) : null;
  const packed = new Uint8Array(RAW_BITMAP_BYTES);
  packed.fill(0);

  for (let y = 0; y < EPD_HEIGHT; y++) {
    for (let x = 0; x < EPD_WIDTH; x++) {
      const idx = y * EPD_WIDTH + x;
      const isWhite = mono ? mono[idx] >= 128 : gray[idx] >= 145;
      if (isWhite) {
        const byteIdx = y * EPD_STRIDE + (x >> 3);
        packed[byteIdx] |= 0x80 >> (x & 7);
      }
    }
  }
  return packed;
}

/**
 * Render a CardDesign onto a 296x128 2D canvas (exact WYSIWYG preview & upload source).
 */
export function renderCardToCanvas(
  canvas: HTMLCanvasElement,
  card: CardDesign,
  grudgeCount: number,
  options?: { drawLiveBadge?: boolean; customImage?: HTMLImageElement | null }
): void {
  canvas.width = EPD_WIDTH;
  canvas.height = EPD_HEIGHT;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const bg = card.invert ? '#111111' : '#F4F1EA';
  const fg = card.invert ? '#F4F1EA' : '#111111';

  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, EPD_WIDTH, EPD_HEIGHT);

  if (options?.customImage) {
    ctx.drawImage(options.customImage, 0, 0, EPD_WIDTH, EPD_HEIGHT);
  }

  // Border framing
  ctx.strokeStyle = fg;
  if (card.border === 'DOUBLE') {
    ctx.lineWidth = 2;
    ctx.strokeRect(4, 4, EPD_WIDTH - 8, EPD_HEIGHT - 8);
    ctx.lineWidth = 1;
    ctx.strokeRect(8, 8, EPD_WIDTH - 16, EPD_HEIGHT - 16);
  } else if (card.border === 'SOLID') {
    ctx.lineWidth = 2;
    ctx.strokeRect(5, 5, EPD_WIDTH - 10, EPD_HEIGHT - 10);
  } else if (card.border === 'DASHED') {
    ctx.save();
    ctx.setLineDash([6, 4]);
    ctx.lineWidth = 2;
    ctx.strokeRect(5, 5, EPD_WIDTH - 10, EPD_HEIGHT - 10);
    ctx.restore();
  }

  // Top left state tag pill
  ctx.fillStyle = fg;
  ctx.fillRect(14, 13, 86, 15);
  ctx.fillStyle = bg;
  ctx.font = '700 10px "JetBrains Mono", monospace';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillText(`TIER ${card.tier} · ${card.state.slice(0, 4)}`, 18, 21);

  // Top right live grudge badge (for preview; firmware also overlays dynamically)
  if (card.showGrudgeBadge && (options?.drawLiveBadge ?? true)) {
    const badgeText = `记仇 #${grudgeCount}`;
    ctx.font = '700 10px "JetBrains Mono", "Noto Sans SC", sans-serif';
    const tw = Math.ceil(ctx.measureText(badgeText).width);
    const bw = Math.max(58, tw + 12);
    const bx = EPD_WIDTH - bw - 14;
    ctx.fillStyle = fg;
    ctx.fillRect(bx, 13, bw, 15);
    ctx.fillStyle = bg;
    ctx.textAlign = 'center';
    ctx.fillText(badgeText, bx + bw / 2, 21);
  }

  // Kaomoji / Stamp on right side if present
  const hasKaomoji = card.kaomoji.trim().length > 0;
  ctx.fillStyle = fg;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.font = `900 ${card.titleSize}px "Noto Sans SC", "Inter", sans-serif`;
  const titleY = 66;
  ctx.fillText(card.title, 16, titleY, hasKaomoji ? 186 : 264);

  if (hasKaomoji) {
    ctx.textAlign = 'right';
    ctx.font = '700 16px "JetBrains Mono", "Noto Sans SC", sans-serif';
    ctx.fillText(card.kaomoji, EPD_WIDTH - 16, 62, 82);
  }

  // Divider line
  ctx.fillStyle = fg;
  ctx.fillRect(16, 76, EPD_WIDTH - 32, 1);

  // Subtitle
  ctx.textAlign = 'left';
  ctx.font = `600 ${card.subtitleSize}px "Noto Sans SC", "Inter", sans-serif`;
  ctx.fillText(card.subtitle, 16, 97, EPD_WIDTH - 32);

  // Footer note
  if (card.footerNote.trim()) {
    ctx.font = '500 10px "JetBrains Mono", "Noto Sans SC", sans-serif';
    ctx.fillText(card.footerNote, 16, 114, EPD_WIDTH - 32);
  }
}
