#include "bitmap_codec.h"
#include <algorithm>
#include <cctype>
#include <cstdio>

namespace grudge {

uint32_t crc32(const uint8_t* data, size_t len) {
  uint32_t crc = 0xFFFFFFFFu;
  for (size_t i = 0; i < len; ++i) {
    crc ^= data[i];
    for (int b = 0; b < 8; ++b) {
      uint32_t mask = -(crc & 1u);
      crc = (crc >> 1) ^ (0xEDB88320u & mask);
    }
  }
  return ~crc;
}

std::string crc32Hex(const uint8_t* data, size_t len) {
  char buf[9];
  std::snprintf(buf, sizeof(buf), "%08x", crc32(data, len));
  return std::string(buf);
}

std::vector<uint8_t> rleEncode(const uint8_t* raw, size_t len) {
  std::vector<uint8_t> out;
  if (!raw || len == 0) return out;
  out.reserve(len / 2);

  size_t i = 0;
  while (i < len) {
    // Check for run of >= 3 identical bytes
    size_t run = 1;
    while (i + run < len && run < 130 && raw[i + run] == raw[i]) {
      ++run;
    }
    if (run >= 3) {
      out.push_back(static_cast<uint8_t>(0x80u | (run - 3u)));
      out.push_back(raw[i]);
      i += run;
    } else {
      size_t litStart = i;
      size_t litLen = 0;
      while (i < len && litLen < 128) {
        size_t ahead = 1;
        while (i + ahead < len && ahead < 3 && raw[i + ahead] == raw[i]) {
          ++ahead;
        }
        if (ahead >= 3) break;
        ++i;
        ++litLen;
      }
      out.push_back(static_cast<uint8_t>(litLen - 1u));
      out.insert(out.end(), raw + litStart, raw + litStart + litLen);
    }
  }
  return out;
}

bool rleDecode(const uint8_t* encoded, size_t encLen, std::vector<uint8_t>& out,
               size_t maxOutLen) {
  out.clear();
  if (!encoded && encLen > 0) return false;
  out.reserve(std::min(maxOutLen, encLen * 3));

  size_t i = 0;
  while (i < encLen) {
    uint8_t ctrl = encoded[i++];
    if (ctrl & 0x80u) {
      size_t count = static_cast<size_t>(ctrl & 0x7Fu) + 3u;
      if (i >= encLen) return false;
      uint8_t val = encoded[i++];
      if (out.size() + count > maxOutLen) return false;
      out.insert(out.end(), count, val);
    } else {
      size_t count = static_cast<size_t>(ctrl) + 1u;
      if (i + count > encLen) return false;
      if (out.size() + count > maxOutLen) return false;
      out.insert(out.end(), encoded + i, encoded + i + count);
      i += count;
    }
  }
  return true;
}

static const char kB64Table[] =
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

std::string base64Encode(const uint8_t* data, size_t len) {
  std::string out;
  out.reserve(((len + 2) / 3) * 4);
  for (size_t i = 0; i < len; i += 3) {
    uint32_t v = static_cast<uint32_t>(data[i]) << 16;
    if (i + 1 < len) v |= static_cast<uint32_t>(data[i + 1]) << 8;
    if (i + 2 < len) v |= static_cast<uint32_t>(data[i + 2]);
    out.push_back(kB64Table[(v >> 18) & 0x3F]);
    out.push_back(kB64Table[(v >> 12) & 0x3F]);
    out.push_back((i + 1 < len) ? kB64Table[(v >> 6) & 0x3F] : '=');
    out.push_back((i + 2 < len) ? kB64Table[v & 0x3F] : '=');
  }
  return out;
}

static int b64Val(unsigned char c) {
  if (c >= 'A' && c <= 'Z') return c - 'A';
  if (c >= 'a' && c <= 'z') return c - 'a' + 26;
  if (c >= '0' && c <= '9') return c - '0' + 52;
  if (c == '+') return 62;
  if (c == '/') return 63;
  return -1;
}

bool base64Decode(const std::string& input, std::vector<uint8_t>& out) {
  out.clear();
  if (input.size() % 4 != 0) return false;
  for (size_t i = 0; i < input.size(); i += 4) {
    int a = b64Val(static_cast<unsigned char>(input[i]));
    int b = b64Val(static_cast<unsigned char>(input[i + 1]));
    if (a < 0 || b < 0) return false;
    bool padC = (input[i + 2] == '=');
    bool padD = (input[i + 3] == '=');
    if (padC && !padD) return false;
    int c = padC ? 0 : b64Val(static_cast<unsigned char>(input[i + 2]));
    int d = padD ? 0 : b64Val(static_cast<unsigned char>(input[i + 3]));
    if (c < 0 || d < 0) return false;

    uint32_t v = (static_cast<uint32_t>(a) << 18) | (static_cast<uint32_t>(b) << 12) |
                 (static_cast<uint32_t>(c) << 6) | static_cast<uint32_t>(d);
    out.push_back(static_cast<uint8_t>((v >> 16) & 0xFF));
    if (!padC) out.push_back(static_cast<uint8_t>((v >> 8) & 0xFF));
    if (!padD) out.push_back(static_cast<uint8_t>(v & 0xFF));
  }
  return true;
}

void clearBitmap(std::vector<uint8_t>& buf, bool white) {
  buf.assign(kRawBitmapBytes, white ? 0xFFu : 0x00u);
}

void setPixel(std::vector<uint8_t>& buf, int x, int y, bool black) {
  if (x < 0 || x >= kEpdWidth || y < 0 || y >= kEpdHeight) return;
  if (buf.size() < kRawBitmapBytes) return;
  size_t idx = static_cast<size_t>(y) * kEpdStride + static_cast<size_t>(x >> 3);
  uint8_t mask = static_cast<uint8_t>(0x80u >> (x & 7));
  if (black) {
    buf[idx] &= static_cast<uint8_t>(~mask);
  } else {
    buf[idx] |= mask;
  }
}

bool getPixel(const std::vector<uint8_t>& buf, int x, int y) {
  if (x < 0 || x >= kEpdWidth || y < 0 || y >= kEpdHeight) return false;
  if (buf.size() < kRawBitmapBytes) return false;
  size_t idx = static_cast<size_t>(y) * kEpdStride + static_cast<size_t>(x >> 3);
  uint8_t mask = static_cast<uint8_t>(0x80u >> (x & 7));
  return (buf[idx] & mask) == 0;  // true if black
}

void drawRect(std::vector<uint8_t>& buf, int x, int y, int w, int h, bool black, bool filled) {
  for (int py = y; py < y + h; ++py) {
    for (int px = x; px < x + w; ++px) {
      if (filled || py == y || py == y + h - 1 || px == x || px == x + w - 1) {
        setPixel(buf, px, py, black);
      }
    }
  }
}

// Compact 5x7 uppercase ASCII glyph set for fallback rendering and GRUDGE badge
struct Glyph5x7 {
  char ch;
  uint8_t cols[5];
};

static const Glyph5x7 kFont5x7[] = {
    {' ', {0x00, 0x00, 0x00, 0x00, 0x00}},
    {'#', {0x14, 0x7F, 0x14, 0x7F, 0x14}},
    {'-', {0x08, 0x08, 0x08, 0x08, 0x08}},
    {'!', {0x00, 0x00, 0x5F, 0x00, 0x00}},
    {':', {0x00, 0x36, 0x36, 0x00, 0x00}},
    {'_', {0x40, 0x40, 0x40, 0x40, 0x40}},
    {'0', {0x3E, 0x51, 0x49, 0x45, 0x3E}},
    {'1', {0x00, 0x42, 0x7F, 0x40, 0x00}},
    {'2', {0x42, 0x61, 0x51, 0x49, 0x46}},
    {'3', {0x21, 0x41, 0x45, 0x4B, 0x31}},
    {'4', {0x18, 0x14, 0x12, 0x7F, 0x10}},
    {'5', {0x27, 0x45, 0x45, 0x45, 0x39}},
    {'6', {0x3C, 0x4A, 0x49, 0x49, 0x30}},
    {'7', {0x01, 0x71, 0x09, 0x05, 0x03}},
    {'8', {0x36, 0x49, 0x49, 0x49, 0x36}},
    {'9', {0x06, 0x49, 0x49, 0x29, 0x1E}},
    {'A', {0x7E, 0x11, 0x11, 0x11, 0x7E}},
    {'B', {0x7F, 0x49, 0x49, 0x49, 0x36}},
    {'C', {0x3E, 0x41, 0x41, 0x41, 0x22}},
    {'D', {0x7F, 0x41, 0x41, 0x22, 0x1C}},
    {'E', {0x7F, 0x49, 0x49, 0x49, 0x41}},
    {'F', {0x7F, 0x09, 0x09, 0x09, 0x01}},
    {'G', {0x3E, 0x41, 0x49, 0x49, 0x7A}},
    {'H', {0x7F, 0x08, 0x08, 0x08, 0x7F}},
    {'I', {0x00, 0x41, 0x7F, 0x41, 0x00}},
    {'J', {0x20, 0x40, 0x41, 0x3F, 0x01}},
    {'K', {0x7F, 0x08, 0x14, 0x22, 0x41}},
    {'L', {0x7F, 0x40, 0x40, 0x40, 0x40}},
    {'M', {0x7F, 0x02, 0x0C, 0x02, 0x7F}},
    {'N', {0x7F, 0x04, 0x08, 0x10, 0x7F}},
    {'O', {0x3E, 0x41, 0x41, 0x41, 0x3E}},
    {'P', {0x7F, 0x09, 0x09, 0x09, 0x06}},
    {'Q', {0x3E, 0x41, 0x51, 0x21, 0x5E}},
    {'R', {0x7F, 0x09, 0x19, 0x29, 0x46}},
    {'S', {0x46, 0x49, 0x49, 0x49, 0x31}},
    {'T', {0x01, 0x01, 0x7F, 0x01, 0x01}},
    {'U', {0x3F, 0x40, 0x40, 0x40, 0x3F}},
    {'V', {0x1F, 0x20, 0x40, 0x20, 0x1F}},
    {'W', {0x3F, 0x40, 0x38, 0x40, 0x3F}},
    {'X', {0x63, 0x14, 0x08, 0x14, 0x63}},
    {'Y', {0x07, 0x08, 0x70, 0x08, 0x07}},
    {'Z', {0x61, 0x51, 0x49, 0x45, 0x43}},
};

static const uint8_t* findGlyph(char c) {
  char up = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
  for (const auto& g : kFont5x7) {
    if (g.ch == up) return g.cols;
  }
  return kFont5x7[0].cols;
}

void drawText5x7(std::vector<uint8_t>& buf, int x, int y, const std::string& text,
                 int scale, bool black) {
  if (scale < 1) scale = 1;
  int cx = x;
  for (char ch : text) {
    const uint8_t* cols = findGlyph(ch);
    for (int col = 0; col < 5; ++col) {
      uint8_t bits = cols[col];
      for (int row = 0; row < 7; ++row) {
        if (bits & (1u << row)) {
          drawRect(buf, cx + col * scale, y + row * scale, scale, scale, black, true);
        }
      }
    }
    cx += 6 * scale;
  }
}

void overlayGrudgeBadge(std::vector<uint8_t>& buf, uint16_t grudgeCount) {
  if (buf.size() < kRawBitmapBytes) return;
  char label[24];
  std::snprintf(label, sizeof(label), "GRUDGE #%u", static_cast<unsigned>(grudgeCount));
  std::string text(label);
  int textW = static_cast<int>(text.size()) * 6 - 1;
  int padX = 5;
  int boxW = textW + padX * 2;
  int boxH = 13;
  int boxX = kEpdWidth - boxW - 6;
  int boxY = 6;
  drawRect(buf, boxX - 1, boxY - 1, boxW + 2, boxH + 2, false, true);
  drawRect(buf, boxX, boxY, boxW, boxH, true, true);
  drawText5x7(buf, boxX + padX, boxY + 3, text, 1, false);
}

std::vector<uint8_t> renderFallbackCard(const char* stateLabel, uint16_t grudgeCount, uint8_t tier) {
  std::vector<uint8_t> buf;
  clearBitmap(buf, true);
  drawRect(buf, 4, 4, kEpdWidth - 8, kEpdHeight - 8, true, false);
  drawRect(buf, 6, 6, kEpdWidth - 12, kEpdHeight - 12, true, false);
  drawText5x7(buf, 16, 16, "GRUDGESIGN", 1, true);
  std::string mainText = stateLabel ? stateLabel : "BUSY";
  drawText5x7(buf, 18, 46, mainText, 3, true);
  char sub[40];
  std::snprintf(sub, sizeof(sub), "TIER %u  TODAY:%u", static_cast<unsigned>(tier),
                static_cast<unsigned>(grudgeCount));
  drawText5x7(buf, 18, 96, sub, 2, true);
  overlayGrudgeBadge(buf, grudgeCount);
  return buf;
}

}  // namespace grudge
