#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace grudge {

constexpr uint16_t kEpdWidth = 296;
constexpr uint16_t kEpdHeight = 128;
constexpr size_t kEpdStride = kEpdWidth / 8;  // 37 bytes per row
constexpr size_t kRawBitmapBytes = kEpdStride * kEpdHeight;  // 4736 bytes

// IEEE 802.3 CRC32 (poly 0xEDB88320)
uint32_t crc32(const uint8_t* data, size_t len);
std::string crc32Hex(const uint8_t* data, size_t len);

// PackBits-style byte-run RLE (see docs/protocol.md)
std::vector<uint8_t> rleEncode(const uint8_t* raw, size_t len);
bool rleDecode(const uint8_t* encoded, size_t encLen, std::vector<uint8_t>& out,
               size_t maxOutLen = kRawBitmapBytes);

// Base64 helpers for chunked JSON transport
std::string base64Encode(const uint8_t* data, size_t len);
bool base64Decode(const std::string& input, std::vector<uint8_t>& out);

// Pixel manipulation on 296x128 MSB-first buffer (1 = white, 0 = black)
void clearBitmap(std::vector<uint8_t>& buf, bool white = true);
void setPixel(std::vector<uint8_t>& buf, int x, int y, bool black);
bool getPixel(const std::vector<uint8_t>& buf, int x, int y);
void drawRect(std::vector<uint8_t>& buf, int x, int y, int w, int h, bool black, bool filled);
void drawText5x7(std::vector<uint8_t>& buf, int x, int y, const std::string& text,
                 int scale = 1, bool black = true);

// Overlay live daily grudge badge (top-right corner pill) onto an existing card bitmap
void overlayGrudgeBadge(std::vector<uint8_t>& buf, uint16_t grudgeCount);

// Generate a clean offline fallback card when no custom bitmap is stored in LittleFS
std::vector<uint8_t> renderFallbackCard(const char* stateLabel, uint16_t grudgeCount, uint8_t tier);

}  // namespace grudge
