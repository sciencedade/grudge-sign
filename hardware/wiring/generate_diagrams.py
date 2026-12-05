"""Generate crisp publication-grade SVG diagrams for GrudgeSign README and docs."""

from __future__ import annotations

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[2] / "docs" / "images"


def write_hero_banner() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 340" width="1120" height="340">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#151515"/>
      <stop offset="100%" stop-color="#22201E"/>
    </linearGradient>
    <linearGradient id="accentGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF4D2E"/>
      <stop offset="100%" stop-color="#FF7A3D"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrains Mono', ui-monospace, Consolas, monospace; }
      .sans { font-family: 'Inter', 'Noto Sans SC', system-ui, sans-serif; }
      @keyframes pulseRing {
        0% { r: 10; opacity: 0.9; }
        100% { r: 62; opacity: 0; }
      }
      @keyframes barPulse {
        0%, 100% { opacity: 0.45; }
        50% { opacity: 1; }
      }
      .ring1 { animation: pulseRing 2.2s ease-out infinite; }
      .ring2 { animation: pulseRing 2.2s ease-out 0.9s infinite; }
      .live { animation: barPulse 1.8s ease-in-out infinite; }
    </style>
  </defs>

  <rect width="1120" height="340" rx="22" fill="url(#bgGrad)"/>
  <rect x="18" y="18" width="1084" height="304" rx="16" fill="none" stroke="#FFFFFF" stroke-opacity="0.08"/>

  <!-- Left Title & Pitch -->
  <g transform="translate(52, 62)">
    <rect x="0" y="-20" width="218" height="24" rx="12" fill="#FF4D2E" fill-opacity="0.16" stroke="#FF4D2E" stroke-opacity="0.5"/>
    <circle cx="15" cy="-8" r="4" fill="#FF4D2E" class="live"/>
    <text x="28" y="-4" fill="#FF8C75" font-size="11" font-weight="700" class="mono">OPEN HARDWARE · ESP32-S3</text>

    <text x="0" y="48" fill="#F4F1EA" font-size="44" font-weight="900" class="sans">GrudgeSign</text>
    <text x="272" y="48" fill="#FF4D2E" font-size="34" font-weight="800" class="sans">记仇翻牌</text>
    <text x="0" y="84" fill="#B8B3A8" font-size="16" font-weight="500" class="sans">180° Electromechanical E-Ink Anti-Social Door &amp; Desk Plaque</text>
    <text x="0" y="108" fill="#8C877D" font-size="13.5" class="sans">24GHz mmWave Radar · Servo Temper Choreography · Daily Grudge Engine · WebSerial Studio</text>

    <!-- 4 State Pills -->
    <g transform="translate(0, 142)">
      <rect x="0" y="0" width="102" height="34" rx="8" fill="#10B981" fill-opacity="0.16" stroke="#10B981" stroke-opacity="0.5"/>
      <text x="51" y="22" text-anchor="middle" fill="#6EE7B7" font-size="13" font-weight="700" class="sans">可撸 · Pettable</text>

      <rect x="114" y="0" width="96" height="34" rx="8" fill="#F59E0B" fill-opacity="0.16" stroke="#F59E0B" stroke-opacity="0.5"/>
      <text x="162" y="22" text-anchor="middle" fill="#FCD34D" font-size="13" font-weight="700" class="sans">在忙 · Busy</text>

      <rect x="222" y="0" width="96" height="34" rx="8" fill="#FF4D2E" fill-opacity="0.20" stroke="#FF4D2E" stroke-opacity="0.7"/>
      <text x="270" y="22" text-anchor="middle" fill="#FF8C75" font-size="13" font-weight="700" class="sans">别烦 · DND</text>

      <rect x="330" y="0" width="96" height="34" rx="8" fill="#FFFFFF" fill-opacity="0.08" stroke="#FFFFFF" stroke-opacity="0.25"/>
      <text x="378" y="22" text-anchor="middle" fill="#E5E5E5" font-size="13" font-weight="700" class="sans">已死 · Dead</text>
    </g>

    <!-- Bottom Specs -->
    <text x="0" y="218" fill="#7D786F" font-size="12" class="mono">BOM ~$17 (¥120) · STEP/STL 3D PRINT · ZERO-INSTALL WEBSERIAL · MIT LICENSE</text>
  </g>

  <!-- Right Interactive Hardware Illustration -->
  <g transform="translate(700, 38)">
    <!-- Radar Waves -->
    <circle cx="185" cy="232" r="24" fill="none" stroke="#FF4D2E" stroke-width="1.5" class="ring1"/>
    <circle cx="185" cy="232" r="24" fill="none" stroke="#FF4D2E" stroke-width="1.5" class="ring2"/>

    <!-- Open Flip Plaque (180 deg upright) -->
    <rect x="40" y="14" width="290" height="126" rx="10" fill="#2D2C29" stroke="#4D4A44" stroke-width="2"/>
    <rect x="52" y="24" width="266" height="106" rx="5" fill="#F4F1EA"/>
    <rect x="58" y="30" width="254" height="94" fill="none" stroke="#171717" stroke-width="2"/>
    <rect x="65" y="36" width="66" height="15" fill="#171717"/>
    <text x="98" y="47" text-anchor="middle" fill="#F4F1EA" font-size="9" font-weight="700" class="mono">TIER 3</text>
    <rect x="234" y="36" width="72" height="15" fill="#171717"/>
    <text x="270" y="47" text-anchor="middle" fill="#F4F1EA" font-size="9" font-weight="700" class="mono">记仇 #08</text>
    <text x="68" y="88" fill="#111111" font-size="32" font-weight="900" class="sans">别惹我！</text>
    <text x="298" y="82" text-anchor="end" fill="#111111" font-size="15" font-weight="700" class="mono">(╬ಠ益ಠ)</text>
    <line x1="68" y1="98" x2="302" y2="98" stroke="#111111" stroke-width="1"/>
    <text x="68" y="114" fill="#222222" font-size="11.5" font-weight="600" class="sans">今天已经被你打断 8 次了，马上切「已死」</text>

    <!-- Hinge Bar & Towers -->
    <rect x="10" y="138" width="28" height="118" rx="6" fill="#2B2A27" stroke="#46433D" stroke-width="1.5"/>
    <rect x="332" y="138" width="28" height="118" rx="6" fill="#2B2A27" stroke="#46433D" stroke-width="1.5"/>
    <rect x="38" y="148" width="294" height="108" rx="8" fill="#1D1C1A" stroke="#3B3934" stroke-width="1.5"/>
    <circle cx="24" cy="150" r="5" fill="#FF4D2E"/>
    <circle cx="346" cy="146" r="4" fill="#A1A1AA"/>
    <circle cx="346" cy="160" r="4" fill="#FBBF24"/>

    <!-- Unobstructed Radar Chin -->
    <rect x="64" y="210" width="242" height="36" rx="6" fill="#131312" stroke="#FF4D2E" stroke-opacity="0.45"/>
    <circle cx="84" cy="228" r="5" fill="#FF4D2E"/>
    <text x="98" y="232" fill="#E4E4E7" font-size="11" font-weight="700" class="mono">HLK-LD2410C · 52 cm TARGET</text>
  </g>
</svg>
"""
    (OUT_DIR / "hero_banner.svg").write_text(svg, encoding="utf-8")


def write_wiring_diagram() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 660" width="1100" height="660">
  <rect width="1100" height="660" fill="#F8F6F0"/>
  <rect x="20" y="20" width="1060" height="620" rx="14" fill="#FFFFFF" stroke="#D6D3CD" stroke-width="1.5"/>

  <text x="46" y="60" font-family="Inter, Noto Sans SC, sans-serif" font-size="22" font-weight="800" fill="#171717">GrudgeSign Hardware Wiring Schematic · ESP32-S3-DevKitC-1</text>
  <text x="46" y="84" font-family="JetBrains Mono, monospace" font-size="12" fill="#666666">Safe Pinout (Avoids GPIO0, 3, 19/20 USB, 26-37 Flash/PSRAM, 45/46 Strap) · Brownout-Protected 5V Servo Bus</text>

  <!-- Center MCU Block -->
  <rect x="395" y="130" width="310" height="440" rx="14" fill="#1C1C1C" stroke="#111111" stroke-width="2"/>
  <text x="550" y="164" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="16" font-weight="800" fill="#F4F1EA">ESP32-S3-DevKitC-1</text>
  <text x="550" y="184" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#FF7A59">Native USB-C CDC (GPIO19/20)</text>

  <!-- Left Pins on MCU -->
  <g font-family="JetBrains Mono, monospace" font-size="11" fill="#E5E5E5">
    <rect x="395" y="210" width="110" height="22" fill="#2A2A2A"/><text x="405" y="225">3V3 / GND</text>
    <rect x="395" y="242" width="110" height="22" fill="#2A2A2A"/><text x="405" y="257">GPIO11 (MOSI)</text>
    <rect x="395" y="274" width="110" height="22" fill="#2A2A2A"/><text x="405" y="289">GPIO12 (SCK)</text>
    <rect x="395" y="306" width="110" height="22" fill="#2A2A2A"/><text x="405" y="321">GPIO10 (CS)</text>
    <rect x="395" y="338" width="110" height="22" fill="#2A2A2A"/><text x="405" y="353">GPIO9  (DC)</text>
    <rect x="395" y="370" width="110" height="22" fill="#2A2A2A"/><text x="405" y="385">GPIO8  (RST)</text>
    <rect x="395" y="402" width="110" height="22" fill="#2A2A2A"/><text x="405" y="417">GPIO7  (BUSY)</text>
    <rect x="395" y="458" width="110" height="22" fill="#2A2A2A"/><text x="405" y="473">5V VBUS</text>
    <rect x="395" y="490" width="110" height="22" fill="#2A2A2A"/><text x="405" y="505">GPIO15 (PWM)</text>
    <rect x="395" y="522" width="110" height="22" fill="#2A2A2A"/><text x="405" y="537">GPIO14 (PWR_EN)</text>
  </g>

  <!-- Right Pins on MCU -->
  <g font-family="JetBrains Mono, monospace" font-size="11" fill="#E5E5E5" text-anchor="end">
    <rect x="595" y="210" width="110" height="22" fill="#2A2A2A"/><text x="695" y="225">5V / GND</text>
    <rect x="595" y="242" width="110" height="22" fill="#2A2A2A"/><text x="695" y="257">GPIO18 (U1_RX)</text>
    <rect x="595" y="274" width="110" height="22" fill="#2A2A2A"/><text x="695" y="289">GPIO17 (U1_TX)</text>
    <rect x="595" y="306" width="110" height="22" fill="#2A2A2A"/><text x="695" y="321">GPIO16 (OUT)</text>
    <rect x="595" y="360" width="110" height="22" fill="#2A2A2A"/><text x="695" y="375">GPIO5 (BTN1)</text>
    <rect x="595" y="392" width="110" height="22" fill="#2A2A2A"/><text x="695" y="407">GPIO6 (BTN2)</text>
    <rect x="595" y="446" width="110" height="22" fill="#2A2A2A"/><text x="695" y="461">GPIO13 (BUZZ)</text>
    <rect x="595" y="500" width="110" height="22" fill="#263238"/><text x="695" y="515">GPIO4 (PIR OPT)</text>
  </g>

  <!-- Top Left: 2.9" E-Ink Module -->
  <rect x="48" y="140" width="230" height="295" rx="10" fill="#F4F1EA" stroke="#171717" stroke-width="2"/>
  <text x="163" y="168" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="#171717">Waveshare 2.9" E-Ink V2</text>
  <text x="163" y="186" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#555555">296×128 SPI (3.3V Logic)</text>
  <g font-family="JetBrains Mono, monospace" font-size="11" fill="#171717" text-anchor="end">
    <text x="262" y="225">VCC / GND</text>
    <text x="262" y="257">DIN (MOSI)</text>
    <text x="262" y="289">CLK (SCK)</text>
    <text x="262" y="321">CS</text>
    <text x="262" y="353">DC</text>
    <text x="262" y="385">RST</text>
    <text x="262" y="417">BUSY</text>
  </g>
  <!-- E-Ink Wires -->
  <g stroke="#2563EB" stroke-width="2.2" fill="none">
    <line x1="278" y1="221" x2="395" y2="221" stroke="#DC2626"/>
    <line x1="278" y1="253" x2="395" y2="253"/>
    <line x1="278" y1="285" x2="395" y2="285"/>
    <line x1="278" y1="317" x2="395" y2="317"/>
    <line x1="278" y1="349" x2="395" y2="349"/>
    <line x1="278" y1="381" x2="395" y2="381"/>
    <line x1="278" y1="413" x2="395" y2="413"/>
  </g>

  <!-- Bottom Left: MG90S Servo + Decoupling Cap + MOSFET -->
  <rect x="48" y="454" width="230" height="150" rx="10" fill="#FFF7ED" stroke="#EA580C" stroke-width="2"/>
  <text x="163" y="480" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="#9A3412">MG90S Servo + MOSFET</text>
  <text x="163" y="498" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#9A3412">1000µF + 0.1µF across 5V-GND</text>
  <g font-family="JetBrains Mono, monospace" font-size="11" fill="#171717" text-anchor="end">
    <text x="262" y="528">5V + 1000µF</text>
    <text x="262" y="554">SIG (50Hz PWM)</text>
    <text x="262" y="582">AO3400 Gate</text>
  </g>
  <line x1="278" y1="469" x2="395" y2="469" stroke="#DC2626" stroke-width="2.5"/>
  <line x1="278" y1="524" x2="340" y2="524" stroke="#DC2626" stroke-width="2.5"/>
  <line x1="340" y1="524" x2="340" y2="469" stroke="#DC2626" stroke-width="2.5"/>
  <line x1="278" y1="550" x2="360" y2="550" stroke="#F59E0B" stroke-width="2.2"/>
  <line x1="360" y1="550" x2="360" y2="501" stroke="#F59E0B" stroke-width="2.2"/>
  <line x1="360" y1="501" x2="395" y2="501" stroke="#F59E0B" stroke-width="2.2"/>
  <line x1="278" y1="578" x2="375" y2="578" stroke="#16A34A" stroke-width="2.2"/>
  <line x1="375" y1="578" x2="375" y2="533" stroke="#16A34A" stroke-width="2.2"/>
  <line x1="375" y1="533" x2="395" y2="533" stroke="#16A34A" stroke-width="2.2"/>

  <!-- Top Right: HLK-LD2410C Radar -->
  <rect x="815" y="140" width="235" height="196" rx="10" fill="#FEF2F2" stroke="#DC2626" stroke-width="2"/>
  <text x="932" y="168" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="800" fill="#991B1B">HLK-LD2410C 24GHz Radar</text>
  <text x="932" y="186" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#991B1B">256000 baud · Behind 1.4mm Chin</text>
  <g font-family="JetBrains Mono, monospace" font-size="11" fill="#171717">
    <text x="830" y="225">VCC (5V) / GND</text>
    <text x="830" y="257">TX  -&gt; RX18</text>
    <text x="830" y="289">RX  &lt;- TX17</text>
    <text x="830" y="321">OUT -&gt; IO16</text>
  </g>
  <line x1="705" y1="221" x2="815" y2="221" stroke="#DC2626" stroke-width="2.4"/>
  <line x1="705" y1="253" x2="815" y2="253" stroke="#059669" stroke-width="2.2"/>
  <line x1="705" y1="285" x2="815" y2="285" stroke="#0284C7" stroke-width="2.2"/>
  <line x1="705" y1="317" x2="815" y2="317" stroke="#7C3AED" stroke-width="2.2"/>

  <!-- Middle Right: Tactile Buttons -->
  <rect x="815" y="348" width="235" height="84" rx="10" fill="#F4F4F5" stroke="#52525B" stroke-width="1.8"/>
  <text x="932" y="370" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#18181B">2× Tactile Switches (to GND)</text>
  <text x="830" y="392" font-family="JetBrains Mono, monospace" font-size="11" fill="#18181B">SW1 (State)  &lt;- IO5</text>
  <text x="830" y="416" font-family="JetBrains Mono, monospace" font-size="11" fill="#18181B">SW2 (Forgive)&lt;- IO6</text>
  <line x1="705" y1="371" x2="815" y2="371" stroke="#52525B" stroke-width="2"/>
  <line x1="705" y1="403" x2="815" y2="403" stroke="#52525B" stroke-width="2"/>

  <!-- Bottom Right: Buzzer + Optional PIR -->
  <rect x="815" y="444" width="235" height="160" rx="10" fill="#F0FDF4" stroke="#16A34A" stroke-width="1.8"/>
  <text x="932" y="468" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#166534">Passive Buzzer &amp; Optional PIR</text>
  <text x="830" y="494" font-family="JetBrains Mono, monospace" font-size="11" fill="#18181B">Piezo+ &lt;- IO13 (LEDC)</text>
  <text x="830" y="518" font-family="JetBrains Mono, monospace" font-size="11" fill="#18181B">Piezo- &lt;- GND</text>
  <text x="830" y="556" font-family="JetBrains Mono, monospace" font-size="11" fill="#475569">[Battery Mod] AM312 -&gt; IO4</text>
  <line x1="705" y1="457" x2="815" y2="457" stroke="#16A34A" stroke-width="2.2"/>
  <line x1="705" y1="511" x2="815" y2="511" stroke="#64748B" stroke-dasharray="5,4" stroke-width="2"/>
</svg>
"""
    (OUT_DIR / "wiring_diagram.svg").write_text(svg, encoding="utf-8")


def write_architecture_flow() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 300" width="1100" height="300">
  <rect width="1100" height="300" rx="16" fill="#F6F4EF" stroke="#D6D3CD"/>
  <text x="36" y="44" font-family="Inter, Noto Sans SC, sans-serif" font-size="19" font-weight="800" fill="#171717">GrudgeSign System Architecture &amp; Data Flow</text>

  <g transform="translate(36, 74)">
    <rect width="210" height="186" rx="12" fill="#FFFFFF" stroke="#171717" stroke-width="1.5"/>
    <text x="16" y="28" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="#FF4D2E">1. SENSING</text>
    <text x="16" y="56" font-family="Inter, sans-serif" font-size="15" font-weight="800" fill="#171717">ProximitySensor</text>
    <text x="16" y="84" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• HLK-LD2410C (24GHz)</text>
    <text x="16" y="106" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• Dwell &gt; 1.2s filter</text>
    <text x="16" y="128" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• Cooldown + Linger</text>
    <text x="16" y="150" font-family="JetBrains Mono, monospace" font-size="11" fill="#666">• AM312 PIR (Optional)</text>
  </g>

  <path d="M 252 167 L 288 167" stroke="#FF4D2E" stroke-width="3" marker-end="url(#arrow)"/>

  <g transform="translate(294, 74)">
    <rect width="235" height="186" rx="12" fill="#171717" stroke="#171717" stroke-width="1.5"/>
    <text x="16" y="28" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="#FF7A59">2. GRUDGE CORE</text>
    <text x="16" y="56" font-family="Inter, sans-serif" font-size="15" font-weight="800" fill="#F4F1EA">Unified RuleEngine</text>
    <text x="16" y="84" font-family="JetBrains Mono, monospace" font-size="11" fill="#D4D4D8">• MATRIX / AUTO_ESCALATE</text>
    <text x="16" y="106" font-family="JetBrains Mono, monospace" font-size="11" fill="#D4D4D8">• Tier 0..3 Resolution</text>
    <text x="16" y="128" font-family="JetBrains Mono, monospace" font-size="11" fill="#D4D4D8">• Auto-Dead Override</text>
    <text x="16" y="150" font-family="JetBrains Mono, monospace" font-size="11" fill="#D4D4D8">• Midnight Rollover</text>
  </g>

  <path d="M 535 167 L 571 167" stroke="#FF4D2E" stroke-width="3"/>

  <g transform="translate(577, 74)">
    <rect width="230" height="186" rx="12" fill="#FFFFFF" stroke="#171717" stroke-width="1.5"/>
    <text x="16" y="28" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="#FF4D2E">3. PERFORMANCE</text>
    <text x="16" y="56" font-family="Inter, sans-serif" font-size="15" font-weight="800" fill="#171717">Physical Output</text>
    <text x="16" y="84" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• 2.9" E-Ink (~0.4s)</text>
    <text x="16" y="106" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• Hidden Anti-Ghost</text>
    <text x="16" y="128" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• 180° Servo Tempers</text>
    <text x="16" y="150" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• Passive Piezo Tone</text>
  </g>

  <path d="M 813 167 L 849 167" stroke="#171717" stroke-width="3" stroke-dasharray="5,4"/>

  <g transform="translate(855, 74)">
    <rect width="210" height="186" rx="12" fill="#FFF7ED" stroke="#EA580C" stroke-width="1.5"/>
    <text x="16" y="28" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="#EA580C">4. USB STUDIO &amp; CLI</text>
    <text x="16" y="56" font-family="Inter, sans-serif" font-size="15" font-weight="800" fill="#171717">NDJSON + RLE</text>
    <text x="16" y="84" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• WebSerial Studio</text>
    <text x="16" y="106" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• 3D Virtual Simulator</text>
    <text x="16" y="128" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• Python grudge-cli</text>
    <text x="16" y="150" font-family="JetBrains Mono, monospace" font-size="11" fill="#444">• PackBits + CRC32</text>
  </g>
</svg>
"""
    (OUT_DIR / "architecture_flow.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_hero_banner()
    write_wiring_diagram()
    write_architecture_flow()
    print(f"Generated SVG assets in {OUT_DIR}")


if __name__ == "__main__":
    main()
